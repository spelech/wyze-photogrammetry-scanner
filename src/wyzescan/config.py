"""Pydantic configuration models for the WyzeScan 3D rig."""
from __future__ import annotations

from pathlib import Path
import yaml
from pydantic import BaseModel, Field


class IspSettings(BaseModel):
    """Deterministic Thingino / Ingenic T20 ISP settings for photogrammetry."""

    iso_gain: int = Field(default=0, ge=0, le=32, description="0 = base ISO 100")
    isp_gain: int = Field(default=0, ge=0, le=32)
    exposure_us: int = Field(default=8333, ge=100, le=100000, description="1/120s default shutter")
    wb_red_gain: int = Field(default=145, ge=50, le=400)
    wb_blue_gain: int = Field(default=135, ge=50, le=400)
    disable_denoise: bool = Field(default=True, description="Disable sinter/temper spatial/temporal denoise")
    sharpness: int = Field(default=128, ge=0, le=255)


class CameraNodeConfig(BaseModel):
    """Single Wyze Cam v2 camera node mounted on the vertical arc."""

    cam_id: str = Field(..., description="Unique camera identifier, e.g. cam1")
    hostname: str = Field(..., description="Hostname or IP on local Wi-Fi")
    elevation_deg: float = Field(..., description="Mounting angle on vertical arc (10, 25, 40, 55, 70)")
    radius_mm: float = Field(default=240.0, description="Radial distance from platter center (mm)")
    http_port: int = Field(default=80)
    username: str = Field(default="root")
    password: str = Field(default="thingino")


class TurntableConfig(BaseModel):
    """Wyze Cam Pan v1 motorized turntable configuration."""

    hostname: str = Field(default="wyze-turntable.local")
    http_port: int = Field(default=80)
    steps_per_360: int = Field(default=2400, gt=0, description="Total horizontal motor steps per 360 deg")
    settle_seconds: float = Field(default=0.5, ge=0.0, description="Vibration settle delay after stepping")
    auto_rewind: bool = Field(default=True, description="Unwind -360 deg at end of scan to prevent cord twist")


class ScannerConfig(BaseModel):
    """Top-level WyzeScan 3D rig configuration."""

    platter_diameter_mm: float = Field(default=160.0)
    charuco_square_mm: float = Field(default=20.0)
    charuco_marker_mm: float = Field(default=15.0)
    isp: IspSettings = Field(default_factory=IspSettings)
    turntable: TurntableConfig = Field(default_factory=TurntableConfig)
    cameras: list[CameraNodeConfig] = Field(
        default_factory=lambda: [
            CameraNodeConfig(cam_id="cam1", hostname="wyze-cam-1.local", elevation_deg=10.0),
            CameraNodeConfig(cam_id="cam2", hostname="wyze-cam-2.local", elevation_deg=25.0),
            CameraNodeConfig(cam_id="cam3", hostname="wyze-cam-3.local", elevation_deg=40.0),
            CameraNodeConfig(cam_id="cam4", hostname="wyze-cam-4.local", elevation_deg=55.0),
            CameraNodeConfig(cam_id="cam5", hostname="wyze-cam-5.local", elevation_deg=70.0),
        ]
    )

    @classmethod
    def from_yaml(cls, path: Path) -> ScannerConfig:
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
        return cls.model_validate(data or {})

    def to_yaml(self, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(
            yaml.safe_dump(self.model_dump(mode="json"), sort_keys=False),
            encoding="utf-8",
        )
