#!/usr/bin/env python3
"""
Export camera-marked shots from a Blender .blend blockout into MP4 pre-vis clips
for Wan 2.1 VACE control_video conditioning.

Usage:
    python scripts/export_blender_previs.py <blend_file> <output_dir>
    python scripts/export_blender_previs.py path/to/blockout.blend out_dir --mode eevee --samples 8
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

DEFAULT_BLENDER_BIN = r"E:\SteamLibrary\steamapps\common\Blender\blender.exe"


def find_blender_bin(override: str | None = None) -> str | None:
    if override and Path(override).exists():
        return str(Path(override).resolve())
    found = shutil.which("blender")
    if found:
        return found
    if Path(DEFAULT_BLENDER_BIN).exists():
        return DEFAULT_BLENDER_BIN
    return None


def find_ffmpeg_bin() -> str | None:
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


def build_blender_helper_script(frames_root: Path, manifest_path: Path, mode: str, samples: int) -> str:
    return f'''
import json, re
from pathlib import Path
import bpy

frames_root = Path({repr(str(frames_root))})
manifest_path = Path({repr(str(manifest_path))})
mode = {repr(mode)}
samples = {int(samples)}

scene = bpy.context.scene
scene.render.image_settings.file_format = 'PNG'
scene.render.image_settings.color_mode = 'RGB'
if hasattr(scene, "eevee") and hasattr(scene.eevee, "taa_render_samples"):
    scene.eevee.taa_render_samples = samples

# Collect camera-bound markers sorted by frame
cam_markers = sorted(
    [m for m in scene.timeline_markers if m.camera is not None],
    key=lambda m: m.frame,
)
if not cam_markers:
    raise RuntimeError("No camera-bound timeline markers found in .blend file.")

shots = []
for idx, m in enumerate(cam_markers):
    f_start = int(m.frame)
    f_end = int(cam_markers[idx + 1].frame) - 1 if idx + 1 < len(cam_markers) else int(scene.frame_end)
    match = re.match(r"^(s\\d+)", m.name, re.IGNORECASE)
    shot_id = match.group(1).lower() if match else f"s{{idx + 1:02d}}"
    shots.append({{"shot_id": shot_id, "marker": m.name, "camera": m.camera.name, "start": f_start, "end": f_end}})

used_mode = mode
if mode == "depth":
    bpy.context.view_layer.use_pass_mist = True
    if scene.world:
        scene.world.mist_settings.use_mist = True
        scene.world.mist_settings.falloff = 'LINEAR'
    wired = False
    # Blender 5.x compositor API: scene.compositing_node_group
    if hasattr(scene, "compositing_node_group"):
        try:
            tree = bpy.data.node_groups.new("PrevisDepthComp", "CompositorNodeTree")
            scene.compositing_node_group = tree
            nodes = tree.nodes
            links = tree.links
            rl = nodes.new("CompositorNodeRLayers")
            inv = nodes.new("CompositorNodeInvert")
            # Ensure Mist pass output exists; near=white, far=black (depth control convention)
            mist_out = rl.outputs.get("Mist")
            if mist_out is not None:
                links.new(mist_out, inv.inputs["Color"])
                comp_out = nodes.new("NodeGroupOutput")
                tree.interface.new_socket(name="Image", in_out='OUTPUT', socket_type='NodeSocketColor')
                links.new(inv.outputs["Color"], comp_out.inputs["Image"])
                wired = True
                print("DEPTH_WIRED: blender5_compositing_node_group")
        except Exception as ex:
            print("DEPTH_WARN_B5:", ex)
            scene.compositing_node_group = None
    # Legacy Blender 4.x fallback
    if not wired and hasattr(scene, "use_nodes") and hasattr(scene, "node_tree"):
        try:
            scene.use_nodes = True
            tree = scene.node_tree
            if tree is not None:
                tree.nodes.clear()
                rl = tree.nodes.new("CompositorNodeRLayers")
                inv = tree.nodes.new("CompositorNodeInvert")
                comp = tree.nodes.new("CompositorNodeComposite")
                mist_out = rl.outputs.get("Mist")
                if mist_out is not None:
                    tree.links.new(mist_out, inv.inputs["Color"])
                    tree.links.new(inv.outputs["Color"], comp.inputs["Image"])
                    wired = True
                    print("DEPTH_WIRED: legacy_node_tree")
        except Exception as ex:
            print("DEPTH_WARN_LEGACY:", ex)
    if not wired:
        print("DEPTH_FALLBACK: using clean EEVEE shaded pre-vis pass")
        used_mode = "eevee"

results = []
for sh in shots:
    shot_dir = frames_root / sh["shot_id"]
    shot_dir.mkdir(parents=True, exist_ok=True)
    scene.camera = bpy.data.objects[sh["camera"]]
    scene.frame_start = sh["start"]
    scene.frame_end = sh["end"]
    scene.render.filepath = str(shot_dir / "frame_")
    bpy.ops.render.render(animation=True)
    sh["frames_dir"] = str(shot_dir)
    sh["mode"] = used_mode
    sh["fps"] = int(scene.render.fps)
    results.append(sh)
    print(f"RENDERED {{sh['shot_id']}} ({{sh['start']}}-{{sh['end']}}, mode={{used_mode}})")

manifest_path.write_text(json.dumps(results, indent=2), encoding="utf-8")
'''


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Export Blender camera shots as MP4 pre-vis clips.")
    parser.add_argument("blend_file", type=Path, help="Path to .blend file.")
    parser.add_argument("output_dir", type=Path, help="Directory to write s01_previs.mp4..sNN_previs.mp4.")
    parser.add_argument("--mode", choices=("depth", "eevee"), default="depth", help="Pass type (default: depth).")
    parser.add_argument("--blender-bin", default=None, help="Path to blender executable.")
    parser.add_argument("--samples", type=int, default=8, help="EEVEE samples per frame (default: 8).")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    blend_path = args.blend_file.resolve()
    output_dir = args.output_dir.resolve()
    if not blend_path.exists():
        print(f"ERROR: .blend file not found: {blend_path}", file=sys.stderr)
        return 1

    blender_bin = find_blender_bin(args.blender_bin)
    if not blender_bin:
        print("ERROR: Blender executable not found.", file=sys.stderr)
        return 1

    ffmpeg_bin = find_ffmpeg_bin()
    if not ffmpeg_bin:
        print("ERROR: FFmpeg executable not found.", file=sys.stderr)
        return 1

    output_dir.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="sf_previs_") as tmp:
        tmp_path = Path(tmp)
        frames_root = tmp_path / "frames"
        frames_root.mkdir(parents=True, exist_ok=True)
        manifest_path = tmp_path / "manifest.json"
        helper_py = tmp_path / "render_previs.py"
        helper_py.write_text(
            build_blender_helper_script(frames_root, manifest_path, args.mode, args.samples),
            encoding="utf-8",
        )

        proc = subprocess.run(
            [blender_bin, "-b", str(blend_path), "--python", str(helper_py)],
            capture_output=True,
            text=True,
            check=False,
        )
        if proc.returncode != 0 or not manifest_path.exists():
            print(f"ERROR: Blender export failed (exit {proc.returncode}).", file=sys.stderr)
            print(proc.stdout[-2000:], file=sys.stderr)
            print(proc.stderr[-2000:], file=sys.stderr)
            return 1

        # Surface mode notes for transparency
        for ln in proc.stdout.splitlines():
            if ln.startswith(("DEPTH_", "RENDERED ")):
                print(ln)

        shots = json.loads(manifest_path.read_text(encoding="utf-8"))
        exported = []
        for sh in shots:
            shot_id = sh["shot_id"]
            frames_dir = Path(sh["frames_dir"])
            start_num = int(sh["start"])
            fps = int(sh["fps"])
            out_mp4 = output_dir / f"{shot_id}_previs.mp4"
            cmd = [
                ffmpeg_bin,
                "-hide_banner",
                "-loglevel",
                "error",
                "-framerate",
                str(fps),
                "-start_number",
                str(start_num),
                "-i",
                str(frames_dir / "frame_%04d.png"),
                "-c:v",
                "libx264",
                "-pix_fmt",
                "yuv420p",
                "-crf",
                "18",
                "-y",
                str(out_mp4),
            ]
            enc = subprocess.run(cmd, capture_output=True, text=True, check=False)
            if enc.returncode != 0 or not out_mp4.exists() or out_mp4.stat().st_size == 0:
                print(f"ERROR: FFmpeg encode failed for {shot_id}: {enc.stderr}", file=sys.stderr)
                return 1
            exported.append({"shot_id": shot_id, "path": str(out_mp4), "bytes": out_mp4.stat().st_size, "mode": sh["mode"]})

        print(json.dumps({"status": "ok", "exported": exported}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
