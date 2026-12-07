"""RTX 4070 Ti Super CUDA reconstruction pipeline (COLMAP + OpenMVS & Nerfstudio / 2DGS)."""
from __future__ import annotations

import json
import math
from pathlib import Path
import numpy as np


def spherical_fallback_c2w(elevation_deg: float, azimuth_deg: float, radius_mm: float = 240.0) -> list[list[float]]:
    """Compute nominal OpenGL/Nerfstudio camera-to-world 4x4 matrix (in meters or mm) from rig geometry."""
    el = math.radians(elevation_deg)
    az = math.radians(azimuth_deg)
    cam_pos = np.array(
        [
            radius_mm * math.cos(el) * math.cos(az),
            radius_mm * math.cos(el) * math.sin(az),
            radius_mm * math.sin(el),
        ],
        dtype=np.float64,
    )
    forward = -cam_pos / np.linalg.norm(cam_pos)
    world_up = np.array([0.0, 0.0, 1.0], dtype=np.float64)
    right = np.cross(forward, world_up)
    right /= np.linalg.norm(right)
    up = np.cross(right, forward)

    # OpenGL / Nerfstudio convention: +X right, +Y up, -Z look-at
    c2w = np.eye(4, dtype=np.float64)
    c2w[:3, 0] = right
    c2w[:3, 1] = up
    c2w[:3, 2] = -forward
    c2w[:3, 3] = cam_pos
    return c2w.tolist()


def export_nerfstudio_transforms(
    scan_dir: Path,
    manifest: dict,
    out_json: Path | None = None,
    width: int = 1920,
    height: int = 1080,
) -> Path:
    """Export `transforms.json` for Nerfstudio (`splatfacto` / `nerfacto`) and 2D Gaussian Splatting."""
    target = out_json or (scan_dir / "transforms.json")
    frames_out = []
    for item in manifest.get("frames", []):
        c2w = item.get("cam_to_world_4x4")
        if not c2w:
            c2w = spherical_fallback_c2w(
                elevation_deg=item["elevation_deg"],
                azimuth_deg=item["nominal_azimuth_deg"],
                radius_mm=item.get("radius_mm", 240.0),
            )
        frame_entry = {
            "file_path": item["file_path"],
            "transform_matrix": c2w,
            "camera_id": item["cam_id"],
        }
        if "mask_path" in item:
            frame_entry["mask_path"] = item["mask_path"]
        frames_out.append(frame_entry)

    payload = {
        "camera_model": "OPENCV",
        "fl_x": 1150.0 * (width / 1920.0),
        "fl_y": 1150.0 * (width / 1920.0),
        "cx": width / 2.0,
        "cy": height / 2.0,
        "w": width,
        "h": height,
        "k1": 0.0,
        "k2": 0.0,
        "p1": 0.0,
        "p2": 0.0,
        "metric_scale_unit": "mm",
        "frames": frames_out,
    }
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    return target


def build_colmap_cuda_commands(scan_dir: Path, workspace_dir: Path | None = None) -> list[list[str]]:
    """Build the CUDA-accelerated COLMAP + PatchMatch Stereo + Poisson meshing command sequence.

    Optimized for NVIDIA RTX 4070 Ti Super (`SiftExtraction.use_gpu=1`, `SiftMatching.use_gpu=1`,
    `PatchMatchStereo.gpu_index=0`, shared camera intrinsics per subfolder `--ImageReader.single_camera_per_folder 1`).
    """
    ws = workspace_dir or (scan_dir / "colmap_ws")
    db_path = ws / "database.db"
    img_dir = scan_dir / "images"
    mask_dir = scan_dir / "masks"
    sparse_dir = ws / "sparse"
    dense_dir = ws / "dense"

    return [
        [
            "colmap",
            "feature_extractor",
            "--database_path",
            str(db_path),
            "--image_path",
            str(img_dir),
            "--ImageReader.mask_path",
            str(mask_dir),
            "--ImageReader.camera_model",
            "OPENCV",
            "--ImageReader.single_camera_per_folder",
            "1",
            "--SiftExtraction.use_gpu",
            "1",
            "--SiftExtraction.max_num_features",
            "16384",
        ],
        [
            "colmap",
            "exhaustive_matcher",
            "--database_path",
            str(db_path),
            "--SiftMatching.use_gpu",
            "1",
        ],
        [
            "colmap",
            "mapper",
            "--database_path",
            str(db_path),
            "--image_path",
            str(img_dir),
            "--output_path",
            str(sparse_dir),
        ],
        [
            "colmap",
            "image_undistorter",
            "--image_path",
            str(img_dir),
            "--input_path",
            str(sparse_dir / "0"),
            "--output_path",
            str(dense_dir),
            "--output_type",
            "COLMAP",
        ],
        [
            "colmap",
            "patch_match_stereo",
            "--workspace_path",
            str(dense_dir),
            "--workspace_format",
            "COLMAP",
            "--PatchMatchStereo.gpu_index",
            "0",
            "--PatchMatchStereo.geom_consistency",
            "true",
        ],
        [
            "colmap",
            "stereo_fusion",
            "--workspace_path",
            str(dense_dir),
            "--workspace_format",
            "COLMAP",
            "--input_type",
            "geometric",
            "--output_path",
            str(dense_dir / "fused.ply"),
        ],
        [
            "colmap",
            "poisson_mesher",
            "--input_path",
            str(dense_dir / "fused.ply"),
            "--output_path",
            str(dense_dir / "meshed_poisson.ply"),
        ],
    ]
