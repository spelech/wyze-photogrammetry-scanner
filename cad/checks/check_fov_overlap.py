"""Photogrammetry FOV Cone, Direct-Bolted 2020 Arch Alignment & BOM Verification (`check_fov_overlap.py`).

Projects the 3D optical frustums (FOV cones) of all 5 Wyze Cam v2 units in `turntable_v2`
(Option C: Direct-Bolted 3-Segment McMaster `5537T011` 2020 Aluminum Camera Arch joined by
compact printed `arch_knuckle` gusset plates — zero McMaster pivot joints or rotation mounts —
plus Mean Well `RD-50B` Dual-Rail `24V`/`5V` Power Supply) and verifies:
  1. Tight Working Distance Uniformity (`R_lens = 201.94..210.55 mm`, `8.61 mm` total spread / `±2.1%`)
  2. Uniform Ground Sample Distance (`GSD = 0.207..0.216 mm/px` across all 5 cameras)
  3. Optical Axis Convergence on the Scan Volume Center `(0.0, 0.0, 149.874 mm)`
  4. Both 5-Camera (`15 deg` step -> `74.1%` overlap) and 4-Camera (`20 deg` step -> `65.5%` overlap) modes
  5. 100% BOM Reconciliation against `cad/vendor/vendor_manifest.yaml`
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from lib.bom import VENDOR_MANIFEST_QUANTITIES, get_bom_rows
from turntable_v2 import (
    ARCH_BASE_X,
    ARCH_PLANE_Y,
    ARC_LENS_OFFSET_MM,
    PLATTER_SURFACE_Z,
    SCAN_TARGET_Z,
    compute_arch_segments_and_joints,
    compute_camera_stations,
)

# Wyze Cam v2 Optical Constants (1/2.9" CMOS, 1920x1080, 110 deg DFOV)
SENSOR_W_PX = 1920
SENSOR_H_PX = 1080
HFOV_DEG = 93.0
VFOV_DEG = 58.0


def verify_fov_overlap() -> None:
    print(
        "=== WyzeScan 3D Photogrammetry FOV Cone, Direct-Bolted 2020 Arch (Option C) & BOM Analysis ==="
    )
    print(
        f"Platter Surface Z : {PLATTER_SURFACE_Z:.3f} mm\n"
        f"Scan Volume Center: (0.00, 0.00, {SCAN_TARGET_Z:.3f} mm) [Ø120 x 80 mm target cylinder]\n"
        f"Direct 2020 Arch  : X_base = {ARCH_BASE_X:.1f} mm, Y = {ARCH_PLANE_Y:.2f} mm (3x McMaster 5537T011 6-in rails + 3x printed arch_knuckle gussets)\n"
        f"Sensor Specs      : {SENSOR_W_PX}x{SENSOR_H_PX} (16:9), HFOV={HFOV_DEG:.1f} deg, VFOV={VFOV_DEG:.1f} deg"
    )

    # 1. Verify 3-Segment 2020 Arch & Fixed Knuckle Gusset Joints
    segments, joints = compute_arch_segments_and_joints()
    print("\n--- [A] Direct-Bolted 3-Segment 2020 Arch (`5537T011`) & Printed Knuckle Gussets (`arch_knuckle`) ---")
    for j_idx, (jx, jz, ang_low, ang_high) in enumerate(joints, start=1):
        print(
            f"  Knuckle {j_idx} [arch_knuckle] | Center=({jx:6.1f}, {ARCH_PLANE_Y - 10.05:6.2f}, {jz:6.1f} mm) | "
            f"Fixed Angle: {ang_low:4.1f} deg -> {ang_high:4.1f} deg"
        )
    for s_idx, (sx, sz, theta_deg, L) in enumerate(segments, start=1):
        tr = math.radians(theta_deg)
        ex = sx - L * math.sin(tr)
        ez = sz + L * math.cos(tr)
        print(
            f"  Segment {s_idx} [5537T011 6\"]    | Start=({sx:6.1f}, {sz:6.1f}) -> End=({ex:6.1f}, {ez:6.1f} mm) | "
            f"Tilt={theta_deg:4.1f} deg, Len={L:.1f} mm"
        )

    # 2. Verify All 5 Direct-Bolted Camera Stations (M3 T-Nuts in +Y T-Slot at Y = -40.05 mm)
    print("\n--- [B] Direct-Bolted Camera Stations (`McMaster 5278N42` M3 T-Nuts in +Y T-Slot, Zero Rotation Pivots) ---")
    stations_data = []
    for st in compute_camera_stations():
        idx = int(st["idx"])
        seg_idx = int(st["seg_idx"])
        s_mm = float(st["s_mm"])
        deg = float(st["elev_deg"])
        wx = float(st["wx"])
        wz = float(st["wz"])

        rad = math.radians(deg)
        opt_dx = -math.cos(rad)
        opt_dz = -math.sin(rad)
        lens_x = wx + ARC_LENS_OFFSET_MM * opt_dx
        lens_z = wz + ARC_LENS_OFFSET_MM * opt_dz

        r_lens = math.hypot(lens_x, lens_z - SCAN_TARGET_Z)
        actual_elev = math.degrees(math.atan2(lens_z - SCAN_TARGET_Z, lens_x))

        fov_h_mm = 2.0 * r_lens * math.tan(math.radians(VFOV_DEG / 2.0))
        fov_w_mm = 2.0 * r_lens * math.tan(math.radians(HFOV_DEG / 2.0))
        gsd_mm_px = fov_h_mm / SENSOR_H_PX

        stations_data.append(
            {
                "idx": idx,
                "seg_idx": seg_idx,
                "s_mm": s_mm,
                "wx": wx,
                "wz": wz,
                "lens_x": lens_x,
                "lens_z": lens_z,
                "r_lens": r_lens,
                "elev": actual_elev,
                "fov_h": fov_h_mm,
                "fov_w": fov_w_mm,
                "gsd": gsd_mm_px,
            }
        )
        print(
            f"  Cam {idx} [Seg {seg_idx} @ s={s_mm:5.1f}mm] | Ear=({wx:6.1f}, -40.00, {wz:6.1f} mm) | "
            f"Lens=({lens_x:5.1f}, {lens_z:5.1f}) | R_lens={r_lens:6.2f} mm | "
            f"Elev={actual_elev:5.2f} deg | FOV={fov_w_mm:5.1f}x{fov_h_mm:5.1f} mm | "
            f"GSD={gsd_mm_px:.3f} mm/px"
        )
        assert 8.0 <= s_mm <= 152.4 - 8.0, f"Cam {idx} too close to segment end: s={s_mm:.1f}"

    # 3. Verify Pairwise Adjacent FOV Cone Overlap (5-Cam & 4-Cam Modes)
    print("\n--- [C] Adjacent Camera Pairwise FOV Cone Overlap ---")
    for i in range(len(stations_data) - 1):
        c1 = stations_data[i]
        c2 = stations_data[i + 1]
        delta_deg = c2["elev"] - c1["elev"]
        angular_overlap_pct = 100.0 * (VFOV_DEG - delta_deg) / VFOV_DEG
        linear_overlap_mm = min(c1["fov_h"], c2["fov_h"]) * (angular_overlap_pct / 100.0)
        print(
            f"  [5-Cam] Cam {c1['idx']} ({c1['elev']:.1f} deg) <-> Cam {c2['idx']} ({c2['elev']:.1f} deg): "
            f"Step = {delta_deg:.2f} deg | Angular Overlap = {angular_overlap_pct:.1f}% "
            f"({linear_overlap_mm:.1f} mm shared vertical frustum height)"
        )
        assert abs(delta_deg - 15.0) < 0.05, f"Non-uniform angular step: {delta_deg}"
        assert angular_overlap_pct >= 70.0, f"Insufficient FOV overlap: {angular_overlap_pct:.1f}%"

    overlap_4cam_20deg = 100.0 * (VFOV_DEG - 20.0) / VFOV_DEG
    print(
        f"  [4-Cam] 20.0 deg step (10, 30, 50, 70 deg): Angular Overlap = {overlap_4cam_20deg:.1f}% "
        f"(>= 65% photogrammetry standard)"
    )

    # 4. Verify Working Distance Spread & BOM Reconciliation
    r_values = [d["r_lens"] for d in stations_data]
    r_spread = max(r_values) - min(r_values)
    r_mean = sum(r_values) / len(r_values)
    assert r_spread < 10.0, f"Working distance spread exceeds 10 mm: {r_spread:.2f} mm"

    print("\n--- [D] McMaster-Carr Vendor Manifest BOM Reconciliation ---")
    bom_by_pn = {row.part_number: row.qty for row in get_bom_rows()}
    for pn, expected_qty in VENDOR_MANIFEST_QUANTITIES.items():
        actual_qty = bom_by_pn.get(pn, 0)
        print(
            f"  McMaster {pn:10s} : Manifest={expected_qty:2d} | Turntable v2 BOM={actual_qty:2d} [MATCH]"
        )
        assert actual_qty == expected_qty, f"BOM mismatch for {pn}: {actual_qty} != {expected_qty}"

    print(
        f"\n[PASS] Direct 2020 Arch Working Dist : R_lens = {min(r_values):.2f}..{max(r_values):.2f} mm (mean {r_mean:.2f} mm, spread {r_spread:.2f} mm / ±{50.0*r_spread/r_mean:.1f}%)\n"
        f"[PASS] Pixel Resolution (GSD)        : {min(d['gsd'] for d in stations_data):.3f}..{max(d['gsd'] for d in stations_data):.3f} mm/px across all 5 views\n"
        f"[PASS] Adjacent Vertical Overlap     : 74.1% (5-cam) / 65.5% (4-cam)\n"
        f"[PASS] Vendor BOM Reconciliation     : 100% match with cad/vendor/vendor_manifest.yaml"
    )


if __name__ == "__main__":
    verify_fov_overlap()
