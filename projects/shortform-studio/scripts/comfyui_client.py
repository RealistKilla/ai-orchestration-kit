#!/usr/bin/env python3
"""
Stdlib-only local ComfyUI HTTP API client for Wan 2.1 VACE video generation.

Supports health checks, model discovery, and submitting Wan 2.1 VACE GGUF
workflows (with optional start frame, reference image, and control video pass)
using zero third-party dependencies.

Usage:
    python scripts/comfyui_client.py health
    python scripts/comfyui_client.py list-models
    python scripts/comfyui_client.py render-vace --prompt "..." --output out.mp4 --model-tier 1.3b
"""

from __future__ import annotations

import argparse
import json
import mimetypes
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid
from pathlib import Path
from typing import Any

DEFAULT_COMFYUI_URL = "http://127.0.0.1:8188"
MODEL_TIER_MAP = {
    "1.3b": "Wan2.1-VACE-1.3B-Q8_0.gguf",
    "14b": "Wan2.1_14B_VACE-Q4_K_M.gguf",
}
DEFAULT_TEXT_ENCODER = "umt5_xxl_fp8_e4m3fn_scaled.safetensors"
DEFAULT_VAE = "wan_2.1_vae.safetensors"


def _http_json(url: str, data: dict[str, Any] | None = None, timeout: int = 30) -> Any:
    headers = {}
    body = None
    if data is not None:
        body = json.dumps(data).encode("utf-8")
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=body, headers=headers)
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def _upload_file(base_url: str, file_path: Path, subfolder: str = "shortform") -> str:
    boundary = uuid.uuid4().hex
    mime = mimetypes.guess_type(str(file_path))[0] or "application/octet-stream"
    file_bytes = file_path.read_bytes()

    parts: list[bytes] = []
    for name, value in (("overwrite", "true"), ("subfolder", subfolder), ("type", "input")):
        parts.append(
            f"--{boundary}\r\n"
            f'Content-Disposition: form-data; name="{name}"\r\n\r\n'
            f"{value}\r\n".encode("utf-8")
        )
    parts.append(
        f"--{boundary}\r\n"
        f'Content-Disposition: form-data; name="image"; filename="{file_path.name}"\r\n'
        f"Content-Type: {mime}\r\n\r\n".encode("utf-8")
        + file_bytes
        + f"\r\n--{boundary}--\r\n".encode("utf-8")
    )
    payload = b"".join(parts)
    req = urllib.request.Request(
        f"{base_url.rstrip('/')}/upload/image",
        data=payload,
        headers={"Content-Type": f"multipart/form-data; boundary={boundary}"},
    )
    with urllib.request.urlopen(req, timeout=120) as resp:
        result = json.loads(resp.read().decode("utf-8"))
    sub = result.get("subfolder", "")
    name = result.get("name", file_path.name)
    return f"{sub}/{name}" if sub else name


def _extract_combo_options(object_info: dict[str, Any], node_name: str, field_name: str) -> list[str]:
    node = object_info.get(node_name)
    if not isinstance(node, dict):
        return []
    req = node.get("input", {}).get("required", {})
    spec = req.get(field_name)
    if isinstance(spec, list) and spec:
        if isinstance(spec[0], list):
            return [str(x) for x in spec[0]]
    return []


def cmd_health(base_url: str) -> int:
    try:
        stats = _http_json(f"{base_url.rstrip('/')}/system_stats", timeout=10)
    except (urllib.error.URLError, TimeoutError, OSError) as ex:
        print(f"ERROR: ComfyUI unreachable at {base_url}: {ex}", file=sys.stderr)
        return 1
    devices = stats.get("devices", [])
    sys_info = stats.get("system", {})
    print(json.dumps({
        "status": "ok",
        "url": base_url,
        "comfyui_version": sys_info.get("comfyui_version"),
        "pytorch_version": sys_info.get("pytorch_version"),
        "devices": [
            {
                "name": d.get("name"),
                "type": d.get("type"),
                "vram_total_mb": round((d.get("vram_total") or 0) / (1024 * 1024)),
                "vram_free_mb": round((d.get("vram_free") or 0) / (1024 * 1024)),
            }
            for d in devices
        ],
    }, indent=2))
    return 0


def cmd_list_models(base_url: str) -> int:
    result: dict[str, list[str]] = {}
    queries = (
        ("UnetLoaderGGUF", "unet_name"),
        ("CLIPLoader", "clip_name"),
        ("VAELoader", "vae_name"),
    )
    for node_name, field_name in queries:
        try:
            info = _http_json(f"{base_url.rstrip('/')}/object_info/{node_name}", timeout=15)
            result[f"{node_name}.{field_name}"] = _extract_combo_options(info, node_name, field_name)
        except (urllib.error.URLError, TimeoutError, OSError) as ex:
            print(f"ERROR: Failed querying {node_name} at {base_url}: {ex}", file=sys.stderr)
            return 1
    print(json.dumps(result, indent=2))
    return 0


def build_vace_workflow(
    *,
    unet_name: str,
    clip_name: str,
    vae_name: str,
    prompt: str,
    negative_prompt: str,
    width: int,
    height: int,
    length: int,
    steps: int,
    cfg: float,
    seed: int,
    fps: int,
    ref_image_name: str | None = None,
    control_video_path: str | None = None,
    start_frame_name: str | None = None,
    strength: float = 1.0,
) -> dict[str, Any]:
    workflow: dict[str, Any] = {
        "1": {
            "class_type": "UnetLoaderGGUF",
            "inputs": {"unet_name": unet_name},
        },
        "2": {
            "class_type": "CLIPLoader",
            "inputs": {
                "clip_name": clip_name,
                "type": "wan",
                "device": "default",
            },
        },
        "3": {
            "class_type": "VAELoader",
            "inputs": {"vae_name": vae_name},
        },
        "4": {
            "class_type": "CLIPTextEncode",
            "inputs": {"text": prompt, "clip": ["2", 0]},
        },
        "5": {
            "class_type": "CLIPTextEncode",
            "inputs": {"text": negative_prompt, "clip": ["2", 0]},
        },
    }

    vace_inputs: dict[str, Any] = {
        "positive": ["4", 0],
        "negative": ["5", 0],
        "vae": ["3", 0],
        "width": width,
        "height": height,
        "length": length,
        "batch_size": 1,
        "strength": strength,
    }

    if ref_image_name:
        workflow["10"] = {
            "class_type": "LoadImage",
            "inputs": {"image": ref_image_name},
        }
        vace_inputs["reference_image"] = ["10", 0]

    if control_video_path:
        workflow["11"] = {
            "class_type": "VHS_LoadVideoPath",
            "inputs": {
                "video": control_video_path,
                "force_rate": fps,
                "custom_width": width,
                "custom_height": height,
                "frame_load_cap": length,
                "skip_first_frames": 0,
                "select_every_nth": 1,
            },
        }
        vace_inputs["control_video"] = ["11", 0]
    elif start_frame_name:
        # True Frame-0 Locked I2V (Wan 2.1 temporal stride = 4):
        # A 1-frame SolidMask(0.0) gets dropped by F.interpolate(..., mode='nearest-exact')
        # inside WanVaceToVideo because 49 -> 13 bins sample index 1 instead of 0.
        # Locking 4 frames ensures latent frame 0 stays 100% inactive (pixel-exact to keyframe)
        # while frames 4..length-1 auto-pad with gray (0.5) and mask=1.0 (generated motion).
        workflow["11"] = {
            "class_type": "LoadImage",
            "inputs": {"image": start_frame_name},
        }
        workflow["15"] = {
            "class_type": "RepeatImageBatch",
            "inputs": {"image": ["11", 0], "amount": 4},
        }
        workflow["14"] = {
            "class_type": "SolidMask",
            "inputs": {
                "value": 0.0,
                "width": width,
                "height": height,
            },
        }
        workflow["16"] = {
            "class_type": "MaskToImage",
            "inputs": {"mask": ["14", 0]},
        }
        workflow["17"] = {
            "class_type": "RepeatImageBatch",
            "inputs": {"image": ["16", 0], "amount": 4},
        }
        workflow["18"] = {
            "class_type": "ImageToMask",
            "inputs": {"image": ["17", 0], "channel": "red"},
        }
        vace_inputs["control_video"] = ["15", 0]
        vace_inputs["control_masks"] = ["18", 0]
        if ref_image_name == start_frame_name and "10" in workflow:
            vace_inputs["reference_image"] = ["11", 0]
            del workflow["10"]

    workflow["6"] = {
        "class_type": "WanVaceToVideo",
        "inputs": vace_inputs,
    }
    workflow["12"] = {
        "class_type": "ModelSamplingSD3",
        "inputs": {
            "model": ["1", 0],
            "shift": 8.0,
        },
    }
    workflow["7"] = {
        "class_type": "KSampler",
        "inputs": {
            "model": ["12", 0],
            "seed": seed,
            "steps": steps,
            "cfg": cfg,
            "sampler_name": "uni_pc",
            "scheduler": "simple",
            "positive": ["6", 0],
            "negative": ["6", 1],
            "latent_image": ["6", 2],
            "denoise": 1.0,
        },
    }
    workflow["13"] = {
        "class_type": "TrimVideoLatent",
        "inputs": {
            "samples": ["7", 0],
            "trim_amount": ["6", 3],
        },
    }
    workflow["8"] = {
        "class_type": "VAEDecode",
        "inputs": {"samples": ["13", 0], "vae": ["3", 0]},
    }
    workflow["9"] = {
        "class_type": "VHS_VideoCombine",
        "inputs": {
            "images": ["8", 0],
            "frame_rate": fps,
            "loop_count": 0,
            "filename_prefix": "shortform_vace",
            "format": "video/h264-mp4",
            "pingpong": False,
            "save_output": True,
        },
    }
    return workflow


def _poll_history(base_url: str, prompt_id: str, timeout: int) -> dict[str, Any]:
    deadline = time.time() + timeout
    url = f"{base_url.rstrip('/')}/history/{prompt_id}"
    while time.time() < deadline:
        data = _http_json(url, timeout=15)
        if prompt_id in data:
            entry = data[prompt_id]
            status = entry.get("status", {})
            if status.get("status_str") == "error":
                raise RuntimeError(f"ComfyUI execution error: {json.dumps(status)}")
            if entry.get("outputs"):
                return entry
        time.sleep(2.5)
    raise TimeoutError(f"Timed out waiting for ComfyUI prompt_id={prompt_id} after {timeout}s")


def _download_output_video(base_url: str, history_entry: dict[str, Any], output_path: Path) -> Path:
    outputs = history_entry.get("outputs", {})
    video_info: dict[str, Any] | None = None
    for node_out in outputs.values():
        if not isinstance(node_out, dict):
            continue
        for key in ("gifs", "videos", "images"):
            items = node_out.get(key)
            if isinstance(items, list) and items:
                for item in items:
                    if isinstance(item, dict) and str(item.get("filename", "")).lower().endswith(
                        (".mp4", ".webm", ".mov", ".mkv")
                    ):
                        video_info = item
                        break
                if video_info:
                    break
        if video_info:
            break

    if not video_info:
        raise RuntimeError(f"No video artifact found in ComfyUI outputs: {json.dumps(outputs)}")

    query = urllib.parse.urlencode({
        "filename": video_info["filename"],
        "subfolder": video_info.get("subfolder", ""),
        "type": video_info.get("type", "output"),
    })
    dl_url = f"{base_url.rstrip('/')}/view?{query}"
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with urllib.request.urlopen(dl_url, timeout=120) as resp:
        output_path.write_bytes(resp.read())
    return output_path


def cmd_render_vace(args: argparse.Namespace) -> int:
    base_url = args.url.rstrip("/")
    output_path = args.output.resolve()

    if args.workflow_json:
        workflow = json.loads(args.workflow_json.read_text(encoding="utf-8"))
    else:
        unet_name = args.unet or MODEL_TIER_MAP[args.model_tier]
        ref_name = None
        if args.ref_image:
            ref_name = _upload_file(base_url, args.ref_image.resolve())
        start_name = None
        if args.start_frame:
            start_name = _upload_file(base_url, args.start_frame.resolve())
        ctrl_path = str(args.control_video.resolve()) if args.control_video else None

        workflow = build_vace_workflow(
            unet_name=unet_name,
            clip_name=args.clip,
            vae_name=args.vae,
            prompt=args.prompt,
            negative_prompt=args.negative_prompt,
            width=args.width,
            height=args.height,
            length=args.length,
            steps=args.steps,
            cfg=args.cfg,
            seed=args.seed,
            fps=args.fps,
            ref_image_name=ref_name,
            control_video_path=ctrl_path,
            start_frame_name=start_name,
            strength=args.strength,
        )

    client_id = uuid.uuid4().hex
    try:
        resp = _http_json(
            f"{base_url}/prompt",
            data={"prompt": workflow, "client_id": client_id},
            timeout=60,
        )
    except urllib.error.HTTPError as ex:
        detail = ex.read().decode("utf-8", errors="replace")
        print(f"ERROR: ComfyUI rejected prompt ({ex.code}): {detail}", file=sys.stderr)
        return 1
    except (urllib.error.URLError, TimeoutError, OSError) as ex:
        print(f"ERROR: Could not submit prompt to ComfyUI at {base_url}: {ex}", file=sys.stderr)
        return 1

    prompt_id = resp.get("prompt_id")
    if not prompt_id:
        print(f"ERROR: ComfyUI returned no prompt_id: {json.dumps(resp)}", file=sys.stderr)
        return 1

    try:
        entry = _poll_history(base_url, str(prompt_id), args.timeout)
        saved = _download_output_video(base_url, entry, output_path)
    except Exception as ex:
        print(f"ERROR: Render failed for prompt_id={prompt_id}: {ex}", file=sys.stderr)
        return 1

    print(json.dumps({"status": "ok", "prompt_id": prompt_id, "output": str(saved)}))
    return 0


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Local ComfyUI Wan 2.1 VACE HTTP API client.")
    parser.add_argument("--url", default=DEFAULT_COMFYUI_URL, help=f"ComfyUI URL (default: {DEFAULT_COMFYUI_URL})")
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("health", help="Check ComfyUI /system_stats health and GPU info.")
    sub.add_parser("list-models", help="List detected Wan 2.1 GGUF/CLIP/VAE models.")

    rv = sub.add_parser("render-vace", help="Submit a Wan 2.1 VACE workflow and download the MP4.")
    rv.add_argument("--prompt", default="", help="Positive prompt.")
    rv.add_argument("--negative-prompt", default="", help="Negative prompt.")
    rv.add_argument("--output", type=Path, required=True, help="Output MP4 path.")
    rv.add_argument("--model-tier", choices=tuple(MODEL_TIER_MAP.keys()), default="1.3b")
    rv.add_argument("--unet", default=None, help="Explicit GGUF model filename override.")
    rv.add_argument("--clip", default=DEFAULT_TEXT_ENCODER, help="Text encoder filename.")
    rv.add_argument("--vae", default=DEFAULT_VAE, help="VAE filename.")
    rv.add_argument("--start-frame", type=Path, default=None, help="Optional start frame image.")
    rv.add_argument("--ref-image", type=Path, default=None, help="Optional master character reference image.")
    rv.add_argument("--control-video", type=Path, default=None, help="Optional Blender depth/clay MP4 pass.")
    rv.add_argument("--workflow-json", type=Path, default=None, help="Custom ComfyUI API workflow JSON override.")
    rv.add_argument("--width", type=int, default=480, help="Output width (9:16 pre-vis default: 480).")
    rv.add_argument("--height", type=int, default=832, help="Output height (9:16 pre-vis default: 832).")
    rv.add_argument("--length", type=int, default=49, help="Frame count (4n+1, e.g. 49 ~= 3s @ 16fps).")
    rv.add_argument("--steps", type=int, default=20, help="Sampling steps.")
    rv.add_argument("--cfg", type=float, default=6.0, help="CFG guidance scale.")
    rv.add_argument("--strength", type=float, default=1.0, help="Wan VACE control strength.")
    rv.add_argument("--seed", type=int, default=42, help="Random seed.")
    rv.add_argument("--fps", type=int, default=16, help="Output video FPS.")
    rv.add_argument("--timeout", type=int, default=900, help="Polling timeout in seconds.")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    if args.command == "health":
        return cmd_health(args.url)
    if args.command == "list-models":
        return cmd_list_models(args.url)
    if args.command == "render-vace":
        return cmd_render_vace(args)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
