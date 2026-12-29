"""
Antigravity `run_workflow` runner for sequential AI video chaining.

Supports two interchangeable backends:
  - "gemini-omni" (default): Cloud Gemini Omni 1.2 Flash (`gemini-omni-1.2-flash`)
    via `scripts/gemini_omni_client.py` (official `gemini-api` CLI) with native
    9:16 vertical output, synchronized audio, up to 6 reference images, first/last
    frame interpolation, stateful conversational edits (`--previous-interaction-id`),
    multi-turn extensions, and `max_spend_usd` budget guardrails.
  - "comfyui" (local fallback): Local Wan 2.1 VACE GGUF via `scripts/comfyui_client.py`.

Reads `<episode_dir>/episode_state.json` and runs a strictly sequential `pipeline()`
over target shots:
  1. Anchors each shot to BOTH its master character still(s) (`character_anchors`)
     AND (when `chain_from_prev` is true) the previous approved shot's extracted
     `last_frame.png` or `interaction_id`.
  2. Renders the clip via the selected backend client.
  3. Extracts the rendered clip's final frame via `scripts/extract_last_frame.py`.
  4. Evaluates temporal coherence, identity retention, motion stability, safe zones,
     and series auto-fail rules using a persistent episode-wide VLM Clip Critic.
  5. On failure:
     - For `gemini-omni` when `edit_on_retry=True`, `interaction_id` exists,
       `auto_fail=False`, and `total >= 50`: retries via conversational edit
       (`--previous-interaction-id --mode edit`) using `textual_gradient_patch`.
     - Otherwise: patches the motion prompt with Motion Patcher and re-rolls fresh.
  6. Optionally applies `series/01-retro-32bit-action/scripts/ps1_crush.py` on
     approved Series 1 clips.

Usage (via Antigravity `run_workflow` tool):
    ScriptPath: "<workspace>/workflows/episode_video_loop.py"
    Args:
      - episode_dir (str, required): Path to episode directory.
      - shots (list[str], optional): Subset of shot_ids to process (default: all).
      - backend (str, optional): "gemini-omni" (default) or "comfyui".
      - resolution (str, optional): "360p", "720p" (default), "1080p", or "4k" (Omni).
      - aspect_ratio (str, optional): "9:16" (default) or "16:9" (Omni).
      - omni_model (str, optional): default "gemini-omni-1.2-flash".
      - edit_on_retry (bool, optional, default True): stateful edit on non-catastrophic retries.
      - max_spend_usd (float, optional): overrides budget.max_spend_usd (default 5.0).
      - model_tier (str, optional): "1.3b" or "14b" (ComfyUI fallback only).
      - comfyui_url (str, optional): default "http://127.0.0.1:8188" (ComfyUI fallback only).
      - apply_ps1_crush (bool, optional): defaults True for 01-retro-32bit-action.
      - force (bool, optional, default False): regenerate shots already clip-approved.
      - dry_run (bool, optional, default False): validate episode_state.json, helpers,
        FFmpeg, backend readiness, and (for Omni) offline CLI dry-run without spending credits.
"""

import json
import math
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional

MODEL_FILES = {
    "1.3b": "Wan2.1-VACE-1.3B-Q8_0.gguf",
    "14b": "Wan2.1_14B_VACE-Q4_K_M.gguf",
}
SHARED_TEXT_ENCODER = "umt5_xxl_fp8_e4m3fn_scaled.safetensors"
SHARED_VAE = "wan_2.1_vae.safetensors"

OMNI_COST_PER_SEC_USD = {
    "360p": 0.023,
    "720p": 0.070,
    "1080p": 0.104,
    "4k": 0.209,
}
VALID_BACKENDS = ("gemini-omni", "comfyui")
VALID_RESOLUTIONS = ("360p", "720p", "1080p", "4k")

CLIP_CRITIC_SCHEMA: Dict[str, Any] = {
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


def _find_ffmpeg() -> Optional[str]:
    found = shutil.which("ffmpeg")
    if found:
        return found
    if os.name == "nt":
        local_app = Path(os.environ.get("LOCALAPPDATA", ""))
        link = local_app / "Microsoft" / "WinGet" / "Links" / "ffmpeg.exe"
        if link.exists():
            return str(link)
        pkg_root = local_app / "Microsoft" / "WinGet" / "Packages"
        if pkg_root.exists():
            for match in sorted(pkg_root.glob("Gyan.FFmpeg*/**/bin/ffmpeg.exe"), reverse=True):
                if match.exists():
                    return str(match)
    return None


def _find_gemini_api() -> Optional[str]:
    env_override = os.environ.get("GEMINI_API_CLI", "").strip()
    if env_override and Path(env_override).exists():
        return str(Path(env_override).resolve())
    found = shutil.which("gemini-api")
    if found:
        return found
    exe_name = "gemini-api.exe" if os.name == "nt" else "gemini-api"
    candidates: List[Path] = []
    if os.name == "nt":
        local_app = os.environ.get("LOCALAPPDATA", "")
        user_profile = os.environ.get("USERPROFILE", "")
        if local_app:
            candidates.append(Path(local_app) / "Programs" / "gemini-api" / exe_name)
        if user_profile:
            candidates.append(Path(user_profile) / ".local" / "bin" / exe_name)
            candidates.append(Path(user_profile) / "bin" / exe_name)
    else:
        home = Path.home()
        candidates.extend([
            home / ".local" / "bin" / exe_name,
            home / "bin" / exe_name,
            Path("/usr/local/bin") / exe_name,
        ])
    for cand in candidates:
        if cand.exists():
            return str(cand.resolve())
    return None


def _parse_shot_duration_sec(shot: Dict[str, Any], has_end_or_extend: bool = False) -> int:
    """Resolve integer Omni clip duration (3-10s for 2-frame/extend, else 3-15s)."""
    raw_dur = shot.get("duration_sec")
    if raw_dur is not None:
        try:
            sec = int(math.ceil(float(raw_dur)))
        except (TypeError, ValueError):
            sec = 5
    else:
        tr = str(shot.get("time_range", ""))
        m = re.match(r"^\s*(\d+(?:\.\d+)?)\s*[-–]\s*(\d+(?:\.\d+)?)\s*s?\s*$", tr)
        if m:
            sec = int(math.ceil(float(m.group(2)) - float(m.group(1))))
        else:
            sec = 5
    max_s = 10 if has_end_or_extend else 15
    return max(3, min(max_s, sec))


def _estimate_omni_cost(duration_sec: int, resolution: str) -> float:
    rate = OMNI_COST_PER_SEC_USD.get(resolution.lower(), OMNI_COST_PER_SEC_USD["720p"])
    return round(max(0, int(duration_sec)) * rate, 3)


def _parse_json_output(text: str) -> Optional[Dict[str, Any]]:
    s = (text or "").strip()
    if not s:
        return None
    try:
        parsed = json.loads(s)
        return parsed if isinstance(parsed, dict) else None
    except json.JSONDecodeError:
        for line in reversed(s.splitlines()):
            line = line.strip()
            if line.startswith("{") and line.endswith("}"):
                try:
                    parsed = json.loads(line)
                    return parsed if isinstance(parsed, dict) else None
                except json.JSONDecodeError:
                    continue
    return None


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

    backend = str(args.get("backend") or state.get("video_backend") or "gemini-omni").lower()
    if backend not in VALID_BACKENDS:
        raise ValueError(f"Invalid backend '{backend}'. Choose from: {list(VALID_BACKENDS)}")

    resolution = str(args.get("resolution") or state.get("video_resolution") or "720p").lower()
    if resolution not in VALID_RESOLUTIONS:
        raise ValueError(f"Invalid resolution '{resolution}'. Choose from: {list(VALID_RESOLUTIONS)}")

    aspect_ratio = str(args.get("aspect_ratio", "9:16"))
    omni_model = str(args.get("omni_model", "gemini-omni-1.2-flash"))
    edit_on_retry = bool(args.get("edit_on_retry", True))
    use_master_refs = bool(args.get("use_master_refs", False))
    chain_mode = str(args.get("chain_mode", "last_frame")).lower()
    if chain_mode not in ("last_frame", "extend"):
        raise ValueError(f"Invalid chain_mode '{chain_mode}'. Choose from: ['last_frame', 'extend']")

    model_tier = str(args.get("model_tier", "1.3b")).lower()
    if model_tier not in MODEL_FILES:
        raise ValueError(f"Invalid model_tier '{model_tier}'. Choose from: {list(MODEL_FILES.keys())}")
    comfyui_url = str(args.get("comfyui_url", "http://127.0.0.1:8188")).rstrip("/")
    use_control_video = bool(args.get("use_control_video", False))
    default_crush = state.get("series") == "01-retro-32bit-action"
    apply_ps1_crush = bool(args.get("apply_ps1_crush", default_crush))

    def save_state() -> None:
        if dry_run:
            return
        tmp_path = state_path.with_suffix(".json.tmp")
        tmp_path.write_text(json.dumps(state, indent=2) + "\n", encoding="utf-8")
        tmp_path.replace(state_path)

    def resolve_repo_path(path_str: str) -> Path:
        p = Path(path_str)
        return p.resolve() if p.is_absolute() else (workspace_root / p).resolve()

    def resolve_ep_or_ws(stored: Optional[str]) -> Optional[Path]:
        if not stored:
            return None
        p = Path(stored)
        if p.is_absolute():
            return p.resolve()
        ep_cand = (episode_dir / p).resolve()
        if ep_cand.exists():
            return ep_cand
        return (workspace_root / p).resolve()

    def to_rel(path_obj: Path) -> str:
        resolved = path_obj.resolve()
        try:
            return resolved.relative_to(episode_dir).as_posix()
        except ValueError:
            try:
                return resolved.relative_to(workspace_root).as_posix()
            except ValueError:
                return resolved.as_posix()

    # ------------------------------------------------------------------
    # Phase 1: Preflight & Video Pipeline Validation
    # ------------------------------------------------------------------
    phase("Preflight & Video Pipeline Validation")

    missing_keys = [k for k in REQUIRED_STATE_KEYS if k not in state]
    if missing_keys:
        raise ValueError(f"episode_state.json missing required key(s): {', '.join(missing_keys)}")

    omni_client_py = workspace_root / "scripts" / "gemini_omni_client.py"
    comfy_client_py = workspace_root / "scripts" / "comfyui_client.py"
    extract_frame_py = workspace_root / "scripts" / "extract_last_frame.py"
    ps1_crush_py = workspace_root / "series" / "01-retro-32bit-action" / "scripts" / "ps1_crush.py"
    ffmpeg_bin = _find_ffmpeg()
    gemini_api_bin = _find_gemini_api()

    models_status: Dict[str, Any] = {}
    if backend == "comfyui":
        models_root = workspace_root / "ComfyUI" / "models"
        model_checks = {
            "unet_selected": models_root / "unet" / MODEL_FILES[model_tier],
            "text_encoder": models_root / "text_encoders" / SHARED_TEXT_ENCODER,
            "vae": models_root / "vae" / SHARED_VAE,
        }
        models_status = {k: {"path": str(v), "exists": v.exists()} for k, v in model_checks.items()}

    anchors_map: Dict[str, str] = state["character_anchors"]
    all_shots: List[Dict[str, Any]] = state["shots"]
    shot_by_id = {s["shot_id"]: s for s in all_shots if s.get("shot_id")}

    if requested_shots is not None:
        unknown = [sid for sid in requested_shots if sid not in shot_by_id]
        if unknown:
            raise ValueError(f"Requested shot_id(s) not found: {', '.join(unknown)}")
        target_shots = [shot_by_id[sid] for sid in requested_shots]
    else:
        target_shots = list(all_shots)

    budget: Dict[str, Any] = state["budget"]
    if args.get("max_retries") is not None:
        max_retries = int(args["max_retries"])
    else:
        max_retries = int(budget.get("max_retries_per_shot", 3))
    max_video_gens = int(budget.get("max_video_gens", 12))
    total_video_gens = int(budget.get("total_video_gens", 0))
    estimated_spend_usd = float(budget.get("estimated_spend_usd", 0.0))
    if args.get("max_spend_usd") is not None:
        max_spend_usd = float(args["max_spend_usd"])
    else:
        max_spend_usd = float(budget.get("max_spend_usd", 5.0))

    rubric: Dict[str, Any] = state.get("rubric") or {}
    pass_threshold = int(rubric.get("pass_threshold", 80))
    weights: Dict[str, int] = rubric.get("weights") or {
        "identity": 30,
        "style": 30,
        "safe_zone": 20,
        "artifacts": 20,
    }
    auto_fail_rules: List[str] = rubric.get("auto_fail_rules") or []
    series_bible_abs = resolve_repo_path(
        state.get("series_bible") or f"series/{state['series']}/SERIES_BIBLE.md"
    )
    style_suffix = str(state.get("style_suffix", "")).strip()
    negative_prompt = str(state.get("negative_prompt", "")).strip()

    actionable_shots: List[Dict[str, Any]] = []
    skipped_approved: List[str] = []
    skipped_missing_anchor: List[str] = []

    for shot in target_shots:
        sid = shot["shot_id"]
        existing_clip = resolve_ep_or_ws(shot.get("clip_path"))
        if not force and shot.get("status") == "clip_approved" and existing_clip and existing_clip.exists():
            skipped_approved.append(sid)
            continue
        start_path = resolve_ep_or_ws(shot.get("start_frame_anchor") or shot.get("keyframe_path"))
        if not start_path or not start_path.exists():
            log(f"[{sid}] Missing approved start_frame_anchor/keyframe_path; skipping video gen.")
            skipped_missing_anchor.append(sid)
            continue
        actionable_shots.append(shot)

    shot_estimates: List[Dict[str, Any]] = []
    estimated_pass_cost_usd = 0.0
    if backend == "gemini-omni":
        for shot in actionable_shots:
            has_end_or_ext = bool(shot.get("end_frame_target")) or (chain_mode == "extend" and bool(shot.get("chain_from_prev")))
            dur_s = _parse_shot_duration_sec(shot, has_end_or_extend=has_end_or_ext)
            cost_s = _estimate_omni_cost(dur_s, resolution)
            estimated_pass_cost_usd += cost_s
            shot_estimates.append({
                "shot_id": shot["shot_id"],
                "duration_sec": dur_s,
                "estimated_cost_usd": cost_s,
            })
        estimated_pass_cost_usd = round(estimated_pass_cost_usd, 3)

    if dry_run:
        cli_dry_run_ok: Optional[bool] = None
        cli_dry_run_detail: Any = None
        if backend == "gemini-omni" and omni_client_py.exists() and gemini_api_bin and actionable_shots:
            sample = actionable_shots[0]
            sample_start = resolve_ep_or_ws(sample.get("start_frame_anchor") or sample.get("keyframe_path"))
            sample_end = resolve_ep_or_ws(sample.get("end_frame_target"))
            sample_entering = list(sample.get("entering_characters") or [])
            if use_master_refs or bool(sample.get("use_master_refs")) or not (sample_start and sample_start.exists()):
                sample_refs = [
                    resolve_repo_path(anchors_map[k])
                    for k in sample.get("characters", [])
                    if k in anchors_map and resolve_repo_path(anchors_map[k]).exists()
                ]
            elif sample_entering:
                sample_refs = [
                    resolve_repo_path(anchors_map[k])
                    for k in sample_entering
                    if k in anchors_map and resolve_repo_path(anchors_map[k]).exists()
                ]
            else:
                sample_refs = []
            sample_dur = _parse_shot_duration_sec(
                sample,
                has_end_or_extend=bool(sample_end) or (chain_mode == "extend" and bool(sample.get("chain_from_prev"))),
            )
            sample_prompt = str(sample.get("motion_prompt") or sample.get("keyframe_prompt") or "").strip()
            sample_full = f"{sample_prompt}, {style_suffix}".strip(", ") if style_suffix else sample_prompt
            sample_out = episode_dir / "assets" / "clips" / f"{sample['shot_id']}_dry_run.mp4"
            dry_cmd = [
                sys.executable,
                str(omni_client_py),
                "generate",
                "--model", omni_model,
                "--prompt", sample_full,
                "--aspect-ratio", aspect_ratio,
                "--resolution", resolution,
                "--duration", str(sample_dur),
                "--output", str(sample_out),
                "--dry-run",
            ]
            if negative_prompt:
                dry_cmd.extend(["--negative-prompt", negative_prompt])
            if sample.get("audio_prompt"):
                dry_cmd.extend(["--audio-prompt", str(sample["audio_prompt"])])
            if sample_start and sample_start.exists():
                dry_cmd.extend(["--start-frame", str(sample_start)])
            if sample_end and sample_end.exists():
                dry_cmd.extend(["--end-frame", str(sample_end)])
            for ref in sample_refs:
                dry_cmd.extend(["--ref-image", str(ref)])
            dry_proc = subprocess.run(
                dry_cmd,
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                check=False,
            )
            cli_dry_run_ok = dry_proc.returncode == 0
            parsed_dry = _parse_json_output(dry_proc.stdout)
            cli_dry_run_detail = parsed_dry if parsed_dry is not None else (dry_proc.stderr.strip() or dry_proc.stdout.strip())

        summary: Dict[str, Any] = {
            "mode": "dry_run",
            "backend": backend,
            "episode_id": state["episode_id"],
            "series": state["series"],
            "apply_ps1_crush": apply_ps1_crush,
            "helpers": {
                "gemini_omni_client.py": omni_client_py.exists(),
                "comfyui_client.py": comfy_client_py.exists(),
                "extract_last_frame.py": extract_frame_py.exists(),
                "ps1_crush.py": ps1_crush_py.exists(),
                "ffmpeg": ffmpeg_bin,
                "gemini_api_bin": gemini_api_bin,
            },
            "total_shots": len(all_shots),
            "actionable_shots": [s["shot_id"] for s in actionable_shots],
            "skipped_approved": skipped_approved,
            "skipped_missing_anchor": skipped_missing_anchor,
            "remaining_video_budget": max(0, max_video_gens - total_video_gens),
            "max_video_gens": max_video_gens,
            "pass_threshold": pass_threshold,
        }
        if backend == "gemini-omni":
            summary.update({
                "omni_model": omni_model,
                "resolution": resolution,
                "aspect_ratio": aspect_ratio,
                "edit_on_retry": edit_on_retry,
                "use_master_refs": use_master_refs,
                "chain_mode": chain_mode,
                "max_retries": max_retries,
                "estimated_spend_usd": round(estimated_spend_usd, 3),
                "max_spend_usd": round(max_spend_usd, 3),
                "estimated_pass_cost_usd": estimated_pass_cost_usd,
                "shot_estimates": shot_estimates,
                "cli_dry_run_ok": cli_dry_run_ok,
            })
            if not cli_dry_run_ok and cli_dry_run_detail is not None:
                summary["cli_dry_run_error"] = cli_dry_run_detail
            log(
                f"DRY RUN OK for {state['episode_id']} ({state['series']}): "
                f"backend=gemini-omni ({omni_model} {resolution} {aspect_ratio}), "
                f"actionable={len(actionable_shots)}, est_pass=${estimated_pass_cost_usd:.3f}, "
                f"spend=${estimated_spend_usd:.3f}/${max_spend_usd:.2f}, "
                f"cli_dry_run_ok={cli_dry_run_ok}."
            )
        else:
            summary.update({
                "model_tier": model_tier,
                "unet_file": MODEL_FILES[model_tier],
                "comfyui_url": comfyui_url,
                "models": models_status,
            })
            log(
                f"DRY RUN OK for {state['episode_id']} ({state['series']}): "
                f"backend=comfyui model={MODEL_FILES[model_tier]}, ffmpeg={'YES' if ffmpeg_bin else 'NO'}, "
                f"actionable={len(actionable_shots)}, missing_start_frame={len(skipped_missing_anchor)}, "
                f"budget={max(0, max_video_gens - total_video_gens)}/{max_video_gens}."
            )
        print(json.dumps(summary, indent=2))
        return

    if not extract_frame_py.exists():
        raise FileNotFoundError("Missing scripts/extract_last_frame.py.")
    if not ffmpeg_bin:
        raise RuntimeError("FFmpeg not found. Install via: winget install Gyan.FFmpeg")
    if not actionable_shots:
        log(
            f"No actionable video shots for {state['episode_id']} "
            f"(approved skipped: {skipped_approved}, missing start frame: {skipped_missing_anchor})."
        )
        print(json.dumps({
            "episode_id": state["episode_id"],
            "backend": backend,
            "status": "nothing_to_do",
            "skipped_approved": skipped_approved,
            "skipped_missing_anchor": skipped_missing_anchor,
        }, indent=2))
        return

    if backend == "gemini-omni":
        if not omni_client_py.exists():
            raise FileNotFoundError("Missing scripts/gemini_omni_client.py.")
        if not gemini_api_bin:
            raise RuntimeError(
                "gemini-api CLI not found. Install via: "
                "iwr -useb https://raw.githubusercontent.com/google-gemini/gemini-api-cli/main/scripts/install.ps1 | iex"
            )
        health_proc = subprocess.run(
            [sys.executable, str(omni_client_py), "health"],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            check=False,
        )
        health_data = _parse_json_output(health_proc.stdout) or {}
        if health_proc.returncode != 0:
            raise RuntimeError(f"gemini_omni_client health check failed:\n{health_proc.stderr or health_proc.stdout}")
        if not health_data.get("auth_configured"):
            raise RuntimeError(
                "Gemini API key not configured yet. Run `gemini-api configure` in your terminal "
                "or set GEMINI_API_KEY, then re-run this workflow."
            )
    else:
        if not comfy_client_py.exists():
            raise FileNotFoundError("Missing scripts/comfyui_client.py.")
        health_proc = subprocess.run(
            [sys.executable, str(comfy_client_py), "--url", comfyui_url, "health"],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            check=False,
        )
        if health_proc.returncode != 0:
            raise RuntimeError(
                f"ComfyUI is not reachable at {comfyui_url}. Launch start_comfyui.bat first.\n"
                f"{health_proc.stderr}"
            )

    clips_dir = episode_dir / "assets" / "clips"
    frames_dir = episode_dir / "assets" / "frames"
    clips_dir.mkdir(parents=True, exist_ok=True)
    frames_dir.mkdir(parents=True, exist_ok=True)

    # ------------------------------------------------------------------
    # Phase 2: Initialize Persistent Clip Critic
    # ------------------------------------------------------------------
    phase("Initialize Persistent Clip Critic")

    anchor_listing = "\n".join(
        f"  - {k}: {resolve_repo_path(v)}" for k, v in anchors_map.items()
    )
    auto_fail_block = "\n".join(f"  - {r}" for r in auto_fail_rules) or "  - Auto-fail photorealism/style drift."

    critic = agent(
        prompt=(
            "You are the strict persistent VLM Clip Continuity Critic for shortform-studio.\n"
            f"Series: {state['series']}\nEpisode: {state['episode_id']}\n"
            f"Series Bible (read on first turn): {series_bible_abs}\n"
            f"Master Character Anchors:\n{anchor_listing}\n\n"
            "For each rendered clip, compare the START anchor frame, the EXTRACTED LAST FRAME, "
            "and the relevant master character anchor(s) side-by-side.\n"
            f"Weights: identity(0-{weights.get('identity', 30)}), style(0-{weights.get('style', 30)}), "
            f"safe_zone(0-{weights.get('safe_zone', 20)}), artifacts(0-{weights.get('artifacts', 20)}).\n"
            f"Pass threshold: total >= {pass_threshold} AND auto_fail == false.\n"
            f"Auto-fail rules:\n{auto_fail_block}\n"
            "Judge temporal drift, geometry/ink warping, safe-zone clipping, and continuity with prior shots."
        ),
        role="Episode Clip Critic",
        model="flash",
        workspace="inherit",
    )

    prev_last_frame: List[Optional[Path]] = [None]
    prev_interaction_id: List[Optional[str]] = [None]

    async def process_video_shot(shot: Dict[str, Any]) -> Dict[str, Any]:
        sid = shot["shot_id"]
        char_keys: List[str] = list(shot.get("characters", []))
        master_anchors = [resolve_repo_path(anchors_map[k]) for k in char_keys if k in anchors_map]
        approved_kf = resolve_ep_or_ws(shot.get("keyframe_path"))
        primary_ref = approved_kf if (approved_kf and approved_kf.exists()) else (master_anchors[0] if master_anchors else None)

        base_start = resolve_ep_or_ws(shot.get("start_frame_anchor") or shot.get("keyframe_path"))
        end_frame_target = resolve_ep_or_ws(shot.get("end_frame_target"))
        should_chain = bool(shot.get("chain_from_prev", False))
        active_start = (
            prev_last_frame[0]
            if (should_chain and prev_last_frame[0] and prev_last_frame[0].exists())
            else base_start
        )
        motion_prompt = str(shot.get("motion_prompt") or shot.get("keyframe_prompt") or "").strip()
        full_prompt = f"{motion_prompt}, {style_suffix}".strip(", ") if style_suffix else motion_prompt
        audio_prompt = str(shot.get("audio_prompt") or "").strip() or None
        control_video = resolve_ep_or_ws(shot.get("control_video_path"))

        pending_edit_id: Optional[str] = None
        pending_edit_prompt: Optional[str] = None

        for attempt in range(max_retries + 1):
            if int(budget.get("total_video_gens", 0)) >= max_video_gens:
                log(f"[{sid}] Video budget exhausted ({budget['total_video_gens']}/{max_video_gens}).")
                shot["status"] = "video_budget_exhausted"
                save_state()
                return shot

            use_extend = (
                backend == "gemini-omni"
                and chain_mode == "extend"
                and attempt == 0
                and should_chain
                and bool(prev_interaction_id[0])
                and not pending_edit_id
            )
            dur_s = _parse_shot_duration_sec(
                shot,
                has_end_or_extend=bool(end_frame_target) or use_extend,
            )
            shot_est_cost = _estimate_omni_cost(dur_s, resolution) if backend == "gemini-omni" else 0.0

            if backend == "gemini-omni":
                curr_spend = float(budget.get("estimated_spend_usd", 0.0))
                if curr_spend + shot_est_cost > max_spend_usd + 1e-9:
                    log(
                        f"[{sid}] Spend cap reached (${curr_spend:.3f} + ${shot_est_cost:.3f} > ${max_spend_usd:.2f})."
                    )
                    shot["status"] = "spend_cap_reached"
                    save_state()
                    return shot

            shot["clip_retries"] = attempt
            clip_out = clips_dir / f"{sid}_v{attempt + 1}.mp4"
            last_frame_out = frames_dir / f"{sid}_v{attempt + 1}_last.png"

            if backend == "gemini-omni":
                mode_label = "edit" if pending_edit_id else ("extend" if use_extend else "generate")
                log(
                    f"[{sid}] Omni attempt {attempt + 1}/{max_retries + 1} "
                    f"({mode_label}, {resolution}, {dur_s}s, ~${shot_est_cost:.3f}) -> {clip_out.name}"
                )
                cmd = [
                    sys.executable,
                    str(omni_client_py),
                    "generate",
                    "--model", omni_model,
                    "--prompt", pending_edit_prompt if pending_edit_id else full_prompt,
                    "--aspect-ratio", aspect_ratio,
                    "--resolution", resolution,
                    "--duration", str(dur_s),
                    "--output", str(clip_out),
                ]
                if negative_prompt:
                    cmd.extend(["--negative-prompt", negative_prompt])
                if audio_prompt and not pending_edit_id:
                    cmd.extend(["--audio-prompt", audio_prompt])

                if pending_edit_id:
                    cmd.extend(["--previous-interaction-id", pending_edit_id, "--mode", "edit"])
                elif use_extend and prev_interaction_id[0]:
                    cmd.extend(["--previous-interaction-id", prev_interaction_id[0], "--mode", "extend"])
                    for anchor in master_anchors:
                        if anchor.exists():
                            cmd.extend(["--ref-image", str(anchor)])
                else:
                    if active_start and active_start.exists():
                        cmd.extend(["--start-frame", str(active_start)])
                    if end_frame_target and end_frame_target.exists():
                        cmd.extend(["--end-frame", str(end_frame_target)])
                    entering_keys = list(shot.get("entering_characters") or [])
                    if use_master_refs or bool(shot.get("use_master_refs")) or not (active_start and active_start.exists()):
                        for anchor in master_anchors:
                            if anchor.exists():
                                cmd.extend(["--ref-image", str(anchor)])
                    elif entering_keys:
                        for ek in entering_keys:
                            if ek in anchors_map:
                                ea = resolve_repo_path(anchors_map[ek])
                                if ea.exists():
                                    cmd.extend(["--ref-image", str(ea)])
            else:
                log(f"[{sid}] ComfyUI attempt {attempt + 1}/{max_retries + 1} -> {clip_out.name} ({model_tier})")
                cmd = [
                    sys.executable,
                    str(comfy_client_py),
                    "--url", comfyui_url,
                    "render-vace",
                    "--model-tier", model_tier,
                    "--prompt", full_prompt,
                    "--negative-prompt", negative_prompt,
                    "--output", str(clip_out),
                    "--seed", str(42 + attempt * 101),
                ]
                if primary_ref and primary_ref.exists():
                    cmd.extend(["--ref-image", str(primary_ref)])
                if use_control_video and control_video and control_video.exists():
                    cmd.extend(["--control-video", str(control_video)])
                elif active_start and active_start.exists():
                    cmd.extend(["--start-frame", str(active_start)])

            render_proc = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                check=False,
            )
            if render_proc.returncode != 0 or not clip_out.exists():
                log(f"[{sid}] {backend} render failed: {(render_proc.stderr or render_proc.stdout).strip()}")
                shot["status"] = "video_generation_error"
                save_state()
                return shot

            budget["total_video_gens"] = int(budget.get("total_video_gens", 0)) + 1
            shot["clip_path"] = to_rel(clip_out)
            if backend == "gemini-omni":
                render_data = _parse_json_output(render_proc.stdout) or {}
                if render_data.get("interaction_id"):
                    shot["interaction_id"] = render_data["interaction_id"]
                actual_est = float(render_data.get("estimated_cost_usd", shot_est_cost))
                budget["estimated_spend_usd"] = round(
                    float(budget.get("estimated_spend_usd", 0.0)) + actual_est,
                    3,
                )

            ext_proc = subprocess.run(
                [sys.executable, str(extract_frame_py), str(clip_out), str(last_frame_out)],
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                check=False,
            )
            if ext_proc.returncode != 0 or not last_frame_out.exists():
                log(f"[{sid}] Last-frame extraction failed: {ext_proc.stderr.strip()}")
                shot["status"] = "frame_extract_error"
                save_state()
                return shot

            shot["extracted_last_frame"] = to_rel(last_frame_out)
            save_state()

            try:
                verdict = await critic(
                    f"Evaluate shot {sid} ({shot.get('time_range', '')}).\n"
                    f"Start anchor: {active_start}\n"
                    f"Extracted last frame: {last_frame_out}\n"
                    f"Master character anchors: {[str(p) for p in master_anchors]}\n"
                    f"Motion prompt: {pending_edit_prompt if pending_edit_id else full_prompt}\n"
                    "Score temporal/identity continuity, style lock, safe zone, and artifacts.",
                    schema=CLIP_CRITIC_SCHEMA,
                )
            except Exception as ex:
                log(f"[{sid}] Clip critic error: {ex}")
                shot["status"] = "clip_critic_error"
                save_state()
                return shot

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
            shot["clip_score"] = verdict
            log(
                f"[{sid}] Clip score {computed_total}/100 (auto_fail={verdict['auto_fail']}) "
                f"-> {'PASS' if verdict['passed'] else 'FAIL'}"
            )

            if verdict["passed"]:
                final_clip = clip_out
                if apply_ps1_crush and ps1_crush_py.exists():
                    crushed = clips_dir / f"{sid}_v{attempt + 1}_ps1.mp4"
                    crush_proc = subprocess.run(
                        [sys.executable, str(ps1_crush_py), str(clip_out), str(crushed)],
                        capture_output=True,
                        text=True,
                        encoding="utf-8",
                        errors="replace",
                        check=False,
                    )
                    if crush_proc.returncode == 0 and crushed.exists():
                        final_clip = crushed
                        shot["crushed_clip_path"] = to_rel(crushed)
                    else:
                        log(f"[{sid}] Warning: ps1_crush.py failed: {crush_proc.stderr.strip()}")
                shot["status"] = "clip_approved"
                shot["clip_path"] = to_rel(final_clip)
                prev_last_frame[0] = last_frame_out
                if shot.get("interaction_id"):
                    prev_interaction_id[0] = str(shot["interaction_id"])
                save_state()
                return shot

            save_state()
            if attempt < max_retries:
                can_stateful_edit = (
                    backend == "gemini-omni"
                    and edit_on_retry
                    and bool(shot.get("interaction_id"))
                    and not bool(verdict["auto_fail"])
                    and computed_total >= 50
                )
                if can_stateful_edit:
                    pending_edit_id = str(shot["interaction_id"])
                    patch_text = str(verdict.get("textual_gradient_patch", "")).strip()
                    pending_edit_prompt = (
                        f"{patch_text} Keep everything else the same."
                        if patch_text
                        else "Fix the minor framing and ink-line drift. Keep everything else the same."
                    )
                    log(f"[{sid}] Scheduling stateful Omni edit retry on interaction {pending_edit_id}.")
                else:
                    pending_edit_id = None
                    pending_edit_prompt = None
                    try:
                        patch = await agent(
                            prompt=(
                                f"Revise this video motion prompt for shot {sid} to fix the clip critic failure.\n"
                                f"Original: {motion_prompt}\n"
                                f"Critic patch: {verdict['textual_gradient_patch']}\n"
                                f"Auto-fail reason: {verdict['auto_fail_reason']}\n"
                                "Preserve rigid geometry/ink line stability and 9:16 safe-zone framing."
                            ),
                            schema=PROMPT_PATCH_SCHEMA,
                            role=f"Motion Patcher {sid}",
                            model="flash",
                            workspace="inherit",
                        )
                        revised = str(patch.get("revised_prompt", "")).strip()
                        if revised:
                            motion_prompt = revised
                            full_prompt = f"{motion_prompt}, {style_suffix}".strip(", ") if style_suffix else motion_prompt
                            shot["motion_prompt"] = motion_prompt
                            save_state()
                    except Exception as ex:
                        log(f"[{sid}] Motion patcher error ({ex}); retrying with prior prompt.")

        # Always propagate the latest extracted frame so 1-pass (max_retries=0)
        # sequential chains stay seamless even if a shot lands slightly below threshold.
        if shot.get("extracted_last_frame"):
            cand_last = resolve_ep_or_ws(shot.get("extracted_last_frame"))
            if cand_last and cand_last.exists():
                prev_last_frame[0] = cand_last
        shot["status"] = "clip_needs_human_review"
        save_state()
        return shot

    # ------------------------------------------------------------------
    # Phase 3: Run Sequential Video Chaining Pipeline
    # ------------------------------------------------------------------
    phase("Run Sequential Video Chaining Pipeline")
    await pipeline(actionable_shots, process_video_shot)
    del critic

    if all(s.get("status") == "clip_approved" for s in target_shots):
        state["stage"] = "clips_approved"
    else:
        state["stage"] = "clips_review"
    save_state()

    print(json.dumps({
        "episode_id": state["episode_id"],
        "backend": backend,
        "stage": state["stage"],
        "total_video_gens": budget.get("total_video_gens", 0),
        "max_video_gens": max_video_gens,
        "estimated_spend_usd": round(float(budget.get("estimated_spend_usd", 0.0)), 3),
        "max_spend_usd": round(max_spend_usd, 3),
        "shots": [
            {
                "shot_id": s["shot_id"],
                "status": s.get("status"),
                "clip_path": s.get("clip_path"),
                "interaction_id": s.get("interaction_id"),
                "extracted_last_frame": s.get("extracted_last_frame"),
            }
            for s in all_shots
        ],
    }, indent=2))


await main()
