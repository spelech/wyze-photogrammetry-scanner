"""Live M12 macro focus-peaking assistant across all 5 Wyze Cam v2 nodes."""
from __future__ import annotations

import httpx

from wyzescan.camera import ThinginoCameraClient, compute_laplacian_sharpness
from wyzescan.config import CameraNodeConfig


async def poll_focus_scores(
    client: ThinginoCameraClient,
) -> dict[str, float]:
    """Fetch a still frame from each camera and compute its central ROI Laplacian focus score."""
    scores: dict[str, float] = {}
    async with httpx.AsyncClient(
        timeout=client.timeout_s,
        transport=client._transport,
    ) as http:
        for cam in client.cameras:
            url = f"http://{cam.hostname}:{cam.http_port}/image.jpg"
            resp = await http.get(url, auth=(cam.username, cam.password))
            resp.raise_for_status()
            scores[cam.cam_id] = compute_laplacian_sharpness(resp.content)
    return scores


def format_focus_report(
    cameras: list[CameraNodeConfig],
    scores: dict[str, float],
    peak_scores: dict[str, float],
) -> str:
    """Format a terminal progress bar table for dialing the 3D-printed M12 focus rings."""
    lines = [
        "=== WyzeScan 3D M12 Macro Focus Peaking Assistant (Target: 240mm to Platter Center) ===",
        f"{'Cam ID':<8} | {'Angle':<7} | {'Host':<20} | {'Current':>9} | {'Peak':>9} | {'Status'}",
        "-" * 78,
    ]
    for cam in cameras:
        cur = scores.get(cam.cam_id, 0.0)
        peak = max(cur, peak_scores.get(cam.cam_id, 0.0))
        peak_scores[cam.cam_id] = peak
        ratio = (cur / peak) if peak > 1e-6 else 1.0
        status = "LOCKED / SHARP" if ratio >= 0.95 and cur > 50.0 else "TURN M12 RING"
        lines.append(
            f"{cam.cam_id:<8} | {cam.elevation_deg:>5.1f}° | {cam.hostname:<20} | "
            f"{cur:>9.1f} | {peak:>9.1f} | {status}"
        )
    return "\n".join(lines)
