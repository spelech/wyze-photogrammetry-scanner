"""Unit tests for WyzeScan 3D hardware drivers, ISP lock, focus peaking, and SD provisioning."""
from __future__ import annotations

from pathlib import Path
import cv2
import httpx
import numpy as np
import pytest

from wyzescan.camera import (
    ThinginoCameraClient,
    build_isp_lock_commands,
    compute_laplacian_sharpness,
)
from wyzescan.config import ScannerConfig
from wyzescan.focus_assist import format_focus_report, poll_focus_scores
from wyzescan.provision import generate_thingino_sd_bundle
from wyzescan.turntable import WyzePanTurntable


def _make_synthetic_jpeg(sharp: bool = True) -> bytes:
    img = np.zeros((240, 320, 3), dtype=np.uint8)
    # Draw checkerboard in center ROI
    for y in range(60, 180, 12):
        for x in range(80, 240, 12):
            if ((x // 12) + (y // 12)) % 2 == 0:
                img[y : y + 12, x : x + 12] = 255
    if not sharp:
        img = cv2.GaussianBlur(img, (21, 21), 8.0)
    ok, buf = cv2.imencode(".jpg", img, [int(cv2.IMWRITE_JPEG_QUALITY), 100])
    assert ok
    return buf.tobytes()


def test_config_roundtrip_and_sd_provisioning(tmp_path: Path) -> None:
    cfg = ScannerConfig()
    yaml_path = tmp_path / "scanner.yaml"
    cfg.to_yaml(yaml_path)
    loaded = ScannerConfig.from_yaml(yaml_path)
    assert len(loaded.cameras) == 5
    assert loaded.cameras[0].elevation_deg == 10.0
    assert loaded.cameras[4].elevation_deg == 70.0

    sd_dir = tmp_path / "sd"
    written = generate_thingino_sd_bundle(
        sd_dir,
        wifi_ssid="LabScan24G",
        wifi_password="secretpassword",
        config=loaded,
        ssh_pubkey="ssh-ed25519 AAAAC3Nza...",
    )
    assert len(written) == 8  # 5 cameras + 1 turntable + uEnv.txt + FLASHING_INSTRUCTIONS.txt
    cam1_env = (sd_dir / "thingino-cam1.env").read_text(encoding="utf-8")
    assert "board_profile=wyze_c2" in cam1_env
    assert "imp_sinter=off" in cam1_env
    tt_env = (sd_dir / "thingino-turntable.env").read_text(encoding="utf-8")
    assert "board_profile=wyze_cp1" in tt_env


def test_laplacian_sharpness_distinguishes_macro_focus() -> None:
    sharp_jpg = _make_synthetic_jpeg(sharp=True)
    blurry_jpg = _make_synthetic_jpeg(sharp=False)
    sharp_score = compute_laplacian_sharpness(sharp_jpg)
    blurry_score = compute_laplacian_sharpness(blurry_jpg)
    assert sharp_score > blurry_score * 10.0


@pytest.mark.asyncio
async def test_camera_isp_lock_and_parallel_burst_capture(tmp_path: Path) -> None:
    cfg = ScannerConfig()
    jpg_bytes = _make_synthetic_jpeg(sharp=True)
    recorded_urls: list[str] = []

    async def mock_handler(request: httpx.Request) -> httpx.Response:
        recorded_urls.append(str(request.url))
        if request.url.path == "/cgi-bin/imp.cgi":
            return httpx.Response(200, text="OK")
        if request.url.path == "/image.jpg":
            return httpx.Response(200, content=jpg_bytes, headers={"content-type": "image/jpeg"})
        return httpx.Response(404)

    transport = httpx.MockTransport(mock_handler)
    client = ThinginoCameraClient(cfg.cameras, cfg.isp, transport=transport)

    isp_cmds = build_isp_lock_commands(cfg.isp)
    assert "imp-control ae off" in isp_cmds
    assert "imp-control sinter off" in isp_cmds

    locked = await client.lock_all_isp()
    assert len(locked) == 5

    paths = await client.capture_burst(tmp_path / "images", step_index=0)
    assert len(paths) == 5
    for cam_id, p in paths.items():
        assert p.exists()
        assert p.read_bytes().startswith(b"\xff\xd8")

    scores = await poll_focus_scores(client)
    peaks: dict[str, float] = {}
    report = format_focus_report(cfg.cameras, scores, peaks)
    assert "LOCKED / SHARP" in report


@pytest.mark.asyncio
async def test_wyze_pan_turntable_stepping_and_cord_rewind() -> None:
    motor_calls: list[int] = []

    async def mock_motor(request: httpx.Request) -> httpx.Response:
        motor_calls.append(int(request.url.params["x"]))
        return httpx.Response(200, text="OK")

    cfg = ScannerConfig().turntable.model_copy(update={"settle_seconds": 0.0, "steps_per_360": 2400})
    tt = WyzePanTurntable(cfg, transport=httpx.MockTransport(mock_motor))

    for _ in range(30):
        await tt.step_angle(12.0)

    assert tt.cumulative_steps == 2400
    assert abs(tt.cumulative_degrees - 360.0) < 1e-6

    rewind_steps = await tt.rewind_home()
    assert rewind_steps == -2400
    assert tt.cumulative_steps == 0
    assert motor_calls[-1] == -2400
