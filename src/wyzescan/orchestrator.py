"""End-to-end multi-camera scan orchestrator with ISP lock, ChArUco metric pose extraction, and cord rewind."""
from __future__ import annotations

import json
from pathlib import Path
import cv2

from wyzescan.camera import ThinginoCameraClient
from wyzescan.charuco import detect_charuco_pose_and_mask
from wyzescan.config import ScannerConfig
from wyzescan.turntable import WyzePanTurntable


class ScanOrchestrator:
    """Coordinates the 5 Wyze Cam v2 cameras and the Wyze Cam Pan turntable across a 360° scan."""

    def __init__(
        self,
        config: ScannerConfig,
        camera_client: ThinginoCameraClient | None = None,
        turntable: WyzePanTurntable | None = None,
    ) -> None:
        self.config = config
        self.camera_client = camera_client or ThinginoCameraClient(config.cameras, config.isp)
        self.turntable = turntable or WyzePanTurntable(config.turntable)

    async def run_scan(
        self,
        scan_dir: Path,
        num_steps: int = 30,
        solve_charuco: bool = True,
    ) -> dict:
        """Execute a full 360° multi-angle scan and always unwind the turntable cord on exit."""
        images_dir = scan_dir / "images"
        masks_dir = scan_dir / "masks"
        images_dir.mkdir(parents=True, exist_ok=True)
        masks_dir.mkdir(parents=True, exist_ok=True)

        step_deg = 360.0 / num_steps
        await self.camera_client.lock_all_isp()

        frames_metadata: list[dict] = []
        try:
            for step_idx in range(num_steps):
                nominal_azimuth_deg = step_idx * step_deg
                if step_idx > 0:
                    await self.turntable.step_angle(step_deg)

                captured = await self.camera_client.capture_burst(images_dir, step_idx)
                for cam in self.config.cameras:
                    img_path = captured[cam.cam_id]
                    rel_img_path = img_path.relative_to(scan_dir)
                    entry: dict = {
                        "cam_id": cam.cam_id,
                        "step_index": step_idx,
                        "elevation_deg": cam.elevation_deg,
                        "nominal_azimuth_deg": nominal_azimuth_deg,
                        "radius_mm": cam.radius_mm,
                        "file_path": str(rel_img_path),
                    }
                    if solve_charuco:
                        img_bgr = cv2.imread(str(img_path), cv2.IMREAD_COLOR)
                        if img_bgr is not None:
                            res = detect_charuco_pose_and_mask(img_bgr)
                            mask_path = masks_dir / cam.cam_id / f"step_{step_idx:03d}.png"
                            mask_path.parent.mkdir(parents=True, exist_ok=True)
                            cv2.imwrite(str(mask_path), res["foreground_mask"])
                            entry["mask_path"] = str(mask_path.relative_to(scan_dir))
                            entry["pose_valid"] = res["pose_valid"]
                            entry["num_charuco_corners"] = res["num_corners"]
                            entry["cam_to_world_4x4"] = res["cam_to_world_4x4"]
                    frames_metadata.append(entry)
        finally:
            if self.config.turntable.auto_rewind:
                await self.turntable.rewind_home()

        manifest = {
            "num_steps": num_steps,
            "step_degrees": step_deg,
            "platter_diameter_mm": self.config.platter_diameter_mm,
            "total_images": len(frames_metadata),
            "frames": frames_metadata,
        }
        manifest_path = scan_dir / "scan_manifest.json"
        manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
        return manifest
