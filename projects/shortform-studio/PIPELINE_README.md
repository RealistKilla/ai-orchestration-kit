# Video & Audio Pipeline Guide (`shortform-studio`)

Primary cloud backend: **Gemini Omni 1.2 Flash (`gemini-omni-1.2-flash`) + Gemini 3.8 Flash TTS (`gemini-3.8-flash-tts`)** via the official `gemini-api` CLI (`v0.8.0`).
Local fallback & 3D pre-vis backend: **Blender 5.3.1 → `ahujasid/blender-mcp` → ComfyUI (Wan 2.1 VACE GGUF) → FFmpeg**.

---

## 0. Cloud Video & Audio Pipeline (Default — Gemini Omni + Gemini TTS)

### Installed CLI & Wrapper Scripts

| Component | Path / Command | Purpose |
|---|---|---|
| **Gemini API CLI** | `%USERPROFILE%\AppData\Local\Programs\gemini-api\gemini-api.exe` (`v0.8.0`) | Official stateless CLI for `gemini-omni-1.2-flash`, `gemini-3.8-flash-tts`, and the Voices API. |
| **Omni Video Client** | [`scripts/gemini_omni_client.py`](scripts/gemini_omni_client.py) | Wraps `gemini-api video` with natural-language image binding (up to 6 images), `--duration` merging via `--body`, cost estimation, and stateful `--mode edit`/`extend`. |
| **Gemini TTS Client** | [`scripts/gemini_tts_client.py`](scripts/gemini_tts_client.py) | Wraps `gemini-api tts` & `voices` for locked recurring character voices and `audio-voice.md` episode batch rendering. |
| **Final Episode Assembler** | [`scripts/assemble_episode.py`](scripts/assemble_episode.py) | Normalizes & stitches approved clips into `1080×1920 @ 30fps` H.264 + AAC `48kHz` stereo MP4 (`native`, `tts`, or `hybrid` audio modes). |
| **Video Chaining Workflow** | [`workflows/episode_video_loop.py`](workflows/episode_video_loop.py) | Defaults to `backend="gemini-omni"` (keeps `backend="comfyui"` as local fallback) with persistent VLM Clip Critic, stateful edit retries, and `max_spend_usd` guardrails. |

### One-Time API Key Setup (Never Commit or Paste in Chat!)

Store your AI Studio API key in **Windows Credential Manager**:
```powershell
gemini-api configure
```
*(Or set the user env var `GEMINI_API_KEY` — note that `gemini-api` ignores `GOOGLE_API_KEY`.)*

Verify CLI & auth status:
```powershell
python scripts/gemini_omni_client.py health
```

### Billing Tiers & Quick Testing

- **Test `gemini-3.8-flash-tts` right away (Free Tier):** `gemini-3.8-flash-tts` is free on the Gemini API Free Tier (~$0.00225 per 10s on Paid Tier).
- **Unlock `gemini-omni-1.2-flash` (Paid Tier / GCP Credits):** Omni requires the Paid Tier. If your AI Studio billing account has linked GCP credits (e.g., from Google AI Pro/Ultra), make the minimum prepaid deposit (usually **$5**) at `https://aistudio.google.com/billing` — your eligible GCP credits apply **first** before touching the prepaid deposit.
- **Estimated single-pass cost per 21s episode on Omni 1.2 Flash:** `360p` **~$0.48** · `720p` **~$1.47** · `1080p` **~$2.18** · `4k` **~$4.39**.

### Common Cloud Pipeline Commands

```powershell
# 1. Offline dry-run of a single Omni clip (zero spend, zero network)
python scripts/gemini_omni_client.py generate `
  --prompt "Cartoon golf cart drifting into EV stall" `
  --start-frame series/02-gta-satire-cartoon/episodes/ep001-charger-standoff/assets/keyframes/s01_v1.jpg `
  --ref-image series/02-gta-satire-cartoon/assets/characters/01-captain-redline.jpg `
  --aspect-ratio 9:16 --resolution 360p --duration 3 `
  --output series/02-gta-satire-cartoon/episodes/ep001-charger-standoff/assets/clips/s01_test.mp4 `
  --dry-run

# 2. Render locked cast voices from audio-voice.md (Gemini 3.8 Flash TTS)
python scripts/gemini_tts_client.py render-episode `
  series/02-gta-satire-cartoon/episodes/ep001-charger-standoff --dry-run

# 3. Assemble approved clips into final 1080x1920 @ 30fps MP4
python scripts/assemble_episode.py `
  series/02-gta-satire-cartoon/episodes/ep001-charger-standoff --audio-mode native --dry-run
```

Invoke [`workflows/episode_video_loop.py`](workflows/episode_video_loop.py) via Antigravity `run_workflow`:
- Dry run: `Args={"episode_dir": "series/02-gta-satire-cartoon/episodes/ep001-charger-standoff", "backend": "gemini-omni", "resolution": "720p", "dry_run": true}`
- Cheap motion draft (`360p`): `Args={"episode_dir": "...", "backend": "gemini-omni", "resolution": "360p"}`
- Final render (`720p` or `1080p`): `Args={"episode_dir": "...", "backend": "gemini-omni", "resolution": "720p", "max_spend_usd": 5.0}`
- Local ComfyUI fallback: `Args={"episode_dir": "...", "backend": "comfyui", "model_tier": "14b"}`

---

## Local 3D Pre-Vis → AI Video Pipeline Reference (RTX 5070 12GB Fallback)

Complete reference for the local **Blender 5.3.1 → `ahujasid/blender-mcp` → ComfyUI (Wan 2.1 VACE GGUF) → FFmpeg** pipeline integrated with `shortform-studio`'s Antigravity orchestration workflows and guardrails.

---

## 1. Installed Paths & Versions

| Component | Path / Location | Details |
|---|---|---|
| **GPU** | `NVIDIA GeForce RTX 5070` | 12,227 MiB VRAM, Blackwell `sm_120`, driver `616.64` |
| **Blender** | `E:\SteamLibrary\steamapps\common\Blender\blender.exe` | Blender `5.3.1` |
| **Blender MCP Server** | `tools\blender-mcp\venv\Scripts\mcp-for-blender.exe` | `ahujasid/blender-mcp` (`mcp-for-blender` v2.6.7, Python 3.12 venv; gitignored) |
| **Blender Add-on** | `tools\blender-mcp\addon.py` → `%APPDATA%\Blender Foundation\Blender\5.3\scripts\addons\addon.py` | Installed & enabled (`addon`). Previous official Blender Lab `mcp` extension was cleanly removed to avoid port `9876` conflicts. |
| **Antigravity MCP Config** | `%USERPROFILE%\.gemini\config\mcp_config.json` | `"blender"` entry points to `mcp-for-blender.exe` (`BLENDER_HOST=localhost`, `BLENDER_PORT=9876`). All 9 other MCP servers preserved. |
| **ComfyUI** | `ComfyUI\` | `Comfy-Org/ComfyUI` (gitignored) |
| **ComfyUI Venv** | `ComfyUI\venv\` | Python 3.12 + `torch 2.14.1+cu130` (`cuda: True`, `cap: (12, 0)` — upgraded for native Blackwell speed) |
| **ComfyUI Custom Nodes** | `ComfyUI\custom_nodes\` | `ComfyUI-Manager`, `ComfyUI-GGUF` (`gguf 0.19.0`), `ComfyUI-VideoHelperSuite` (`opencv-python`, `imageio-ffmpeg`) |
| **FFmpeg** | `%LOCALAPPDATA%\Microsoft\WinGet\Packages\Gyan.FFmpeg*\...\bin\ffmpeg.exe` | FFmpeg `9.1` full build via `winget install Gyan.FFmpeg` |
| **One-Click Launchers** | [`start_comfyui.bat`](start_comfyui.bat) · [`start_chatterbox.bat`](start_chatterbox.bat) | ComfyUI (`http://127.0.0.1:8188`, smart VRAM) and Resemble AI Chatterbox Gradio UI |
| **Chatterbox TTS** | `tools\chatterbox\venv\Scripts\python.exe` | `resemble-ai/chatterbox` (Python 3.12 + PyTorch CUDA 12.8 Blackwell; CLI wrapper: [`scripts/tts_chatterbox.py`](scripts/tts_chatterbox.py)) |
| **VoiceStudio** | `%USERPROFILE%\AppData\Local\Programs\VoiceStudio\VoiceStudio.exe` | `debpalash/VoiceStudio` `v0.6.1` (local voice cloning, design, dubbing, transcription & Model Manager) |

### Wan 2.1 VACE Models (`ComfyUI\models\`)

| Role | File Path | Source Repo | Approx Size |
|---|---|---|---|
| **Fast Pre-Vis Diffusion (GGUF)** | `ComfyUI\models\unet\Wan2.1-VACE-1.3B-Q8_0.gguf` | `samuelchristlie/Wan2.1-VACE-1.3B-GGUF` | ~2.16 GiB *(Note: drops `vace_blocks.*` in ComfyUI `0.49.0` — use `14b` below or official `wan2.1_vace_1.3B_fp16.safetensors` for VACE lock!)* |
| **High-Quality Diffusion (GGUF)** | `ComfyUI\models\unet\Wan2.1_14B_VACE-Q4_K_M.gguf` | `QuantStack/Wan2.1_14B_VACE-GGUF` | ~10.84 GiB |
| **Text Encoder (FP8)** | `ComfyUI\models\text_encoders\umt5_xxl_fp8_e4m3fn_scaled.safetensors` | `Comfy-Org/Wan_2.1_ComfyUI_repackaged` | ~6.27 GiB |
| **VAE** | `ComfyUI\models\vae\wan_2.1_vae.safetensors` | `Comfy-Org/Wan_2.1_ComfyUI_repackaged` | ~0.24 GiB |

---

## 2. How to Start Each Component

### A. Start Blender + `MCP for Blender` Listener
1. Open Blender `5.3.1`.
2. Verify `MCP for Blender` is checked under **Edit → Preferences → Add-ons** (already enabled automatically via headless setup).
3. In the 3D Viewport, press **`N`** to open the right sidebar and click the **`BlenderMCP`** / **`MCP for Blender`** tab.
4. Click **Connect to Claude** (listens on `localhost:9876`).
5. Reload MCP servers in Antigravity (**Additional Options `...` → MCP Servers**, or restart Antigravity) to expose the 13 `ahujasid/blender-mcp` tools (`execute_blender_code`, `get_scene_info`, `look`, `search_assets`, `import_asset`, etc.).

> **Security note:** `execute_blender_code` runs Python directly inside your open Blender session without sandboxing. Always work on copies of important `.blend` files.

### B. Start ComfyUI (RTX 5070 12GB)
Double-click [`start_comfyui.bat`](start_comfyui.bat) (or run from PowerShell):
```powershell
.\start_comfyui.bat
```
Open **http://127.0.0.1:8188** in your browser.
- Default mode: **smart dynamic VRAM management** (ComfyUI default — `--normalvram` was removed in latest ComfyUI).
- Tight 14B runs: pass `--lowvram` explicitly:
  ```powershell
  .\start_comfyui.bat --lowvram
  ```

Verify health & detected models from any shell:
```powershell
python scripts/comfyui_client.py health
python scripts/comfyui_client.py list-models
```

---

## 3. Running the Orchestrated Pipeline

### Step 1 — Scaffold & Lint an Episode
```powershell
python scripts/new_episode.py 01-retro-32bit-action foundry-breach
python scripts/lint_short.py series/01-retro-32bit-action/episodes/ep001-foundry-breach
```
Fill in each shot's `characters` and `keyframe_prompt` (plus optional `motion_prompt` and `control_video_path` pointing to a Blender depth/clay MP4 pass) in `episode_state.json`.

### Step 2 — Keyframe Consistency Loop (Phase 1)
Run [`workflows/episode_keyframe_loop.py`](workflows/episode_keyframe_loop.py) via Antigravity `run_workflow`:
- Dry run: `Args={"episode_dir": "series/01-retro-32bit-action/episodes/ep001-foundry-breach", "dry_run": true}`
- Full loop (batches of 2): `Args={"episode_dir": "series/01-retro-32bit-action/episodes/ep001-foundry-breach"}`

### Step 3 — Local Wan 2.1 VACE Sequential Video Chaining Loop (Phase 2)
Make sure `start_comfyui.bat` is running, then invoke [`workflows/episode_video_loop.py`](workflows/episode_video_loop.py) via `run_workflow`:
- Dry run: `Args={"episode_dir": "series/01-retro-32bit-action/episodes/ep001-foundry-breach", "model_tier": "1.3b", "dry_run": true}`
- Fast iteration (1.3B Q8_0): `Args={"episode_dir": "series/01-retro-32bit-action/episodes/ep001-foundry-breach", "model_tier": "1.3b"}`
- Final render (14B Q4_K_M): `Args={"episode_dir": "series/01-retro-32bit-action/episodes/ep001-foundry-breach", "model_tier": "14b"}`

The video loop chains shots **sequentially** (`pipeline()`):
1. Anchors every clip to both its **master character still** (`character_anchors`) and the **previous approved shot's extracted `last_frame.png`**.
2. Submits the render via [`scripts/comfyui_client.py`](scripts/comfyui_client.py).
3. Pulls `last_frame.png` via [`scripts/extract_last_frame.py`](scripts/extract_last_frame.py).
4. Grades temporal/identity continuity with a persistent VLM Clip Critic.
5. For `01-retro-32bit-action`, applies [`series/01-retro-32bit-action/scripts/ps1_crush.py`](series/01-retro-32bit-action/scripts/ps1_crush.py) to approved clips.

### Direct Helper Commands
```powershell
# Extract last frame of any MP4
python scripts/extract_last_frame.py input.mp4 output_last.png

# Direct Wan 2.1 VACE render from a Blender depth/clay MP4 pass
python scripts/comfyui_client.py render-vace `
  --model-tier 1.3b `
  --prompt "1997 PS1 low-poly corridor shooter..." `
  --ref-image series/01-retro-32bit-action/assets/characters/01-unit07-hellbreacher.jpg `
  --control-video assets/previs/s01_depth.mp4 `
  --width 480 --height 832 --length 49 --output assets/clips/s01_raw.mp4
```

---

## 4. Antigravity Lifecycle Guardrails (`.agents/hooks.json`)

| Hook | Event | Status | Purpose |
|---|---|---|---|
| `shortform-publish-gate` | `PreToolUse` (`run_command`) | **Enabled** | Forces human confirmation (`force_ask`) before YouTube/Instagram upload, publish, or auto-comment commands. |
| `shortform-auto-lint` | `PostToolUse` (`write_file\|edit_file`) | **Enabled** | Auto-runs `scripts/lint_short.py` when saving `script.md`, `publish.md`, or `episode_state.json` inside a real episode folder. |
| `shortform-batch-stop-check` | `Stop` | Disabled by default | Blocks stopping mid-batch if `episode_state.json` is in `keyframes`/`video` with pending prompted shots; guarded by `continuationActive`. |

All hook scripts live in `scripts/hooks/` and are invoked relative to `.agents/` (`python ../scripts/hooks/...`).

---

## 5. RTX 5070 (12GB VRAM) Tuning Tips

- **Resolution:** Generate pre-vis at **`480×832`** (9:16 vertical, divisible by 16) with **`length = 49`** (`4n+1` frames, ~3s @ 16fps) before upscaling or running `ps1_crush.py`.
- **Iteration vs Final:** Use **`1.3b`** (`Wan2.1-VACE-1.3B-Q8_0.gguf`) for fast motion/framing checks, then switch to **`14b`** (`Wan2.1_14B_VACE-Q4_K_M.gguf`) once Blender blocking and prompts are locked.
- **If VRAM gets tight on `14b`:** Launch `.\start_comfyui.bat --lowvram` so the `umt5_xxl_fp8` encoder offloads cleanly to system RAM during sampling.
- **Git safety:** `ComfyUI/` and `tools/` are listed in `.gitignore` so models, venvs, and cloned tool repos stay out of Git history.

---

## 6. Local Voice & Audio Stack (Chatterbox + VoiceStudio)

- **Chatterbox CLI ([`scripts/tts_chatterbox.py`](scripts/tts_chatterbox.py)):**
  ```powershell
  python scripts/tts_chatterbox.py `
    --text "TARIFF THIS CHARGER!" `
    --exaggeration 0.85 --cfg-weight 0.40 `
    --output series/02-gta-satire-cartoon/episodes/ep001-charger-standoff/assets/audio/s01_redline.wav
  ```
  Pass `--ref-audio <sample.wav>` to lock each character's voice identity across episodes.
- **Chatterbox Gradio UI:** Double-click [`start_chatterbox.bat`](start_chatterbox.bat) to audition exaggeration/pacing interactively.
- **VoiceStudio Desktop App (`v0.6.1`):** Launch `%USERPROFILE%\AppData\Local\Programs\VoiceStudio\VoiceStudio.exe` (or `VoiceStudio` from the Start Menu) for voice cloning, voice design, dubbing, transcription, and managing additional local TTS/ASR engines.
  - **RTX 5070 (12GB VRAM) tip:** If an engine triggers a `torch.compile` / Triton OOM on first synthesis, open **VoiceStudio → Settings → Performance** and enable **Disable torch.compile** (or set `$env:TORCH_COMPILE_DISABLE = "1"`).
- **Series 1 PS1 Audio Crunch:** Pass exported `.wav`/`.mp4` lines through [`series/01-retro-32bit-action/scripts/ps1_crush.py`](series/01-retro-32bit-action/scripts/ps1_crush.py) to downsample/bitcrush to retro console spec.
