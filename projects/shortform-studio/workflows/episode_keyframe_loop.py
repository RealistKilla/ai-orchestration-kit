"""
Antigravity `run_workflow` runner for closed-loop 9:16 keyframe consistency.

Reads `<episode_dir>/episode_state.json`, generates dual-anchored keyframes via
Antigravity's built-in `image-generator` subagent, critiques each candidate with
a persistent episode-wide VLM critic (`critic = agent(...)`), applies targeted
`textual_gradient_patch` prompt repairs on failure, and persists every score,
path, and retry counter atomically back to `episode_state.json`.

Usage (via Antigravity `run_workflow` tool):
    ScriptPath: "<workspace>/workflows/episode_keyframe_loop.py"
    Args:
      - episode_dir (str, required): Path to episode directory (relative to
        workspace root or absolute), e.g.
        "series/01-retro-32bit-action/episodes/ep001-foundry-breach".
      - shots (list[str], optional): Subset of shot_ids to process (default: all).
      - batch_size (int, optional): Concurrent shots per batch (default:
        state["budget"].get("batch_size", 2); clamped to >= 1). When 1, runs
        sequentially via `pipeline()` and passes the previous approved keyframe
        as a secondary continuity reference.
      - force (bool, optional, default False): Regenerate shots even if already
        marked "keyframe_approved".
      - dry_run (bool, optional, default False): Validate episode_state.json,
        character anchors, prompts, and budget and print a readiness summary
        without invoking any agents or writing any files.

Runtime notes:
  - Uses Python 3.8+ with top-level `await` inside Antigravity `run_workflow`.
  - Self-contained: uses only Python stdlib + `run_workflow` builtins.
  - Always uses `workspace="inherit"` for media-generating agents so files stay
    on disk after each agent finishes.
"""

import asyncio
import json
from pathlib import Path
from typing import Any, Dict, List, Optional

IMAGE_RESULT_SCHEMA: Dict[str, Any] = {
    "type": "object",
    "properties": {
        "saved_path": {"type": "string"},
        "notes": {"type": "string"},
    },
    "required": ["saved_path"],
}

CRITIC_SCHEMA: Dict[str, Any] = {
    "type": "object",
    "properties": {
        "identity": {"type": "integer"},
        "style": {"type": "integer"},
        "safe_zone": {"type": "integer"},
        "artifacts": {"type": "integer"},
        "total": {"type": "integer"},
        "auto_fail": {"type": "boolean"},
        "auto_fail_reason": {"type": "string"},
        "passed": {"type": "boolean"},
        "textual_gradient_patch": {"type": "string"},
    },
    "required": [
        "identity",
        "style",
        "safe_zone",
        "artifacts",
        "total",
        "auto_fail",
        "auto_fail_reason",
        "passed",
        "textual_gradient_patch",
    ],
}

PROMPT_PATCH_SCHEMA: Dict[str, Any] = {
    "type": "object",
    "properties": {"revised_prompt": {"type": "string"}},
    "required": ["revised_prompt"],
}

REQUIRED_STATE_KEYS = (
    "episode_id",
    "series",
    "character_anchors",
    "budget",
    "shots",
)

TRANSIENT_BACKOFF_SECONDS = (10, 25)


async def main() -> None:
    if not args.get("episode_dir"):
        raise ValueError("Missing required workflow arg: 'episode_dir'.")

    workspace_root = Path(WORKSPACES[0]).resolve() if WORKSPACES else Path.cwd().resolve()
    raw_ep_dir = Path(str(args["episode_dir"]))
    episode_dir = raw_ep_dir.resolve() if raw_ep_dir.is_absolute() else (workspace_root / raw_ep_dir).resolve()
    state_path = episode_dir / "episode_state.json"

    if not state_path.exists():
        raise FileNotFoundError(f"episode_state.json not found at: {state_path}")

    state: Dict[str, Any] = json.loads(state_path.read_text(encoding="utf-8"))
    dry_run = bool(args.get("dry_run", False))
    force = bool(args.get("force", False))
    requested_shots: Optional[List[str]] = args.get("shots")

    def save_state() -> None:
        if dry_run:
            return
        tmp_path = state_path.with_suffix(".json.tmp")
        tmp_path.write_text(json.dumps(state, indent=2) + "\n", encoding="utf-8")
        tmp_path.replace(state_path)

    def resolve_repo_path(path_str: str) -> Path:
        p = Path(path_str)
        return p.resolve() if p.is_absolute() else (workspace_root / p).resolve()

    def to_episode_rel(path_str: str) -> str:
        p = Path(path_str)
        resolved = p.resolve() if p.is_absolute() else (episode_dir / p).resolve()
        try:
            return resolved.relative_to(episode_dir).as_posix()
        except ValueError:
            try:
                return resolved.relative_to(workspace_root).as_posix()
            except ValueError:
                return resolved.as_posix()

    def resolve_keyframe_abs(stored_path: Optional[str]) -> Optional[Path]:
        if not stored_path:
            return None
        p = Path(stored_path)
        if p.is_absolute():
            return p.resolve()
        ep_candidate = (episode_dir / p).resolve()
        if ep_candidate.exists():
            return ep_candidate
        ws_candidate = (workspace_root / p).resolve()
        if ws_candidate.exists():
            return ws_candidate
        return ep_candidate

    # ------------------------------------------------------------------
    # Phase 1: Preflight & State Validation
    # ------------------------------------------------------------------
    phase("Preflight & State Validation")

    missing_keys = [k for k in REQUIRED_STATE_KEYS if k not in state]
    if missing_keys:
        raise ValueError(f"episode_state.json missing required key(s): {', '.join(missing_keys)}")

    anchors_map: Dict[str, str] = state["character_anchors"]
    if not isinstance(anchors_map, dict):
        raise ValueError("episode_state.json 'character_anchors' must be an object.")

    all_shots: List[Dict[str, Any]] = state["shots"]
    if not isinstance(all_shots, list):
        raise ValueError("episode_state.json 'shots' must be an array.")

    shot_by_id: Dict[str, Dict[str, Any]] = {}
    for s in all_shots:
        sid = s.get("shot_id")
        if not sid:
            raise ValueError("Every entry in 'shots' must define a non-empty 'shot_id'.")
        shot_by_id[sid] = s

    if requested_shots is not None:
        unknown_shots = [sid for sid in requested_shots if sid not in shot_by_id]
        if unknown_shots:
            raise ValueError(f"Requested shot_id(s) not found in episode_state.json: {', '.join(unknown_shots)}")
        target_shots = [shot_by_id[sid] for sid in requested_shots]
    else:
        target_shots = list(all_shots)

    budget: Dict[str, Any] = state["budget"]
    max_retries = int(budget.get("max_retries_per_shot", 3))
    max_image_gens = int(budget.get("max_image_gens", 18))
    total_image_gens = int(budget.get("total_image_gens", 0))
    raw_batch = args.get("batch_size", budget.get("batch_size", 2))
    batch_size = max(1, int(raw_batch))

    rubric: Dict[str, Any] = state.get("rubric") or {}
    pass_threshold = int(rubric.get("pass_threshold", 80))
    weights: Dict[str, int] = rubric.get("weights") or {
        "identity": 30,
        "style": 30,
        "safe_zone": 20,
        "artifacts": 20,
    }
    auto_fail_rules: List[str] = rubric.get("auto_fail_rules") or []

    series_bible_rel = state.get("series_bible") or f"series/{state['series']}/SERIES_BIBLE.md"
    series_bible_abs = resolve_repo_path(series_bible_rel)
    style_suffix = str(state.get("style_suffix", "")).strip()
    negative_prompt = str(state.get("negative_prompt", "")).strip()

    # Verify all character anchors referenced by target shots (or all defined anchors in dry_run).
    referenced_chars = []
    for shot in target_shots:
        for ch in shot.get("characters", []):
            if ch not in referenced_chars:
                referenced_chars.append(ch)

    unknown_chars = [ch for ch in referenced_chars if ch not in anchors_map]
    if unknown_chars:
        raise ValueError(
            f"Shot(s) reference unknown character anchor key(s): {', '.join(unknown_chars)}. "
            f"Defined anchors: {', '.join(sorted(anchors_map.keys()))}"
        )

    anchors_to_verify = list(anchors_map.keys()) if dry_run else referenced_chars
    missing_anchor_files: List[str] = []
    resolved_anchors: Dict[str, Path] = {}
    for ch_key in anchors_to_verify:
        anchor_abs = resolve_repo_path(anchors_map[ch_key])
        if not anchor_abs.exists():
            missing_anchor_files.append(f"{ch_key} -> {anchors_map[ch_key]} (resolved: {anchor_abs})")
        else:
            resolved_anchors[ch_key] = anchor_abs

    if missing_anchor_files:
        raise FileNotFoundError(
            "Missing master character anchor file(s):\n  - " + "\n  - ".join(missing_anchor_files)
        )

    actionable_shots: List[Dict[str, Any]] = []
    skipped_approved: List[str] = []
    skipped_empty_prompt: List[str] = []

    for shot in target_shots:
        sid = shot["shot_id"]
        prompt_text = str(shot.get("keyframe_prompt", "")).strip()
        existing_kf = resolve_keyframe_abs(shot.get("keyframe_path"))
        if not force and shot.get("status") == "keyframe_approved" and existing_kf and existing_kf.exists():
            skipped_approved.append(sid)
            continue
        if not prompt_text:
            log(f"[{sid}] Skipping: keyframe_prompt is empty.")
            skipped_empty_prompt.append(sid)
            continue
        actionable_shots.append(shot)

    remaining_budget = max(0, max_image_gens - total_image_gens)

    if dry_run:
        summary = {
            "mode": "dry_run",
            "episode_id": state["episode_id"],
            "series": state["series"],
            "stage": state.get("stage", "unknown"),
            "episode_dir": str(episode_dir),
            "series_bible": str(series_bible_abs),
            "series_bible_exists": series_bible_abs.exists(),
            "anchors_verified": {k: str(v) for k, v in resolved_anchors.items()},
            "total_shots": len(all_shots),
            "target_shots": [s["shot_id"] for s in target_shots],
            "actionable_shots": [s["shot_id"] for s in actionable_shots],
            "skipped_approved": skipped_approved,
            "skipped_empty_prompt": skipped_empty_prompt,
            "batch_size": batch_size,
            "max_retries_per_shot": max_retries,
            "pass_threshold": pass_threshold,
            "rubric_weights": weights,
            "auto_fail_rules_count": len(auto_fail_rules),
            "remaining_image_budget": remaining_budget,
            "max_image_gens": max_image_gens,
        }
        log(f"DRY RUN OK for {state['episode_id']} ({state['series']}): "
            f"{len(resolved_anchors)} anchor(s) verified, "
            f"{len(actionable_shots)} actionable shot(s), "
            f"{len(skipped_approved)} approved skipped, "
            f"{len(skipped_empty_prompt)} empty-prompt skipped, "
            f"budget {remaining_budget}/{max_image_gens}, threshold {pass_threshold}.")
        print(json.dumps(summary, indent=2))
        return

    if not actionable_shots:
        log(
            f"No actionable shots to generate for {state['episode_id']} "
            f"(approved skipped: {skipped_approved}, empty prompts skipped: {skipped_empty_prompt})."
        )
        print(json.dumps({
            "episode_id": state["episode_id"],
            "status": "nothing_to_do",
            "skipped_approved": skipped_approved,
            "skipped_empty_prompt": skipped_empty_prompt,
        }, indent=2))
        return

    keyframes_dir = episode_dir / "assets" / "keyframes"
    keyframes_dir.mkdir(parents=True, exist_ok=True)

    # ------------------------------------------------------------------
    # Phase 2: Initialize Persistent Critic
    # ------------------------------------------------------------------
    phase("Initialize Persistent Critic")

    anchor_listing = "\n".join(
        f"  - {k}: {resolve_repo_path(v)}" for k, v in anchors_map.items()
    )
    auto_fail_block = (
        "\n".join(f"  - {rule}" for rule in auto_fail_rules)
        if auto_fail_rules
        else "  - None specified; still auto-fail obvious photorealism/style drift."
    )

    critic_instructions = (
        "You are the strict persistent VLM Visual Continuity Critic for shortform-studio.\n"
        f"Series: {state['series']}\n"
        f"Episode: {state['episode_id']}\n"
        f"Series Bible (read this file on your first turn): {series_bible_abs}\n"
        "Master Character Anchors (compare candidates side-by-side against the relevant stills):\n"
        f"{anchor_listing}\n\n"
        "Scoring Rubric (exact max weights):\n"
        f"  - identity: 0-{weights.get('identity', 30)} (match silhouette, palette, face/helmet, signature props)\n"
        f"  - style: 0-{weights.get('style', 30)} (strict series style lock; zero drift)\n"
        f"  - safe_zone: 0-{weights.get('safe_zone', 20)} (subject centered in 9:16 safe zone: top 14%-bottom 78%, "
        "left 6%-right 85%; also readable inside center 4:5 IG grid crop)\n"
        f"  - artifacts: 0-{weights.get('artifacts', 20)} (no mangled hands, broken anatomy, garbled text, watermarks, or UI chrome)\n"
        f"Pass threshold: total >= {pass_threshold} AND auto_fail == false.\n\n"
        "Auto-Fail Rules:\n"
        f"{auto_fail_block}\n\n"
        "Maintain continuity memory across every shot you judge in this episode (lighting direction, "
        "armor/clothing wear, prop geometry, color grading). When a shot fails, return one crisp, "
        "actionable `textual_gradient_patch` telling the Prompt Patcher exactly what to add or remove."
    )

    critic = agent(
        prompt=critic_instructions,
        role="Episode Visual Critic",
        model="flash",
        workspace="inherit",
    )

    # Track the most recent approved keyframe when running sequentially (batch_size == 1).
    last_approved_abs: List[Optional[Path]] = [None]
    # Seed with the latest already-approved shot before the first actionable shot if present.
    if batch_size == 1:
        first_actionable_id = actionable_shots[0]["shot_id"]
        for s in all_shots:
            if s["shot_id"] == first_actionable_id:
                break
            if s.get("status") == "keyframe_approved":
                cand = resolve_keyframe_abs(s.get("keyframe_path"))
                if cand and cand.exists():
                    last_approved_abs[0] = cand

    async def generate_with_retry(
        gen_prompt: str,
        role_label: str,
    ) -> Dict[str, Any]:
        last_err: Optional[Exception] = None
        for retry_idx in range(len(TRANSIENT_BACKOFF_SECONDS) + 1):
            try:
                return await agent(
                    prompt=gen_prompt,
                    schema=IMAGE_RESULT_SCHEMA,
                    role=role_label,
                    type_name="image-generator",
                    workspace="inherit",
                )
            except Exception as ex:
                last_err = ex
                if retry_idx < len(TRANSIENT_BACKOFF_SECONDS):
                    delay = TRANSIENT_BACKOFF_SECONDS[retry_idx]
                    log(f"[{role_label}] Transient generation error ({ex}); retrying in {delay}s...")
                    await asyncio.sleep(delay)
        raise RuntimeError(str(last_err))

    async def process_shot(shot: Dict[str, Any]) -> Dict[str, Any]:
        sid = shot["shot_id"]
        prompt = str(shot.get("keyframe_prompt", "")).strip()
        char_keys: List[str] = list(shot.get("characters", []))
        anchor_paths = [resolve_repo_path(anchors_map[k]) for k in char_keys]
        anchor_paths_str = [str(p) for p in anchor_paths]

        raw_best_score = shot.get("best_candidate_score")
        best_score = int(raw_best_score) if isinstance(raw_best_score, (int, float)) else -1
        best_path = shot.get("best_candidate_path")

        for attempt in range(max_retries + 1):
            if int(budget.get("total_image_gens", 0)) >= max_image_gens:
                log(f"[{sid}] Image generation budget exhausted ({budget['total_image_gens']}/{max_image_gens}).")
                shot["status"] = "needs_human_review" if best_path else "budget_exhausted"
                save_state()
                return shot

            shot["keyframe_retries"] = attempt
            target_file = keyframes_dir / f"{sid}_v{attempt + 1}.jpg"
            log(f"[{sid}] Attempt {attempt + 1}/{max_retries + 1} -> {target_file.name}")

            continuity_block = ""
            if batch_size == 1 and last_approved_abs[0] and last_approved_abs[0].exists():
                continuity_block = (
                    f"Secondary scene-continuity reference (previous approved shot keyframe; "
                    f"keep lighting/palette/environment coherent, while master character anchors remain primary): "
                    f"{last_approved_abs[0]}\n"
                )

            style_block = f"Style suffix (preserve strictly): {style_suffix}\n" if style_suffix else ""
            neg_block = f"Avoid / negative prompt: {negative_prompt}\n" if negative_prompt else ""
            anchors_block = (
                f"Master character anchors (match identity/silhouette/props strictly): {anchor_paths_str}\n"
                if anchor_paths_str
                else "Master character anchors: none for this shot (environment/prop shot).\n"
            )

            gen_prompt = (
                f"Generate a vertical 9:16 (1080x1920) keyframe image for shot {sid} ({shot.get('time_range', '')}).\n"
                f"{anchors_block}"
                f"{continuity_block}"
                f"Shot prompt:\n{prompt}\n"
                f"{style_block}"
                f"{neg_block}"
                "Framing: Keep all critical faces, action, and props inside the universal 9:16 safe zone "
                "(top 14%-bottom 78%, left 6%-right 85%) and readable in a center 4:5 Instagram grid crop.\n"
                f"Save the image to: {target_file}\n"
                "Return JSON with `saved_path` set to the exact file path saved."
            )

            try:
                gen_result = await generate_with_retry(gen_prompt, f"Keyframe {sid} v{attempt + 1}")
            except Exception as ex:
                log(f"[{sid}] Image generation failed after retries: {ex}")
                shot["status"] = "generation_error"
                save_state()
                return shot

            saved_path_raw = str(gen_result.get("saved_path", "")).strip() or str(target_file)
            saved_abs = resolve_keyframe_abs(saved_path_raw) or target_file
            saved_rel = to_episode_rel(str(saved_abs))

            budget["total_image_gens"] = int(budget.get("total_image_gens", 0)) + 1
            shot["keyframe_path"] = saved_rel
            save_state()

            critic_turn_prompt = (
                f"Inspect candidate keyframe {saved_abs} for shot {sid} ({shot.get('time_range', '')}).\n"
                f"Compare it side-by-side against master character anchor(s): {anchor_paths_str}\n"
                f"Shot prompt intended: {prompt}\n"
                "Score identity, style, safe_zone, artifacts, check auto_fail rules, and return one "
                "concise textual_gradient_patch."
            )

            try:
                verdict = await critic(critic_turn_prompt, schema=CRITIC_SCHEMA)
            except Exception as ex:
                log(f"[{sid}] Critic failed: {ex}")
                shot["status"] = "critic_error"
                save_state()
                return shot

            # Enforce rubric math and auto-fail gating in Python.
            computed_total = (
                int(verdict["identity"])
                + int(verdict["style"])
                + int(verdict["safe_zone"])
                + int(verdict["artifacts"])
            )
            verdict["total"] = computed_total
            verdict["passed"] = (
                bool(verdict["passed"])
                and not bool(verdict["auto_fail"])
                and computed_total >= pass_threshold
            )
            shot["keyframe_score"] = verdict

            if computed_total > best_score:
                best_score = computed_total
                best_path = saved_rel
                shot["best_candidate_score"] = best_score
                shot["best_candidate_path"] = best_path

            log(
                f"[{sid}] Score {computed_total}/100 "
                f"(id={verdict['identity']}, style={verdict['style']}, "
                f"safe={verdict['safe_zone']}, art={verdict['artifacts']}, "
                f"auto_fail={verdict['auto_fail']}) -> {'PASS' if verdict['passed'] else 'FAIL'}"
            )

            if verdict["passed"]:
                shot["status"] = "keyframe_approved"
                shot["start_frame_anchor"] = saved_rel
                if batch_size == 1:
                    last_approved_abs[0] = saved_abs
                save_state()
                return shot

            save_state()

            if attempt < max_retries:
                patch_prompt = (
                    f"Revise this 9:16 keyframe prompt for shot {sid} to fix the visual critic failure.\n"
                    f"Original prompt:\n{prompt}\n"
                    f"Critic textual_gradient_patch: {verdict['textual_gradient_patch']}\n"
                    f"Auto-fail reason (if any): {verdict['auto_fail_reason']}\n"
                    f"Master character anchor keys: {char_keys}\n"
                    f"Style suffix to preserve: {style_suffix}\n"
                    f"Negative prompt to honor: {negative_prompt}\n"
                    "Return only the improved `revised_prompt` keeping 9:16 safe-zone framing and "
                    "character identity anchors intact."
                )
                try:
                    patch = await agent(
                        prompt=patch_prompt,
                        schema=PROMPT_PATCH_SCHEMA,
                        role=f"Prompt Patcher {sid}",
                        model="flash",
                        workspace="inherit",
                    )
                    revised = str(patch.get("revised_prompt", "")).strip()
                    if revised:
                        prompt = revised
                        shot["keyframe_prompt"] = prompt
                        save_state()
                except Exception as ex:
                    log(f"[{sid}] Prompt patcher failed ({ex}); retrying with previous prompt.")

        shot["status"] = "needs_human_review"
        save_state()
        final_patch = (shot.get("keyframe_score") or {}).get("textual_gradient_patch", "")
        log(
            f"[{sid}] Retries exhausted -> needs_human_review. "
            f"Best candidate: {best_path} ({best_score}/100). Last patch: {final_patch}"
        )
        return shot

    # ------------------------------------------------------------------
    # Phase 3: Run Keyframe Consistency Loop
    # ------------------------------------------------------------------
    if batch_size == 1:
        phase("Run Keyframe Consistency Loop (Sequential Pipeline)")
        await pipeline(actionable_shots, process_shot)
    else:
        phase(f"Run Keyframe Consistency Loop (Throttled Batches of {batch_size})")
        for i in range(0, len(actionable_shots), batch_size):
            batch = actionable_shots[i : i + batch_size]
            await parallel(batch, process_shot)

    del critic

    non_empty_shots = [s for s in all_shots if str(s.get("keyframe_prompt", "")).strip()]
    if non_empty_shots and all(s.get("status") == "keyframe_approved" for s in non_empty_shots):
        state["stage"] = "keyframes_approved"
    else:
        state["stage"] = "keyframes_review"
    save_state()

    counts: Dict[str, int] = {}
    for s in all_shots:
        st = str(s.get("status", "unknown"))
        counts[st] = counts.get(st, 0) + 1

    summary_out = {
        "episode_id": state["episode_id"],
        "stage": state["stage"],
        "status_counts": counts,
        "skipped_approved": skipped_approved,
        "skipped_empty_prompt": skipped_empty_prompt,
        "total_image_gens": budget.get("total_image_gens", 0),
        "max_image_gens": max_image_gens,
        "shots": [
            {
                "shot_id": s["shot_id"],
                "status": s.get("status"),
                "keyframe_path": s.get("keyframe_path"),
                "score": (s.get("keyframe_score") or {}).get("total"),
                "best_candidate_path": s.get("best_candidate_path"),
                "best_candidate_score": s.get("best_candidate_score"),
                "retries": s.get("keyframe_retries"),
            }
            for s in all_shots
        ],
    }

    log(
        f"Finished {state['episode_id']} -> stage='{state['stage']}', "
        f"counts={counts}, image_gens={budget.get('total_image_gens', 0)}/{max_image_gens}."
    )
    print(json.dumps(summary_out, indent=2))


await main()
