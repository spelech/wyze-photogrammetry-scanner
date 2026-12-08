#!/usr/bin/env python3
"""Sync CAD STLs, STEPs, GLBs, ChArUco calibration target, and renders into VitePress public assets."""
from __future__ import annotations

import shutil
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
DOCS_DIR = REPO_ROOT / "docs"
PUBLIC_DIR = DOCS_DIR / "public"


def copy_tree_clean(src_dir: Path, dst_dir: Path, pattern: str = "*", clean: bool = True) -> int:
    if clean and dst_dir.exists():
        shutil.rmtree(dst_dir)
    dst_dir.mkdir(parents=True, exist_ok=True)
    if not src_dir.exists():
        return 0
    count = 0
    for item in sorted(src_dir.glob(pattern)):
        if item.is_file():
            shutil.copy2(item, dst_dir / item.name)
            count += 1
    return count


def sync_public_assets() -> None:
    PUBLIC_DIR.mkdir(parents=True, exist_ok=True)

    icon_src = REPO_ROOT / "assets" / "icon.svg"
    if icon_src.exists():
        shutil.copy2(icon_src, PUBLIC_DIR / "icon.svg")

    n_stl = copy_tree_clean(REPO_ROOT / "cad" / "STL", PUBLIC_DIR / "downloads" / "stl", "*.stl")
    n_step = copy_tree_clean(REPO_ROOT / "cad" / "STEP", PUBLIC_DIR / "downloads" / "step", "*.step")
    n_glb = copy_tree_clean(REPO_ROOT / "cad" / "GLB", PUBLIC_DIR / "downloads" / "glb", "*.glb")
    n_cal = copy_tree_clean(REPO_ROOT / "calibration", PUBLIC_DIR / "downloads" / "calibration", "*.svg")
    n_renders = copy_tree_clean(REPO_ROOT / "assets" / "renders", PUBLIC_DIR / "renders", "*.png", clean=True)
    n_renders += copy_tree_clean(REPO_ROOT / "cad" / "renders", PUBLIC_DIR / "renders", "*.png", clean=False)

    print(
        f"Synced VitePress assets: {n_stl} STLs, {n_step} STEPs, "
        f"{n_glb} GLBs, {n_cal} calibration SVGs, {n_renders} renders."
    )


def main() -> None:
    sync_public_assets()


if __name__ == "__main__":
    main()
