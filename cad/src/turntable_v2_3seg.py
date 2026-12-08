"""Complete WyzeScan 3D scanner rig with Rigid 2020 T-Base, 3-Segment McMaster 2020 Camera Arch,
and Self-Contained Single-24V-PSU Power & Control Architecture (`turntable_v2.py`).

Engineered for maximum optical accuracy, zero boolean interference, modular camera count
flexibility (3 to 7+ cameras), and single-power-supply operation using exact McMaster-Carr
2020 framing, locking pivots, rotation pivots, bearings, motor, shaft collar, and fasteners
(`vendor_manifest.yaml`):
  * Rigid McMaster 2020 Aluminum T-Base & Rear Arch Crossbar:
    - 1x Front Cross-Rail: McMaster `5537T228` (1 ft / 304.8 mm) along Y at X = -34.8 mm, Z = 10.0 mm
    - 1x Central Base Spine: McMaster `5537T228` (1 ft / 304.8 mm) along X at Y = 0.0 mm, Z = 10.0 mm
    - 1x Rear Arch Crossbar: McMaster `5537T011` (6 in / 152.4 mm) along Y at X = 245.0 mm, Z = 30.0 mm
      (bolted to the top of the Central Base Spine at Z = 20.0 mm and braced by a McMaster `5537T498`
      corner gusset bracket)
  * 3-Segment McMaster 2020 Camera Arch (`Y = -68.0 mm` plane):
    - 3x McMaster `5537T011` 6-in (152.4 mm) 2020 Aluminum Arch Segments (`arch_segment_1`,
      `arch_segment_2`, `arch_segment_3`) tilted at `0.0 deg`, `40.0 deg`, and `78.0 deg`
    - 3x McMaster `5537T82` Locking L-Handle Pivots (`locking_pivot_5537T82_1..3`) with handles
      oriented outward (`-Y`) for full hand clearance and instant angle adjustments
    - 5x McMaster `3136N53` 360-Degree Rotation Pivots (`rotation_pivot_3136N53_1..5`) + 5x
      McMaster `5278N44` M5 T-nuts allowing 3 to 7+ `wyze_v2_cradle` camera stations to slide
      anywhere along the 2020 T-slots and aim independently at `(0.0, 0.0, 149.874 mm)`
  * Self-Contained Single-24V-PSU Power & Control (`electronics_bay.py`):
    - 1x 3D-printed `electronics_bay` bolted directly to the Central Base Spine (`X = 135, 195 mm`)
    - Houses 2x `24V -> 5V` Buck Converter modules in parallel zones (Zone A: MCU + Cams 1-3;
      Zone B: Cams 4-7), 1x `ESP32-WROOM-32 DevKit` / `Raspberry Pi Pico W`, and 1x `A4988`/`TMC2209`
      stepper driver fed from a single 24V DC input jack
    - 3x McMaster `5537T851` Snap-Close 2020 Cable Holders routing the 5V USB camera harness up
      the rear face of all 3 arch segments.
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

# Support running directly or as package
sys.path.insert(0, str(Path(__file__).resolve().parent))

from cadgen import build123d as bd
from cadgen import step

from electronics_bay import build_electronics_bay
from lib.hardware import (
    ARC_RADIUS,
    CAMERA_ANGLES_LOWER,
    CAMERA_ANGLES_UPPER,
    WYZE_V2_CUBE_D,
    WYZE_V2_CUBE_H,
    WYZE_V2_CUBE_W,
    rounded_rect_prism,
)
from m12_focus_ring import build_m12_focus_ring
from platter_v2 import build_platter_v2
from turntable_base import FRAME_MOUNT_POINTS, build_turntable_base
from wyze_v2_cradle import build_wyze_v2_cradle

VENDOR = Path(__file__).resolve().parent.parent / "vendor"

# World vertical placements (mm)
RAIL_TOP_Z = 20.0
REAR_CROSS_TOP_Z = 40.0
PLATE_BOTTOM_Z = 80.0
PLATE_TOP_Z = 90.0
POCKET_FLOOR_Z = 87.0
BEARING_CENTER_Z = 90.937
BEARING_TOP_Z = 94.874
PLATTER_HUB_H = 10.0
PLATTER_SURFACE_Z = BEARING_TOP_Z + PLATTER_HUB_H + 5.0  # 109.874 mm (~110 mm)
SCAN_TARGET_OFFSET_Z = 40.0
SCAN_TARGET_Z = PLATTER_SURFACE_Z + SCAN_TARGET_OFFSET_Z  # 149.874 mm (~150 mm)
MOTOR_MOUNT_FACE_LOCAL_Z = 10.987

# 3-Segment McMaster 2020 Arch Geometry (`Y = -68.0 mm` plane)
ARCH_PLANE_Y = -68.0
ROTATION_PIVOT_Y = -49.0  # Mates arch +Y face (-58.0 mm) to cradle ear -Y face (-40.0 mm)
ARCH_BASE_X = 245.0
ARCH_BASE_PIVOT_Z = REAR_CROSS_TOP_Z + 15.0  # 55.0 mm (15.0 mm above Z = 40.0 mm Rear Crossbar)
ARCH_SEG_LEN_MM = 152.4                      # McMaster 5537T011 6-in (152.4 mm) 2020 rail
ARCH_JOINT_HALF_MM = 15.0                    # McMaster 5537T82 pivot center-to-face distance
ARCH_SEGMENT_ANGLES_DEG: tuple[float, float, float] = (0.0, 40.0, 78.0)

# Optical & compatibility parameters for check scripts
ARC_CRADLE_RADIUS_MM = ARC_RADIUS  # 240.0 mm nominal reference
ARC_LENS_OFFSET_MM = 42.0          # Lens front is at +42.0 mm from cradle pivot (-18 + 60)
ARC_LENS_RADIUS_MM = ARC_CRADLE_RADIUS_MM - ARC_LENS_OFFSET_MM
CAMERA_ELEVATIONS_DEG = tuple(list(CAMERA_ANGLES_LOWER) + list(CAMERA_ANGLES_UPPER))
COLUMN_CENTER_X = ARCH_BASE_X
MAST_X = ARCH_BASE_X
HINGE_PIN_X = ARCH_BASE_X
HINGE_PIN_Z = SCAN_TARGET_Z
BOOM_TILT_DEG = 0.0


def compute_arch_segments_and_joints() -> tuple[
    list[tuple[float, float, float, float]],
    list[tuple[float, float, float, float]],
]:
    """Returns `(segments, joints)` in the X-Z plane (`Y = ARCH_PLANE_Y`):
      - `segments`: list of `(sx, sz, theta_deg, length_mm)` for Segments 1, 2, 3
      - `joints`: list of `(jx, jz, ang_lower_deg, ang_upper_deg)` for Locking Pivots 1, 2, 3
    """
    t1, t2, t3 = ARCH_SEGMENT_ANGLES_DEG
    r1, r2, r3 = map(math.radians, (t1, t2, t3))
    L = ARCH_SEG_LEN_MM
    d = ARCH_JOINT_HALF_MM

    j1x, j1z = ARCH_BASE_X, ARCH_BASE_PIVOT_Z
    s1x, s1z = j1x - d * math.sin(r1), j1z + d * math.cos(r1)

    j2x, j2z = s1x - (L + d) * math.sin(r1), s1z + (L + d) * math.cos(r1)
    s2x, s2z = j2x - d * math.sin(r2), j2z + d * math.cos(r2)

    j3x, j3z = s2x - (L + d) * math.sin(r2), s2z + (L + d) * math.cos(r2)
    s3x, s3z = j3x - d * math.sin(r3), j3z + d * math.cos(r3)

    segments = [
        (s1x, s1z, t1, L),
        (s2x, s2z, t2, L),
        (s3x, s3z, t3, L),
    ]
    joints = [
        (j1x, j1z, 0.0, t1),
        (j2x, j2z, t1, t2),
        (j3x, j3z, t2, t3),
    ]
    return segments, joints


def compute_camera_stations() -> list[dict[str, float | int]]:
    """Computes the exact sliding position `s_mm` and world coordinates `(wx, wz)` along the
    3-segment 2020 arch for each camera elevation angle in `CAMERA_ELEVATIONS_DEG`.
    """
    segments, _ = compute_arch_segments_and_joints()
    stations: list[dict[str, float | int]] = []
    for idx, deg in enumerate(CAMERA_ELEVATIONS_DEG, start=1):
        rad = math.radians(deg)
        dx, dz = math.cos(rad), math.sin(rad)
        for seg_idx, (sx, sz, theta_deg, L) in enumerate(segments, start=1):
            tr = math.radians(theta_deg)
            ux, uz = -math.sin(tr), math.cos(tr)
            det = dx * (-uz) - dz * (-ux)
            if abs(det) < 1e-9:
                continue
            t_rad = (sx * (-uz) - (sz - SCAN_TARGET_Z) * (-ux)) / det
            s_pos = (dx * (sz - SCAN_TARGET_Z) - dz * sx) / det
            if 0.0 <= s_pos <= L:
                wx = t_rad * dx
                wz = SCAN_TARGET_Z + t_rad * dz
                r_lens = t_rad - ARC_LENS_OFFSET_MM
                stations.append(
                    {
                        "idx": idx,
                        "seg_idx": seg_idx,
                        "seg_angle_deg": theta_deg,
                        "elev_deg": deg,
                        "s_mm": s_pos,
                        "wx": wx,
                        "wz": wz,
                        "r_cradle": t_rad,
                        "r_lens": r_lens,
                    }
                )
                break
    return stations


def _vendor(name: str):
    return bd.import_step(str(VENDOR / name))


def _reference_wyze_v2_cube() -> bd.Shape:
    """Oriented in the cradle's local frame with lens pointing in +Z direction."""
    cube = bd.Pos(0, 0, 4.0) * rounded_rect_prism(
        WYZE_V2_CUBE_W, WYZE_V2_CUBE_D, WYZE_V2_CUBE_H, corner_r=6.5
    )
    lens = bd.Pos(0, 0, 4.0 + WYZE_V2_CUBE_H + 3.0) * bd.Cylinder(
        radius=7.0, height=6.0
    )
    cam = cube + lens
    cam.color = bd.Color(0.93, 0.93, 0.95)
    return cam


def _reference_power_and_control_modules() -> list[bd.Shape]:
    """Builds the internal electronics inside `electronics_bay` (at world `(165.0, 35.0, 20.0)`):
      - 2x `24V -> 5V` Buck Converter Modules (Zone A & Zone B, `43 x 21 x 11 mm`)
      - 1x `ESP32-WROOM-32` / `Pi Pico W` Controller Board (`54.3 x 25.4 mm`) + exact `esp32_wroom_32.step`
      - 1x `A4988` / `TMC2209` Stepper Motor Driver Carrier (`20.3 x 15.5 x 10 mm`)
    """
    mods: list[bd.Shape] = []
    # Buck Converter #1 (Zone A: MCU + Lower Cams 1-3) centered at (-20.0, -8.0) in bay frame
    buck1 = bd.Pos(165.0 - 20.0, 35.0 - 8.0, 27.2 + 5.5) * bd.Box(43.0, 21.0, 11.0)
    buck1.label = "buck_24v_5v_zone_a"
    buck1.color = bd.Color(0.10, 0.38, 0.68)
    mods.append(buck1)

    # Buck Converter #2 (Zone B: Upper Cams 4-7) centered at (-20.0, +22.0) in bay frame
    buck2 = bd.Pos(165.0 - 20.0, 35.0 + 22.0, 27.2 + 5.5) * bd.Box(43.0, 21.0, 11.0)
    buck2.label = "buck_24v_5v_zone_b"
    buck2.color = bd.Color(0.10, 0.38, 0.68)
    mods.append(buck2)

    # MCU Carrier PCB + exact ESP32-WROOM-32 module at (+28.0, +7.0) in bay frame
    mcu_pcb = bd.Pos(165.0 + 28.0, 35.0 + 7.0, 27.2 + 1.0) * bd.Box(25.4, 52.0, 2.0)
    mcu_pcb.label = "mcu_carrier_pcb"
    mcu_pcb.color = bd.Color(0.12, 0.45, 0.22)
    mods.append(mcu_pcb)

    esp32_mod = _vendor("esp32_wroom_32.step").moved(
        bd.Pos(165.0 + 28.0, 35.0 + 12.0, 29.3)
    )
    esp32_mod.label = "esp32_wroom_32_module"
    esp32_mod.color = bd.Color(0.78, 0.80, 0.82)
    mods.append(esp32_mod)

    # A4988 / TMC2209 Stepper Driver Carrier next to MCU at (+28.0, -16.0)
    drv = bd.Pos(165.0 + 28.0, 35.0 - 16.0, 29.3 + 4.0) * bd.Box(20.3, 15.5, 8.0)
    drv.label = "stepper_driver_a4988"
    drv.color = bd.Color(0.65, 0.16, 0.16)
    mods.append(drv)
    return mods


def build_turntable_v2(
    boom_tilt_deg: float = BOOM_TILT_DEG,
    include_fov_cones: bool = False,
) -> bd.Shape:
    _ = boom_tilt_deg
    cradle_proto = build_wyze_v2_cradle()
    ring_proto = build_m12_focus_ring()
    base_proto = build_turntable_base()
    platter_proto = build_platter_v2()
    elec_bay_proto = build_electronics_bay()

    # Exact McMaster-Carr Vendor STEP Components
    bearing = _vendor("mcmaster_6031K16_turntable.step")
    motor = _vendor("mcmaster_6627T91_nema17.step")
    collar = _vendor("mcmaster_9506T2_shaft_collar_5mm.step")
    rail_1ft = _vendor("mcmaster_5537T228_rail_20mm_1ft.step")
    rail_6in = _vendor("mcmaster_5537T011_rail_20mm_0p5ft.step")
    gusset_body = _vendor("mcmaster_5537T498_gusset_bracket.step").solids()[0]
    tee_plate_body = _vendor("mcmaster_5537T282_tee_bracket_20mm.step").solids()[0]
    end_cap = _vendor("mcmaster_5537T14_end_cap.step")

    # McMaster 5537T82 Locking L-Handle Pivot (20 mm rail) & 3136N53 360-Deg Rotation Pivot
    p82_step = _vendor("mcmaster_5537T82_locking_pivot_20mm.step")
    T_align_82 = bd.Rot(0, 0, 180) * bd.Rot(90, 0, 0) * bd.Rot(0, 90, 0)
    p82_lower_arm = bd.Compound(
        children=[T_align_82 * p82_step.solids()[i] for i in (0, 1, 2, 4, 5, 6, 7, 9)]
    )
    p82_upper_arm = (
        bd.Rot(0, 0, 180)
        * bd.Rot(0, 45, 0)
        * bd.Rot(90, 0, 0)
        * bd.Rot(0, 90, 0)
        * p82_step.solids()[3]
    )
    p360_body = _vendor("mcmaster_3136N53_rotation_pivot.step").solids()[0]

    # McMaster 5537T851 Snap-Close 2020 Cable Holder (with twist-in T-slot barb trimmed at rail face)
    ch_step = _vendor("mcmaster_5537T851_cable_holder_20mm.step")
    ch_proto = ch_step - (bd.Pos(0, -15.0, 0) * bd.Box(30.0, 10.0, 50.0))

    # Exact McMaster-Carr Fasteners & T-Nuts
    shcs_m3x8 = _vendor("mcmaster_91292A112_shcs_m3x8.step")
    shcs_m5x12 = _vendor("mcmaster_91292A125_shcs_m5x12.step")
    washer_m3 = _vendor("mcmaster_93475A210_washer_m3.step")
    washer_m5 = _vendor("mcmaster_93475A240_washer_m5.step")
    hex_nut_m3 = _vendor("mcmaster_91828A211_hex_nut_m3.step")

    tnut_m5_body = _vendor("mcmaster_5278N44_tnut_m5_20mm.step").solids()[1]
    t5_bb = tnut_m5_body.bounding_box()
    tnut_m5 = tnut_m5_body.moved(
        bd.Location((-t5_bb.center().X, -t5_bb.center().Y, -t5_bb.center().Z))
    )

    # 1. Rigid 2020 Aluminum T-Base Frame + Rear Arch Crossbar:
    #   1a. Front Cross-Rail (1 ft / 304.8 mm, `5537T228`) along Y at X = -34.8 mm, Z = 10.0 mm
    rail_cross = rail_1ft.moved(bd.Pos(-34.8, 0.0, 10.0) * bd.Rot(90, 0, 0))
    rail_cross.label = "rail_20mm_1ft_front_cross"

    #   1b. Central Base Spine (1 ft / 304.8 mm, `5537T228`) along X at Y = 0.0 mm, Z = 10.0 mm (X = -24.8..+280.0 mm)
    rail_spine = rail_1ft.moved(bd.Pos(127.6, 0.0, 10.0) * bd.Rot(0, 90, 0))
    rail_spine.label = "rail_20mm_1ft_spine"

    #   1c. Rear Arch Crossbar (6 in / 152.4 mm, `5537T011`) along Y on top of Spine at X = 245.0 mm, Z = 30.0 mm (Y = -111.2..+41.2 mm)
    rail_rear_cross = rail_6in.moved(bd.Pos(ARCH_BASE_X, -35.0, 30.0) * bd.Rot(90, 0, 0))
    rail_rear_cross.label = "rail_20mm_6in_rear_cross"

    #   1d. McMaster 5537T282 Black Tee Surface Plate uniting the underside (Z = -2.05..-0.05 mm) of the T-junction at X = -24.8 mm
    tee_plate = tee_plate_body.moved(
        bd.Pos(-24.8, 0.0, -2.05) * bd.Rot(0, 0, -90)
    )
    tee_plate.label = "tee_bracket_5537T282"

    #   1e. 3x McMaster 5537T498 Black Gusset Corner Brackets:
    gusset_t_left = gusset_body.moved(
        bd.Pos(-14.8, -20.0, 10.0) * bd.Rot(-90, 0, 0) * bd.Rot(0, -90, 0)
    )
    gusset_t_left.label = "gusset_corner_t_left"

    gusset_t_right = gusset_body.moved(
        bd.Pos(-14.8, 20.0, 10.0) * bd.Rot(90, 0, 0) * bd.Rot(0, 90, 0)
    )
    gusset_t_right.label = "gusset_corner_t_right"

    gusset_rear_cross = gusset_body.moved(
        bd.Pos(ARCH_BASE_X + 20.0, 0.0, 30.0) * bd.Rot(0, 0, -90)
    )
    gusset_rear_cross.label = "gusset_corner_rear_cross"

    # 2. 3-Segment McMaster 2020 Camera Arch (`3x 5537T011` 6-in rails + `3x 5537T82` Locking L-Handle Pivots
    #    + `3x 5537T851` Snap-Close 2020 Cable Holders):
    segments, joints = compute_arch_segments_and_joints()
    arch_parts: list[bd.Shape] = []

    for seg_idx, (sx, sz, theta_deg, L) in enumerate(segments, start=1):
        tr = math.radians(theta_deg)
        cx = sx - (L / 2.0) * math.sin(tr)
        cz = sz + (L / 2.0) * math.cos(tr)
        seg_loc = bd.Pos(cx, ARCH_PLANE_Y, cz) * bd.Rot(0, -theta_deg, 0)

        seg_rail = rail_6in.moved(seg_loc)
        seg_rail.label = f"arch_segment_{seg_idx}_5537T011"
        arch_parts.append(seg_rail)

        # Snap-close 2020 cable holder (`5537T851`) on the rear/outer (+X_local) face of each segment
        ch_inst = (
            seg_loc * bd.Pos(20.0, 0.0, 0.0) * bd.Rot(90, 0, 0) * bd.Rot(0, 0, -90)
        ) * ch_proto
        ch_inst.label = f"cable_holder_5537T851_{seg_idx}"
        ch_inst.color = bd.Color(0.18, 0.19, 0.21)
        arch_parts.append(ch_inst)

    for j_idx, (jx, jz, ang_low, ang_high) in enumerate(joints, start=1):
        p_low = p82_lower_arm.moved(
            bd.Pos(jx, ARCH_PLANE_Y, jz) * bd.Rot(0, -ang_low, 0)
        )
        p_high = p82_upper_arm.moved(
            bd.Pos(jx, ARCH_PLANE_Y, jz) * bd.Rot(0, -ang_high, 0)
        )
        piv = bd.Compound(children=list(p_low.solids()) + list(p_high.solids()))
        piv.label = f"locking_pivot_5537T82_{j_idx}"
        piv.color = bd.Color(0.20, 0.21, 0.23)
        arch_parts.append(piv)

    # 6x McMaster 5537T14 End Caps on all 6 exposed rail ends:
    cap_cross_left = end_cap.moved(bd.Pos(-34.8, -152.4, 10.0) * bd.Rot(90, 0, 0))
    cap_cross_left.label = "end_cap_cross_left"

    cap_cross_right = end_cap.moved(bd.Pos(-34.8, 152.4, 10.0) * bd.Rot(-90, 0, 0))
    cap_cross_right.label = "end_cap_cross_right"

    cap_spine_rear = end_cap.moved(bd.Pos(280.0, 0.0, 10.0) * bd.Rot(0, 90, 0))
    cap_spine_rear.label = "end_cap_spine_rear"

    cap_rc_left = end_cap.moved(
        bd.Pos(ARCH_BASE_X, -35.0 - 76.2, 30.0) * bd.Rot(90, 0, 0)
    )
    cap_rc_left.label = "end_cap_rear_cross_left"

    cap_rc_right = end_cap.moved(
        bd.Pos(ARCH_BASE_X, -35.0 + 76.2, 30.0) * bd.Rot(-90, 0, 0)
    )
    cap_rc_right.label = "end_cap_rear_cross_right"

    s3x, s3z, t3_deg, L3 = segments[2]
    r3_rad = math.radians(t3_deg)
    top3_x = s3x - L3 * math.sin(r3_rad)
    top3_z = s3z + L3 * math.cos(r3_rad)
    cap_arch_top = end_cap.moved(
        bd.Pos(top3_x, ARCH_PLANE_Y, top3_z) * bd.Rot(0, -t3_deg, 0)
    )
    cap_arch_top.label = "end_cap_arch_top"

    # 3. Turntable Gantry Saddle Housing: sits directly on the 2020 T-Base Frame at Z = 20.0..90.0 mm
    base = base_proto.moved(bd.Location((0.0, 0.0, PLATE_BOTTOM_Z)))
    base.label = "turntable_base"
    base.color = bd.Color(0.25, 0.27, 0.30)

    # 4. Self-Contained Single-PSU Power & Control Bay (`electronics_bay`) on Spine at X = 165.0, Y = 35.0, Z = 20.0 mm
    elec_bay = elec_bay_proto.moved(bd.Location((165.0, 35.0, RAIL_TOP_Z)))
    elec_bay.label = "electronics_bay"
    elec_bay.color = bd.Color(0.22, 0.25, 0.29)

    # 5. Motor: McMaster 6627T91 NEMA 17
    motor_placed = motor.moved(
        bd.Location((0.0, 0.0, PLATE_BOTTOM_Z - MOTOR_MOUNT_FACE_LOCAL_Z))
    )
    motor_placed.label = "nema17_6627T91"
    motor_placed.color = bd.Color(0.12, 0.12, 0.13)

    # 6. Bearing: McMaster 6031K16
    bearing_placed = bearing.moved(
        bd.Pos(0.0, 0.0, BEARING_CENTER_Z) * bd.Rot(90, 0, 0)
    )
    bearing_placed.label = "turntable_bearing_6031K16"
    bearing_placed.color = bd.Color(0.62, 0.64, 0.68)

    # 7. Shaft Collar Hub: McMaster 9506T2
    collar_placed = collar.moved(bd.Pos(0.0, 0.0, 99.5))
    collar_placed.label = "shaft_collar_9506T2"
    collar_placed.color = bd.Color(0.75, 0.77, 0.80)

    # 8. Platter: hub bottom rests directly on the rotating inner square at Z=94.874
    platter_placed = platter_proto.moved(
        bd.Location((0.0, 0.0, BEARING_TOP_Z + PLATTER_HUB_H))
    )
    platter_placed.label = "platter_v2"
    platter_placed.color = bd.Color(0.92, 0.55, 0.12)

    children = [
        rail_cross,
        rail_spine,
        rail_rear_cross,
        tee_plate,
        gusset_t_left,
        gusset_t_right,
        gusset_rear_cross,
        cap_cross_left,
        cap_cross_right,
        cap_spine_rear,
        cap_rc_left,
        cap_rc_right,
        cap_arch_top,
        *arch_parts,
        base,
        elec_bay,
        *_reference_power_and_control_modules(),
        motor_placed,
        bearing_placed,
        collar_placed,
        platter_placed,
    ]

    # 9. Turntable Base + Electronics Bay Frame Fasteners (6x M5x12 SHCS + 6x M5 Washers + 6x M5 T-Nuts,
    #    plus 6x M5 T-Nuts in the 2020 arch & rear crossbar for the 5x 3136N53 camera pivots and base pivot = 12x M5 T-Nuts total):
    all_m5_frame_mounts = list(FRAME_MOUNT_POINTS) + [(135.0, 0.0), (195.0, 0.0)]
    for idx, (fx, fy) in enumerate(all_m5_frame_mounts, start=1):
        w_m5 = washer_m5.moved(bd.Pos(fx, fy, 26.55))
        w_m5.label = f"washer_m5_frame_{idx}"
        children.append(w_m5)

        s_m5 = shcs_m5x12.moved(bd.Pos(fx, fy, 26.55 + 3.55))
        s_m5.label = f"shcs_m5x12_frame_{idx}"
        children.append(s_m5)

    for idx, (tx, ty, tz, rot_z) in enumerate(
        [
            (-34.8, -52.0, 16.0, 90.0),
            (-34.8, 52.0, 16.0, 90.0),
            (38.0, 0.0, 16.0, 0.0),
            (58.0, 0.0, 16.0, 0.0),
            (135.0, 0.0, 16.0, 0.0),
            (195.0, 0.0, 16.0, 0.0),
            (ARCH_BASE_X, ARCH_PLANE_Y, 36.0, 90.0),
        ],
        start=1,
    ):
        tn5 = tnut_m5.moved(bd.Pos(tx, ty, tz) * bd.Rot(0, 0, rot_z))
        tn5.label = f"tnut_m5_5278N44_{idx}"
        children.append(tn5)

    # 10. Bearing Outer-Ring Mount Fasteners (4x M3x8 SHCS + 4x M3 washers at R = 46.02 mm)
    for idx, (bx, by) in enumerate(
        [(46.02, 0.0), (-46.02, 0.0), (0.0, 46.02), (0.0, -46.02)], start=1
    ):
        w_b = washer_m3.moved(bd.Pos(bx, by, 89.25))
        w_b.label = f"washer_m3_bearing_{idx}"
        children.append(w_b)

        s_b = shcs_m3x8.moved(bd.Pos(bx, by, 89.25 + 2.80))
        s_b.label = f"shcs_m3x8_bearing_{idx}"
        children.append(s_b)

    # 11. Platter split-hub M3 hex nut (McMaster 91828A211)
    nut_hub = hex_nut_m3.moved(
        bd.Pos(18.0, -39.0, BEARING_TOP_Z + 5.0) * bd.Rot(90, 0, 0)
    )
    nut_hub.label = "hex_nut_m3_91828A211_hub"
    children.append(nut_hub)

    # 12. 5x Sliding & Tilting Camera Stations on the 3-Segment 2020 Arch:
    #     Each station uses 1x McMaster 3136N53 360-Degree Rotation Pivot + 1x McMaster 5278N44 M5 T-nut
    #     in the arch segment's +Y T-slot (`Y = -62.0 mm`), mating flush against `wyze_v2_cradle` at `Y = -40.0 mm`.
    cam_proto = _reference_wyze_v2_cube()
    for st in compute_camera_stations():
        idx = int(st["idx"])
        elev_deg = float(st["elev_deg"])
        seg_angle_deg = float(st["seg_angle_deg"])
        wx = float(st["wx"])
        wz = float(st["wz"])

        # McMaster 3136N53 360-degree rotation pivot between Y = -58.0 mm (arch rail) and Y = -40.0 mm (cradle ear)
        rp = p360_body.moved(
            bd.Pos(wx, ROTATION_PIVOT_Y, wz) * bd.Rot(0, -seg_angle_deg, 0)
        )
        rp.label = f"rotation_pivot_3136N53_{idx}"
        rp.color = bd.Color(0.22, 0.23, 0.25)
        children.append(rp)

        # McMaster 5278N44 M5 T-nut inside the arch segment's +Y T-slot (`Y = -62.0 mm`)
        tn_cam = tnut_m5.moved(
            bd.Pos(wx, ARCH_PLANE_Y + 6.0, wz)
            * bd.Rot(0, -seg_angle_deg, 0)
            * bd.Rot(-90, 0, 0)
            * bd.Rot(0, 0, 90)
        )
        tn_cam.label = f"tnut_m5_5278N44_cam_{idx}"
        children.append(tn_cam)

        aim_loc = (
            bd.Pos(wx, 0.0, wz)
            * bd.Rot(0.0, -(90.0 + elev_deg), 0.0)
            * bd.Rot(0.0, 0.0, 90.0)
            * bd.Pos(0.0, 0.0, -18.0)
        )

        c_inst = cradle_proto.moved(aim_loc)
        c_inst.label = f"wyze_v2_cradle_{idx}_{int(round(elev_deg))}deg"
        children.append(c_inst)

        cam_inst = cam_proto.moved(aim_loc)
        cam_inst.label = f"ref_wyze_v2_cam_{idx}"
        children.append(cam_inst)

        ring_inst = ring_proto.moved(aim_loc * bd.Pos(0.0, 0.0, 60.0))
        ring_inst.label = f"m12_focus_ring_{idx}"
        children.append(ring_inst)

        if include_fov_cones:
            fov_len = float(st["r_lens"])
            half_v = fov_len * math.tan(math.radians(58.0 / 2.0))
            half_h = fov_len * math.tan(math.radians(93.0 / 2.0))
            cone = bd.loft(
                [
                    bd.Pos(0, 0, 60.0) * bd.Rectangle(12.0, 12.0),
                    bd.Pos(0, 0, 60.0 + fov_len)
                    * bd.Rectangle(2.0 * half_v, 2.0 * half_h),
                ]
            )
            cone_inst = cone.moved(aim_loc)
            cone_inst.label = f"fov_frustum_cam_{idx}"
            cone_inst.color = bd.Color(0.20, 0.75, 0.95, 0.18)
            children.append(cone_inst)

    assy = bd.Compound(children=children, label="turntable_v2_3seg")
    return assy


@step(out="../STEP/turntable_v2_3seg.step")
def turntable_v2_3seg():
    return build_turntable_v2()


if __name__ == "__main__":
    turntable_v2_3seg()
