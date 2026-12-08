"""Deterministic geometry & Prusa MK3.5S print-envelope checks for WyzeScan 3D CAD models."""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from cadgen import read_scene, read_step

from lib.hardware import (
    PRUSA_MK35S_MAX_X,
    PRUSA_MK35S_MAX_Y,
    PRUSA_MK35S_MAX_Z,
)

CAD_ROOT = Path(__file__).resolve().parent.parent

PRINTABLE_PARTS = [
    "pan_dock_base",
    "turntable_platter",
    "radial_arm",
    "arc_lower",
    "arc_upper",
    "wyze_v2_cradle",
    "m12_focus_ring",
    "turntable_base",
    "electronics_bay",
    "platter_v2",
    "camera_boom_bracket",
    "arch_knuckle",
]


def verify_all_parts() -> None:
    print("=== WyzeScan 3D Parametric CAD Verification ===")
    for stem in PRINTABLE_PARTS:
        step_path = CAD_ROOT / "STEP" / f"{stem}.step"
        stl_path = CAD_ROOT / "STL" / f"{stem}.stl"
        assert step_path.exists() and step_path.stat().st_size > 0, f"Missing STEP: {step_path}"
        assert stl_path.exists() and stl_path.stat().st_size > 0, f"Missing STL: {stl_path}"

        shape = read_step(str(step_path))
        bb = shape.bounding_box()
        dx, dy, dz = bb.size.X, bb.size.Y, bb.size.Z
        vol = shape.volume

        # Check fits inside Prusa MK3.5S build plate (250 x 210 x 210 mm, allowing XY swap on bed)
        fits_xy = (dx <= PRUSA_MK35S_MAX_X and dy <= PRUSA_MK35S_MAX_Y) or (
            dy <= PRUSA_MK35S_MAX_X and dx <= PRUSA_MK35S_MAX_Y
        )
        fits_z = dz <= PRUSA_MK35S_MAX_Z
        assert fits_xy and fits_z, (
            f"{stem} exceeds Prusa MK3.5S bed (250x210x210mm): {dx:.1f} x {dy:.1f} x {dz:.1f} mm"
        )
        assert vol > 100.0, f"{stem} has invalid volume: {vol:.1f} mm^3"
        print(
            f"[PASS] {stem:20s} | BBox: {dx:6.1f} x {dy:6.1f} x {dz:5.1f} mm | "
            f"Vol: {vol / 1000.0:6.2f} cm^3 | Fits MK3.5S: YES"
        )

    for assy_name in ("wyze_scanner_assembly", "turntable_v2", "turntable_v2_printed_arc", "turntable_v2_3seg"):
        assy_step = CAD_ROOT / "STEP" / f"{assy_name}.step"
        assert assy_step.exists() and assy_step.stat().st_size > 0
        assy_scene = read_scene(str(assy_step))
        leaves = list(assy_scene.leaves())
        assy_shape = read_step(str(assy_step))
        assy_bb = assy_shape.bounding_box()
        print(
            f"[PASS] {assy_name:20s} | BBox: {assy_bb.size.X:6.1f} x "
            f"{assy_bb.size.Y:6.1f} x {assy_bb.size.Z:5.1f} mm | Leaves: {len(leaves)}"
        )


if __name__ == "__main__":
    verify_all_parts()
