"""Integration tests for ChArUco target generation, metric pose recovery, scan orchestrator, and CUDA exports."""
from __future__ import annotations

from pathlib import Path
import cv2
import httpx
import numpy as np
import pytest

from wyzescan.camera import ThinginoCameraClient
from wyzescan.charuco import (
    default_wyze_v2_intrinsics,
    detect_charuco_pose_and_mask,
    generate_charuco_platter_svg,
    render_charuco_board_png,
)
from wyzescan.config import ScannerConfig
from wyzescan.orchestrator import ScanOrchestrator
from wyzescan.reconstruct import build_colmap_cuda_commands, export_nerfstudio_transforms
from wyzescan.turntable import WyzePanTurntable


def _render_synthetic_turntable_view(azimuth_deg: float = 0.0, elevation_deg: float = 40.0) -> bytes:
    """Project the 6x6 ChArUco board into a synthetic 1920x1080 camera view at R=240mm."""
    board_gray = render_charuco_board_png(pixels_per_mm=10)
    board_bgr = cv2.cvtColor(board_gray, cv2.COLOR_GRAY2BGR)
    bh, bw = board_bgr.shape[:2]

    # 4 corners of the 108x108mm board in 3D platter coordinates (mm)
    half = 54.0
    pts_3d = np.array(
        [[-half, -half, 0.0], [half, -half, 0.0], [half, half, 0.0], [-half, half, 0.0]],
        dtype=np.float32,
    )

    el = np.radians(elevation_deg)
    az = np.radians(azimuth_deg)
    r = 240.0
    cam_pos = np.array([r * np.cos(el) * np.cos(az), r * np.cos(el) * np.sin(az), -r * np.sin(el)])
    forward = -cam_pos / np.linalg.norm(cam_pos)
    up_guess = np.array([0.0, 0.0, -1.0])
    right = np.cross(forward, up_guess)
    right /= np.linalg.norm(right)
    down = np.cross(forward, right)

    rot_w2c = np.vstack([right, down, forward])
    tvec = (-rot_w2c @ cam_pos).reshape(3, 1)
    rvec, _ = cv2.Rodrigues(rot_w2c)

    k_mat, dist = default_wyze_v2_intrinsics(1920, 1080)
    img_pts, _ = cv2.projectPoints(pts_3d, rvec, tvec, k_mat, dist)

    src_corners = np.array([[0, 0], [bw - 1, 0], [bw - 1, bh - 1], [0, bh - 1]], dtype=np.float32)
    h_mat = cv2.getPerspectiveTransform(src_corners, img_pts.reshape(4, 2).astype(np.float32))
    warped = cv2.warpPerspective(
        board_bgr,
        h_mat,
        (1920, 1080),
        borderMode=cv2.BORDER_CONSTANT,
        borderValue=(40, 40, 40),
    )
    ok, buf = cv2.imencode(".jpg", warped, [int(cv2.IMWRITE_JPEG_QUALITY), 98])
    assert ok
    return buf.tobytes()


def test_charuco_svg_generation_and_metric_pose_solver(tmp_path: Path) -> None:
    svg_path = generate_charuco_platter_svg(tmp_path / "charuco_platter_160mm.svg")
    assert svg_path.exists()
    svg_text = svg_path.read_text(encoding="utf-8")
    assert 'width="180.0mm"' in svg_text
    assert "SCALE CHECK: 50.0 mm" in svg_text

    jpg_bytes = _render_synthetic_turntable_view(azimuth_deg=15.0, elevation_deg=40.0)
    img_bgr = cv2.imdecode(np.frombuffer(jpg_bytes, dtype=np.uint8), cv2.IMREAD_COLOR)
    res = detect_charuco_pose_and_mask(img_bgr)
    assert res["pose_valid"] is True
    assert res["num_corners"] >= 12
    c2w = np.array(res["cam_to_world_4x4"])
    cam_dist_mm = float(np.linalg.norm(c2w[:3, 3]))
    # Recovered camera distance should be close to 240mm!
    assert 210.0 <= cam_dist_mm <= 270.0
    assert res["foreground_mask"].shape == (1080, 1920)


@pytest.mark.asyncio
async def test_full_scan_orchestration_and_nerfstudio_colmap_exports(tmp_path: Path) -> None:
    cfg = ScannerConfig()
    cfg.turntable.settle_seconds = 0.0
    synth_jpg = _render_synthetic_turntable_view(azimuth_deg=0.0, elevation_deg=40.0)

    async def mock_handler(request: httpx.Request) -> httpx.Response:
        if request.url.path == "/image.jpg":
            return httpx.Response(200, content=synth_jpg)
        return httpx.Response(200, text="OK")

    transport = httpx.MockTransport(mock_handler)
    cam_client = ThinginoCameraClient(cfg.cameras, cfg.isp, transport=transport)
    turntable = WyzePanTurntable(cfg.turntable, transport=transport)
    orch = ScanOrchestrator(cfg, camera_client=cam_client, turntable=turntable)

    scan_dir = tmp_path / "scan_01"
    manifest = await orch.run_scan(scan_dir, num_steps=4, solve_charuco=True)

    assert manifest["total_images"] == 20  # 4 steps * 5 cameras
    assert turntable.cumulative_steps == 0  # Verified automatic cord rewind!

    tx_json = export_nerfstudio_transforms(scan_dir, manifest)
    assert tx_json.exists()
    cmds = build_colmap_cuda_commands(scan_dir)
    assert len(cmds) == 7
    assert "--SiftExtraction.use_gpu" in cmds[0]
    assert "--PatchMatchStereo.gpu_index" in cmds[4]
