# Agentic Orchestration for Consistent Short-Form Video Clips (Antigravity Blueprint)

Research and architecture guide for building **orchestrator + subagent feedback loops** inside `shortform-studio`, purpose-built for **Google Antigravity** (`run_workflow`, interactive subagents, `.agents/hooks.json`, and the standalone `google-antigravity` Python SDK).

---

## 1. Executive Summary: Why Linear Pipelines Fail

Linear *"prompt → generate image → animate → stitch"* workflows break down on short-form series because errors compound silently at every hop:

- **Identity drift:** Characters subtly change armor plates, face shape, glasses, or color palette between shots.
- **Temporal morphing:** High-motion I2V generations smooth out PS1 low-poly seams (`01-retro-32bit-action`) or warp thick cel-shaded ink lines (`02-gta-satire-cartoon`).
- **Context amnesia:** One-shot agents forget which prop, lighting angle, or joke beat ended the previous clip.
- **Wasted spend:** A bad keyframe baked into Shot 2 forces expensive re-renders of Shots 2, 3, and 4 downstream.

A **closed-loop orchestrator architecture** solves this by placing a **persistent VLM Visual Critic** and a **shared episode state manifest (`episode_state.json`)** between every production stage — rejecting drifted frames *before* animating and chaining approved boundary frames forward.

---

## 2. Research Synthesis: Modern Multi-Agent Video Consistency Loops (2025–2026)

Current production-tested frameworks (*StoryAgent*, *MovieAgent*, and *VideoAgent*) converge on four core patterns:

| Pattern | Source Concept | How It Applies to `shortform-studio` |
|---|---|---|
| **Studio Crew Decomposition** | *MovieAgent* (hierarchical CoT Director / Screenwriter / Storyboard / Location) | Split responsibilities across isolated specialist subagents instead of one bloated prompt doing writing, art direction, QA, and analytics. |
| **Dual-Anchor Identity Locking** | *StoryAgent* (customized identity embeddings across cuts) + ComfyUI / Kling Elements | Every shot references **both** the master character still (`series/<name>/assets/characters/*.jpg`) **and** the locked series style suffix (`SERIES_BIBLE.md`). |
| **First / Last-Frame Chaining** | Modern Kling / Veo 3.1 / ComfyUI `@Image1` + `@Image2` workflows | Extract the **approved final frame** of Shot `N-1` and pass it as the **spatial/temporal start frame** of Shot `N` so cuts stay physically coherent. |
| **Textual-Gradient Critic Loop** | *VideoAgent* (DAG orchestration + observer/critic feedback) | A multimodal VLM critic inspects generated assets against the character stills, emits a structured JSON score + natural-language `textual_gradient_patch`, and triggers **targeted prompt/seed repairs** (not blind re-rolls). |

### Draft-to-Final Cost Discipline
- Generate and lint **scripts + static keyframes first** (cheap/fast) before touching paid video-generation APIs.
- Use **low-res drafts** (e.g., 480p/720p) to verify motion vectors and silhouette stability before upscaling/exporting final 1080×1920 clips.
- Route models by tier: lighter/faster tier (`flash`) for linting, metadata, and rapid rubric checks; stronger tier (`inherit` / `pro`) for directing, tricky critic disputes, and script punch-up.

---

## 3. Antigravity-Native Orchestration Stack

Antigravity gives you **three complementary orchestration engines** plus **workspace lifecycle hooks**:

| Layer | Antigravity Primitive | Best Role in This Studio | Key Behaviors to Design Around |
|---|---|---|---|
| **Engine 1: Dynamic Workflow Scripts** *(Primary In-Workspace Loop)* | `run_workflow` (Python 3.8+ with top-level `await`, `phase`, `agent`, `parallel`, `pipeline`, `call_tool`, `trajectory`) | Running repeatable multi-step episode pipelines with loops, branching, strict JSON schemas, and persistent critic agents right inside the workspace. | Agents do **not** see the script or each other — pass explicit file paths and state in prompts. Keep `workspace="inherit"` for media files (`"branch"`/`"share"` are ephemeral and deleted on exit). One failure inside `parallel()` cancels siblings, so batch safely. |
| **Engine 2: Interactive Subagents** *(Human-in-the-Loop)* | `define_subagent`, `invoke_subagent`, `send_message`, built-in `image-generator` & `browser` | Creative checkpoints where *you* approve character sheets, storyboard stills, or spending video credits — plus live YouTube Studio retention inspection via `browser`. | Never poll subagents in a loop; wait for completion messages. Throttle parallel `image-generator` calls to avoid HTTP 429 bursts. |
| **Engine 3: Standalone Python SDK** *(Headless Batch Factory)* | `google-antigravity` SDK (`Agent`, `LocalAgentConfig`, `SubagentConfig`, `CapabilitiesConfig`, `BudgetConfig`, MCP tools) | Automated overnight/CLI batch production wrapping external ComfyUI, Kling, Veo 3, Chatterbox / VoiceStudio, and FFmpeg services via Python tools or MCP servers. | Enforces hard spend ceilings via `BudgetConfig` (`max_model_calls`, `max_tool_calls`, `max_total_tokens`) + `StopReason`, Pydantic `response_schema`, and multimodal `Image.from_file(...)`. |
| **Workspace Guardrails** | `.agents/hooks.json` (`PreToolUse`, `PostToolUse`, `SessionStart`, `PreInvocation`, `PostInvocation`, `Stop`) | Enforcing human approval gates before publishing, auto-running `scripts/lint_short.py`, and preventing premature stops mid-batch. | Synchronous `type: "command"` hooks using camelCase protojson on `stdin`/`stdout`. User/workspace hooks fail open on error; check `continuationActive` inside `Stop` hooks to prevent infinite loops. |

---

## 4. Target Architecture for `shortform-studio`

```mermaid
flowchart TD
    U["User Brief or Retention Trigger"] --> O["Orchestrator Agent (run_workflow / SDK)"]
    O <--> S["episode_state.json (Shared Manifest & Retry Counters)"]

    subgraph Loop1["Inner Loop 1: Script & Lint"]
        W["Showrunner / Writer Subagent"] --> L["lint_short.py + short-humanizer"]
        L -->|"Fail (cliché / duration / safety)"| W
    end

    subgraph Loop2["Inner Loop 2: Keyframe Consistency"]
        P["Prompt & Continuity Director"] --> K["Keyframe Artist (image-generator / Flux / MJ)"]
        K --> C["Persistent VLM Visual Critic"]
        C -->|"Fail (identity / style drift, retries < 3)"| P
    end

    subgraph Loop3["Inner Loop 3: Sequential Video Chaining"]
        M["Motion & Audio Producer (Kling / Veo / Runway / Chatterbox / VoiceStudio)"] --> EX["Boundary Frame Extractor (FFmpeg)"]
        EX --> VC["Clip Critic (Start vs End Frame vs Master Cast)"]
        VC -->|"Fail (morph / flicker, retries < 3)"| M
        VC -->|"Pass: chain last_frame -> next start_frame"| M
    end

    O --> W
    L -->|"Pass + Human Approval"| P
    C -->|"All Keyframes Approved"| M
    VC -->|"All Clips Approved"| POST["Post & Export (ps1_crush.py / HUD / Captions)"]
    POST --> HG["Human-in-the-Loop Publish Gate"]
    HG --> PUB["YouTube Shorts & Instagram Reels"]
    PUB --> RET["Retention Analyst (analyze_retention.py / browser)"]
    RET -->|"Outer Loop: Update analytics/learnings.md"| W
```

### The 6 Specialist Subagents
1. **Showrunner / Writer (`writer`):** Reads `SERIES_BIBLE.md`, `VOICE.md`, and `analytics/learnings.md`; drafts `script.md` + `brief.md` using `short-hook`, `short-script`, and `short-humanizer` (plus `gtasatire-episode-writer` for Series 2).
2. **Prompt & Continuity Director (`director`):** Converts approved beats into dual-anchored image/video prompts (`prompts.md`), embedding master character anchors, negative prompts, and applying any `textual_gradient_patch` returned by the critic.
3. **Keyframe Artist (`artist`):** Generates 9:16 vertical stills via built-in `image-generator` (Phase 1) or Midjourney/Flux/ComfyUI MCP tools (Phase 2).
4. **Persistent VLM Visual Critic (`critic`):** Keeps conversation context across the **entire episode** (via callable `critic = agent(...)` in `run_workflow` or a dedicated SDK agent) so it remembers Shot 1's lighting, armor wear, and framing when judging Shots 2–6. Compares generated frames side-by-side against `assets/characters/*.jpg`.
5. **Motion & Audio Producer (`producer`):** Routes each shot to the best video model (Kling / Veo 3 / Runway / Wan), manages lip-sync + local Chatterbox / VoiceStudio tracks, and chains `last_frame` → next `first_frame`.
6. **Post & Retention Analyst (`analyst`):** Runs `ps1_crush.py` (Series 1), checks safe zones, verifies loop snap-back, runs `scripts/analyze_retention.py` post-publish, and updates `analytics/learnings.md`.

---

## 5. The State Contract (`episode_state.json`)

Because `run_workflow` agents cannot see each other's memory or the Python script's variables, **persist every decision, file path, score, and retry counter** inside `series/<series>/episodes/epNNN-<slug>/episode_state.json`. This makes pipelines crash-safe, resumable, and auditable.

```json
{
  "episode_id": "ep001-foundry-breach",
  "series": "01-retro-32bit-action",
  "stage": "keyframes",
  "character_anchors": {
    "unit07": "series/01-retro-32bit-action/assets/characters/01-unit07-hellbreacher.jpg",
    "scrapper": "series/01-retro-32bit-action/assets/characters/03-mk4-scrapper.jpg"
  },
  "budget": {
    "max_retries_per_shot": 3,
    "total_image_gens": 0,
    "max_image_gens": 18,
    "total_video_gens": 0,
    "max_video_gens": 12
  },
  "shots": [
    {
      "shot_id": "s01",
      "time_range": "0.0-2.5s",
      "characters": ["unit07"],
      "keyframe_prompt": "...",
      "keyframe_path": "assets/keyframes/s01_v2.jpg",
      "keyframe_retries": 1,
      "keyframe_score": {
        "identity": 27,
        "style": 28,
        "safe_zone": 18,
        "artifacts": 18,
        "total": 91,
        "passed": true,
        "textual_gradient_patch": ""
      },
      "start_frame_anchor": "assets/keyframes/s01_v2.jpg",
      "end_frame_target": null,
      "clip_path": null,
      "extracted_last_frame": null,
      "clip_retries": 0,
      "status": "keyframe_approved"
    }
  ]
}
```

### Critic Verdict Rubric (`0–100`, Pass Threshold `>= 80`)
- **`identity` (`0–30`):** Does the character unmistakably match the master still in `assets/characters/` (silhouette, palette, signature props, face/helmet)?
- **`style` (`0–30`):** Strict series lock (PS1 low-poly vs. cel-shaded GTA-TV cartoon). Automatic fail if photorealism creeps in.
- **`safe_zone` (`0–20`):** Subject centered cleanly inside 9:16 safe corridor (`top 14%–bottom 78%`, `left 6%–right 85%`) and readable in a 4:5 IG grid crop.
- **`artifacts` (`0–20`):** No mangled hands, garbled text/logos, broken anatomy, or unwanted watermarks/UI chrome.
- **`textual_gradient_patch`:** Single crisp instruction telling the Director *exactly* what to add/remove on retry (e.g., *"Lower specular highlights and emphasize blocky polygonal visor seams; crop camera back 10% so helmet clears top 14% UI zone"*).

---

## 6. Series-Specific Loop Tuning

| Dimension | `01-retro-32bit-action` | `02-gta-satire-cartoon` |
|---|---|---|
| **Identity Anchor Check** | Chunky armor plates, cracked amber visor (Unit-07), white geometric vest motif (Graveyard), chrome ribs & red pixel eyes (Scrapper), bolted jaw & chaingun arm (Ironjaw). | Thick black ink outlines, exact silhouette proportions, signature props (scoped leaf blower, iced-matcha jetpack, traffic cone, sparking TV mic). |
| **Style-Drift Auto-Fail** | Smooth Unreal Engine lighting, PBR glossy skin/metal, bokeh, anti-aliased HD curves. | Photorealistic faces, real-world politician likenesses, 3D uncanny valley, gibberish text on billboards. |
| **Motion Guardrail** | Low-to-moderate Kling motion weight so polygons stay rigid; chain `last_frame` for corridor pushes. | High-energy Kling bursts + Runway Act-One / Kling Lip-Sync on talking close-ups; keep rapid 1.5–3s cut timing. |
| **Extra Automated Gate** | Confirm `scripts/ps1_crush.py` nearest-neighbor + CRT pass preserves legibility of HUD & silhouette. | Confirm **equal-opportunity satire & monetization safety** (both extremes mocked equally, zero slurs/hate speech/gore). |
| **Loop Verification** | Compare final frame flash/cut against `s01` frame `0.0s` for seamless corridor/reload reset. | Verify deadpan Brenda cutaway or VHS static bumper snaps cleanly back into `0.0s` chaos cold-open. |

---

## 7. Reference Implementation Blueprints

### Blueprint A — `run_workflow` Dynamic Orchestrator (Antigravity Built-In)
Save a workflow script (e.g. `workflows/episode_keyframe_loop.py`) and invoke it via `run_workflow(ScriptPath=..., Args={...}, Description=...)`.

```python
# Purpose-built for Antigravity run_workflow (Python 3.8+, top-level await)
import json
from pathlib import Path

CRITIC_SCHEMA = {
    "type": "object",
    "properties": {
        "identity": {"type": "integer"},
        "style": {"type": "integer"},
        "safe_zone": {"type": "integer"},
        "artifacts": {"type": "integer"},
        "total": {"type": "integer"},
        "passed": {"type": "boolean"},
        "textual_gradient_patch": {"type": "string"},
    },
    "required": ["identity", "style", "safe_zone", "artifacts", "total", "passed", "textual_gradient_patch"],
}

PROMPT_PATCH_SCHEMA = {
    "type": "object",
    "properties": {"revised_prompt": {"type": "string"}},
    "required": ["revised_prompt"],
}

episode_dir = Path(args["episode_dir"])
state_path = episode_dir / "episode_state.json"
state = json.loads(state_path.read_text(encoding="utf-8"))
max_retries = state["budget"]["max_retries_per_shot"]

phase("Initialize Persistent Critic")
# Callable agent keeps episode-wide memory across all shots so continuity holds.
critic = agent(
    prompt=(
        "You are a strict VLM visual continuity critic for shortform-studio. "
        "Read the series SERIES_BIBLE.md and compare every generated keyframe "
        "against the master character stills in assets/characters/. "
        "Score identity(0-30), style(0-30), safe_zone(0-20), artifacts(0-20). "
        "Set passed=true only if total >= 80 and no auto-fail drift occurred. "
        "Return one concise textual_gradient_patch explaining the exact fix."
    ),
    role="Episode Visual Critic",
    model="flash",
    workspace="inherit",
)

async def process_shot(shot):
    prompt = shot["keyframe_prompt"]
    anchors = [state["character_anchors"][c] for c in shot["characters"]]
    for attempt in range(max_retries + 1):
        shot["keyframe_retries"] = attempt
        log(f"[{shot['shot_id']}] attempt {attempt + 1}/{max_retries + 1}")

        # Generate keyframe via image-generator subagent (workspace="inherit" keeps files on disk)
        out_path = await agent(
            prompt=(
                f"Generate a vertical 9:16 keyframe image using master anchors {anchors} "
                f"for style/identity consistency.\nPrompt:\n{prompt}\n"
                f"Save under {episode_dir / 'assets' / 'keyframes'} and return only the saved path."
            ),
            schema={"type": "string"},
            role=f"Keyframe {shot['shot_id']} v{attempt + 1}",
            type_name="image-generator",
            workspace="inherit",
        )
        shot["keyframe_path"] = out_path
        state["budget"]["total_image_gens"] += 1

        verdict = await critic(
            f"Inspect {out_path} side-by-side with master anchors {anchors} for shot "
            f"{shot['shot_id']} ({shot['time_range']}). Score and decide pass/fail.",
            schema=CRITIC_SCHEMA,
        )
        shot["keyframe_score"] = verdict

        if verdict["passed"]:
            shot["status"] = "keyframe_approved"
            state_path.write_text(json.dumps(state, indent=2), encoding="utf-8")
            return shot

        # Targeted prompt rewrite using textual gradient before next retry
        patch = await agent(
            prompt=(
                f"Revise this image prompt to fix the critic failure.\n"
                f"Original: {prompt}\n"
                f"Critic feedback: {verdict['textual_gradient_patch']}\n"
                f"Keep 9:16 safe-zone framing and master character anchors intact."
            ),
            schema=PROMPT_PATCH_SCHEMA,
            role=f"Prompt Patcher {shot['shot_id']}",
            model="flash",
        )
        prompt = patch["revised_prompt"]
        shot["keyframe_prompt"] = prompt

    shot["status"] = "needs_human_review"
    state_path.write_text(json.dumps(state, indent=2), encoding="utf-8")
    return shot

phase("Run Keyframe Consistency Loop (Throttled Batches of 2)")
shots = state["shots"]
for i in range(0, len(shots), 2):
    batch = shots[i : i + 2]
    await parallel(batch, process_shot)
```

> **Why batches of 2 instead of `parallel(all_shots, ...)`?**
> 1. Prevents HTTP 429 capacity bursts (observed when launching 8 `image-generator` calls simultaneously).
> 2. Limits wasted work because `parallel()` cancels all sibling tasks if a single call fails.
> 3. For **video clip chaining** (Loop 3), swap `parallel()` for `pipeline(shots, render_and_chain_clip)` so Shot `N` always receives Shot `N-1`'s extracted `last_frame`.

---

### Blueprint B — Standalone `google-antigravity` Python SDK Runner (Headless Factory)
Use this when wrapping external video/audio APIs (Kling, Veo 3, ComfyUI, Chatterbox / VoiceStudio, FFmpeg) as Python tools or MCP servers for unattended batch runs.

```python
import asyncio
import pydantic
from google.antigravity import Agent, LocalAgentConfig, types
from google.antigravity.types import Image


class CriticVerdict(pydantic.BaseModel):
    identity: int
    style: int
    safe_zone: int
    artifacts: int
    total: int
    passed: bool
    textual_gradient_patch: str


async def main() -> None:
    critic_agent = types.SubagentConfig(
        name="visual_critic",
        description="Scores keyframes against master character stills and returns a repair patch.",
        capabilities=types.SubagentCapabilities(
            enabled_tools=[types.BuiltinTools.VIEW_FILE],
            agent_behavior=types.AgentBehavior.AUTONOMOUS,
        ),
    )

    director_agent = types.SubagentConfig(
        name="continuity_director",
        description="Rewrites shot prompts using critic textual gradients and triggers renders.",
        capabilities=types.SubagentCapabilities(
            enabled_tools=[
                types.BuiltinTools.VIEW_FILE,
                types.BuiltinTools.GENERATE_IMAGE,
                types.BuiltinTools.START_SUBAGENT,
            ],
            allowed_subagents=["visual_critic"],
            agent_behavior=types.AgentBehavior.AUTONOMOUS,
        ),
    )

    config = LocalAgentConfig(
        subagents=[director_agent, critic_agent],
        response_schema=CriticVerdict,
        capabilities=types.CapabilitiesConfig(
            enable_subagents=True,
            max_subagent_depth=3,
            allowed_subagents=["continuity_director"],
        ),
        budget_config=types.BudgetConfig(
            max_model_calls=24,
            max_tool_calls=40,
            max_total_tokens=200_000,
        ),
    )

    async with Agent(config) as orchestrator:
        master_ref = Image.from_file(
            "series/01-retro-32bit-action/assets/characters/01-unit07-hellbreacher.jpg"
        )
        candidate = Image.from_file("assets/keyframes/s01_v1.jpg")
        response = await orchestrator.chat([
            "Compare candidate frame (image 2) against master anchor (image 1) and return CriticVerdict.",
            master_ref,
            candidate,
        ])
        verdict = await response.structured_output()
        if response.stop_reason != types.StopReason.UNSPECIFIED:
            print(f"Stopped early: {response.stop_reason}")
        print(verdict)


if __name__ == "__main__":
    asyncio.run(main())
```

---

### Blueprint C — Workspace Lifecycle Guardrails (`.agents/hooks.json`)
Optional `.agents/hooks.json` example using Antigravity's verified camelCase command-hook contract:

```json
{
  "shortform-publish-gate": {
    "enabled": true,
    "PreToolUse": [
      {
        "matcher": "run_command",
        "hooks": [
          {
            "type": "command",
            "command": "python ../scripts/hooks/check_publish_gate.py",
            "timeout": 10
          }
        ]
      }
    ]
  },
  "shortform-auto-lint": {
    "enabled": true,
    "PostToolUse": [
      {
        "matcher": "write_file|edit_file",
        "hooks": [
          {
            "type": "command",
            "command": "python ../scripts/hooks/auto_lint_episode.py",
            "timeout": 15
          }
        ]
      }
    ]
  },
  "shortform-batch-stop-check": {
    "enabled": false,
    "Stop": [
      {
        "type": "command",
        "command": "python ../scripts/hooks/verify_batch_state.py",
        "timeout": 10
      }
    ]
  }
}
```

**Contract reminders:**
- `PreToolUse` returns `{"decision": "ask", "reason": "..."}` (or `"allow"` / `"deny"` / `"force_ask"`) to enforce human sign-off on publish/upload scripts.
- `PostToolUse` returns `{}` (or `{"overwriteResult": "..."}`).
- `Stop` inspects `continuationActive` in stdin JSON — only return `{"decision": "continue", "reason": "..."}` when `continuationActive` is `false` so you never trap the agent in an infinite loop.

---

## 8. Failure Modes, Rate-Limit Handling & Cost Controls

| Risk | Mitigation |
|---|---|
| **HTTP 429 capacity exhaustion on image/video gens** | Observed in practice when launching 8 parallel `image-generator` calls. Cap concurrent media subagents at **2–3 per batch** with exponential backoff / retry-after sleep. |
| **Infinite critic–artist loop** | Hard cap `max_retries_per_shot = 3` in `episode_state.json`. On exhaustion, mark `needs_human_review` and surface both best candidate + critic complaint instead of burning credits. |
| **Lost media inside ephemeral workspaces** | Always set `workspace="inherit"` for media-generating workflow agents (`"branch"` and `"share"` delete their workspace on exit). |
| **Silent drift across 5+ shots** | Always pass the **original master character still** *plus* the previous shot's `last_frame` (dual anchoring) — never chain only from Shot `N-1`, which causes generational degradation ("photocopy drift"). |
| **`parallel()` fail-fast cancellation** | Batch small chunks (`2–3`), catch/log retryable errors inside `process_shot`, and write `episode_state.json` after every approved shot so reruns resume cleanly. |
| **Runaway API spend (Phase 3)** | Set `BudgetConfig(max_model_calls=..., max_tool_calls=..., max_total_tokens=...)` and inspect `StopReason`. Require human approval between **Keyframe Approval → Paid Video Generation → Publish**. |

---

## 9. Phased Implementation Roadmap

1. **Phase 1 — Zero External APIs (Works Today Inside Antigravity)** ✅ *Implemented*
   - Added `episode_state.json` to `episodes/_template/` in both series (and `series/_template/`), stamped by `scripts/new_episode.py` and validated by `scripts/lint_short.py`.
   - Implemented the Blueprint A `run_workflow` script at [`workflows/episode_keyframe_loop.py`](workflows/episode_keyframe_loop.py) (with `dry_run`, `batch_size`, `shots`, `force`, transient retry backoff, and Python-enforced rubric gating).
   - Ready to generate consistent 9:16 storyboard keyframes using Antigravity's built-in `image-generator` + persistent VLM critic against the 8 approved character stills in `assets/characters/`.
2. **Phase 2 — Video & Audio Chaining Automation** ✅ *Implemented*
   - Installed FFmpeg (`Gyan.FFmpeg`) so `series/01-retro-32bit-action/scripts/ps1_crush.py` runs locally.
   - Added [`scripts/extract_last_frame.py`](scripts/extract_last_frame.py), [`scripts/comfyui_client.py`](scripts/comfyui_client.py), and [`workflows/episode_video_loop.py`](workflows/episode_video_loop.py) (`pipeline()` chaining Blender depth/clay pass → local ComfyUI Wan 2.1 VACE → `last_frame.png` → Clip Critic).
   - Local RTX 5070 ComfyUI setup documented in [`PIPELINE_README.md`](PIPELINE_README.md).
3. **Phase 3 — Autonomous Studio Factory** (hooks implemented; headless SDK runner optional)
   - Added [`.agents/hooks.json`](.agents/hooks.json) guardrails (`PreToolUse` publish gate + `PostToolUse` auto-lint; `Stop` batch check ships disabled by default with `continuationActive` guard) backed by `scripts/hooks/`.
   - Optional next step: add a headless `google-antigravity` SDK runner with `BudgetConfig` ceilings and wire `scripts/analyze_retention.py` outputs back into `analytics/learnings.md`.

---

## Related Studio Files
- [README.md](README.md) — Studio overview, quick-start commands, and shared skills table
- [AGENTS.md](AGENTS.md) — Root 9:16 safe-zone, quality-gate, and human-in-the-loop rules
- [docs/RESOURCES.md](docs/RESOURCES.md) — Reference Reel breakdown, open-source skill repos, and tool stacks
- [scripts/lint_short.py](scripts/lint_short.py) — Pre-production script & publish metadata linter
- [scripts/analyze_retention.py](scripts/analyze_retention.py) — Retention CSV drop-off analyzer
- [series/01-retro-32bit-action/scripts/ps1_crush.py](series/01-retro-32bit-action/scripts/ps1_crush.py) — PS1 nearest-neighbor & bitcrush FFmpeg post-pass
