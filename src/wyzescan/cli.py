"""Command-line interface (`wyzescan`) for the WyzeScan 3D scanner suite."""
from __future__ import annotations

import argparse
import asyncio
import json
from pathlib import Path
import subprocess

from wyzescan.camera import ThinginoCameraClient
from wyzescan.charuco import generate_charuco_platter_svg
from wyzescan.config import ScannerConfig
from wyzescan.focus_assist import format_focus_report, poll_focus_scores
from wyzescan.orchestrator import ScanOrchestrator
from wyzescan.provision import generate_thingino_sd_bundle
from wyzescan.reconstruct import build_colmap_cuda_commands, export_nerfstudio_transforms


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="wyzescan",
        description="WyzeScan 3D: 5x Wyze Cam v2 + Wyze Cam Pan Motorized Turntable 3D Scanner Suite",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_init = sub.add_parser("init-config", help="Write default scanner config YAML")
    p_init.add_argument("--out", type=Path, default=Path("config/scanner.yaml"))

    p_prov = sub.add_parser("provision-sd", help="Generate single-SD Thingino provisioning files")
    p_prov.add_argument("--out-dir", type=Path, default=Path("provision/sd_card"))
    p_prov.add_argument("--ssid", required=True, help="2.4GHz Wi-Fi SSID for cameras")
    p_prov.add_argument("--password", required=True, help="Wi-Fi password")
    p_prov.add_argument("--config", type=Path, default=None)

    p_char = sub.add_parser("generate-charuco", help="Generate 1:1 printable 160mm ChArUco platter SVG")
    p_char.add_argument("--out", type=Path, default=Path("calibration/charuco_platter_160mm.svg"))

    p_focus = sub.add_parser("focus-assist", help="Poll live M12 macro focus-peaking scores from all 5 cameras")
    p_focus.add_argument("--config", type=Path, default=None)

    p_scan = sub.add_parser("scan", help="Run a full 360-degree automated step-and-shoot scan")
    p_scan.add_argument("--scan-dir", type=Path, required=True, help="Output scan directory")
    p_scan.add_argument("--steps", type=int, default=30, help="Number of turntable steps around 360 deg")
    p_scan.add_argument("--config", type=Path, default=None)

    p_rec = sub.add_parser("reconstruct", help="Export Nerfstudio transforms.json and COLMAP CUDA script")
    p_rec.add_argument("--scan-dir", type=Path, required=True)
    p_rec.add_argument("--execute-colmap", action="store_true", help="Run COLMAP CUDA commands immediately")

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = _build_parser()
    args = parser.parse_args(argv)

    if args.command == "init-config":
        cfg = ScannerConfig()
        cfg.to_yaml(args.out)
        print(f"Wrote default WyzeScan 3D config to {args.out}")
        return 0

    if args.command == "provision-sd":
        cfg = ScannerConfig.from_yaml(args.config) if args.config else ScannerConfig()
        files = generate_thingino_sd_bundle(args.out_dir, args.ssid, args.password, config=cfg)
        print(f"Generated {len(files)} Thingino SD provisioning files in {args.out_dir}")
        return 0

    if args.command == "generate-charuco":
        svg = generate_charuco_platter_svg(args.out)
        print(f"Generated 1:1 160mm ChArUco turntable target at {svg}")
        return 0

    if args.command == "focus-assist":
        cfg = ScannerConfig.from_yaml(args.config) if args.config else ScannerConfig()
        client = ThinginoCameraClient(cfg.cameras, cfg.isp)
        scores = asyncio.run(poll_focus_scores(client))
        peaks: dict[str, float] = {}
        print(format_focus_report(cfg.cameras, scores, peaks))
        return 0

    if args.command == "scan":
        cfg = ScannerConfig.from_yaml(args.config) if args.config else ScannerConfig()
        orch = ScanOrchestrator(cfg)
        manifest = asyncio.run(orch.run_scan(args.scan_dir, num_steps=args.steps))
        tx_path = export_nerfstudio_transforms(args.scan_dir, manifest)
        print(
            f"Completed {manifest['total_images']}-image scan in {args.scan_dir} "
            f"(transforms: {tx_path})"
        )
        return 0

    if args.command == "reconstruct":
        manifest_path = args.scan_dir / "scan_manifest.json"
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        tx_path = export_nerfstudio_transforms(args.scan_dir, manifest)
        cmds = build_colmap_cuda_commands(args.scan_dir)
        script_path = args.scan_dir / "run_colmap_cuda.sh"
        script_lines = ["#!/usr/bin/env bash", "set -euo pipefail", "mkdir -p colmap_ws/sparse colmap_ws/dense"]
        for cmd in cmds:
            script_lines.append(" ".join(cmd))
        script_path.write_text("\n".join(script_lines) + "\n", encoding="utf-8")
        script_path.chmod(0o755)
        print(f"Wrote {tx_path} and CUDA COLMAP script {script_path}")
        if args.execute_colmap:
            for cmd in cmds:
                subprocess.run(cmd, check=True)
        return 0

    return 1


if __name__ == "__main__":
    raise SystemExit(main())
