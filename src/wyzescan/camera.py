"""Async Thingino camera client for ISP locking, parallel snapshot bursts, and focus peaking."""
from __future__ import annotations

import asyncio
from pathlib import Path
import cv2
import httpx
import numpy as np

from wyzescan.config import CameraNodeConfig, IspSettings


def compute_laplacian_sharpness(image_bytes_or_bgr: bytes | np.ndarray, roi_fraction: float = 0.4) -> float:
    """Compute variance of Laplacian on the central ROI of an image for M12 macro focus peaking."""
    if isinstance(image_bytes_or_bgr, (bytes, bytearray)):
        arr = np.frombuffer(image_bytes_or_bgr, dtype=np.uint8)
        img = cv2.imdecode(arr, cv2.IMREAD_GRAYSCALE)
        if img is None:
            raise ValueError("Failed to decode image bytes for sharpness calculation")
    else:
        if image_bytes_or_bgr.ndim == 3:
            img = cv2.cvtColor(image_bytes_or_bgr, cv2.COLOR_BGR2GRAY)
        else:
            img = image_bytes_or_bgr

    h, w = img.shape[:2]
    rh = max(8, int(h * roi_fraction))
    rw = max(8, int(w * roi_fraction))
    y0 = (h - rh) // 2
    x0 = (w - rw) // 2
    roi = img[y0 : y0 + rh, x0 : x0 + rw]
    lap = cv2.Laplacian(roi, cv2.CV_64F)
    return float(lap.var())


def build_isp_lock_commands(isp: IspSettings) -> list[str]:
    """Build deterministic Ingenic T20 `/sbin/imp-control` ISP lock commands for Thingino."""
    cmds = [
        "imp-control ae off",
        f"imp-control again {isp.iso_gain}",
        f"imp-control ispgain {isp.isp_gain}",
        f"imp-control itime {isp.exposure_us}",
        "imp-control awb off",
        f"imp-control rgain {isp.wb_red_gain}",
        f"imp-control bgain {isp.wb_blue_gain}",
        f"imp-control sharpen {isp.sharpness}",
    ]
    if isp.disable_denoise:
        cmds.extend(["imp-control sinter off", "imp-control temper off"])
    return cmds


class ThinginoCameraClient:
    """Async HTTP client for a group of Thingino Wyze Cam v2 nodes."""

    def __init__(
        self,
        cameras: list[CameraNodeConfig],
        isp: IspSettings | None = None,
        timeout_s: float = 5.0,
        transport: httpx.AsyncBaseTransport | None = None,
    ) -> None:
        self.cameras = cameras
        self.isp = isp or IspSettings()
        self.timeout_s = timeout_s
        self._transport = transport

    def _base_url(self, cam: CameraNodeConfig) -> str:
        return f"http://{cam.hostname}:{cam.http_port}"

    async def lock_all_isp(self) -> dict[str, list[str]]:
        """Lock exposure, ISO=100, white balance, and disable denoise across all cameras."""
        cmds = build_isp_lock_commands(self.isp)
        results: dict[str, list[str]] = {}
        async with httpx.AsyncClient(
            timeout=self.timeout_s,
            transport=self._transport,
        ) as client:
            for cam in self.cameras:
                url = f"{self._base_url(cam)}/cgi-bin/imp.cgi"
                for cmd in cmds:
                    await client.get(url, params={"cmd": cmd}, auth=(cam.username, cam.password))
                results[cam.cam_id] = cmds
        return results

    async def capture_single(
        self,
        client: httpx.AsyncClient,
        cam: CameraNodeConfig,
        out_path: Path,
        max_retries: int = 3,
    ) -> Path:
        """Fetch an uncompressed/Q100 still image from one camera with header validation and retry."""
        url = f"{self._base_url(cam)}/image.jpg"
        last_err: Exception | None = None
        for attempt in range(max_retries):
            try:
                resp = await client.get(url, auth=(cam.username, cam.password))
                resp.raise_for_status()
                data = resp.content
                if len(data) < 64 or not data.startswith(b"\xff\xd8"):
                    raise ValueError(f"Invalid JPEG payload from {cam.cam_id} ({len(data)} bytes)")
                out_path.parent.mkdir(parents=True, exist_ok=True)
                out_path.write_bytes(data)
                return out_path
            except Exception as exc:
                last_err = exc
                if attempt + 1 < max_retries:
                    await asyncio.sleep(0.15 * (attempt + 1))
        raise RuntimeError(f"Failed capturing from {cam.cam_id} after {max_retries} attempts: {last_err}")

    async def capture_burst(self, step_dir: Path, step_index: int) -> dict[str, Path]:
        """Trigger all 5 cameras simultaneously in an async HTTP burst."""
        async with httpx.AsyncClient(
            timeout=self.timeout_s,
            transport=self._transport,
        ) as client:
            tasks = {
                cam.cam_id: self.capture_single(
                    client,
                    cam,
                    step_dir / cam.cam_id / f"step_{step_index:03d}.jpg",
                )
                for cam in self.cameras
            }
            paths = await asyncio.gather(*tasks.values())
            return dict(zip(tasks.keys(), paths))
