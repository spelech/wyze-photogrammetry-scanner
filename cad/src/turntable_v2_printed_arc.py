"""Low-Cost Fixed-Arc & Dual-Rail Mean Well PSU WyzeScan 3D Scanner Rig (`turntable_v2.py`).

Option B (Cost-Optimized Fixed 4/5-Camera Circular Arc + Dual-Rail `24V`/`5V` Mean Well `RD-50B` PSU)
while preserving the 3-Segment Articulated 2020 Arch design as Option A in `turntable_v2_3seg.py`.

How Option B slashes part count and McMaster hardware cost by ~$155 (-55%):
  * Replaces 4x 6-in 2020 rails (`5537T011`), 3x Locking L-Handle Pivots (`5537T82`), and
    5x 360-Degree Rotation Pivots (`3136N53`) with:
    - 1x Single Vertical 1-ft 2020 Column (`5537T228` at `X = 270.0 mm, Y = 0.0 mm`) — so the
      entire aluminum frame uses just **3x identical 1-ft `5537T228` rails** (`$29.46` total)!
    - The 3D-printed Constant-Radius Circular Camera Arc (`arc_lower.py` + `arc_upper.py`,
      `R_cradle = 240.0 mm`, `R_lens = 198.0 mm`) bridged to the single vertical column via
      3x printed `camera_boom_bracket` clamps (`foot` at `Z = 56.374 mm`, `mid` at `Z = 155.00 mm`,
      `splice` at `Z = 277.90 mm`).
    - Fixed precision-indexed M3 stations at **`10°, 25°, 40°, 55°, 70°`** (use all 5 stations,
      or populate 4 stations for a 4-camera build) where `wyze_v2_cradle` bolts directly to the
      printed arc with M3x16 SHCS (`91292A115`) and M3 heat-set inserts.
  * Self-Contained Dual-Rail Power & Control Architecture (`electronics_bay.py`):
    - Mounts a **Mean Well `RD-50B` (53.6W) Dual-Output Enclosed AC/DC Power Supply** (`99 x 97 x 36 mm`)
      directly on the base spine tray (`X = 175.0 mm, Y = 42.0 mm, Z = 20.0 mm`), providing:
        * **CH2 (`+24V DC @ 1.4A` rated / `2.0A` peak)**: Powers the McMaster `6627T91` NEMA 17
          stepper motor (`~0.38A` continuous / `0.50A` peak at `24V`) via the `A4988`/`TMC2209` driver.
        * **CH1 (`+5V DC @ 4.0A` rated / `6.0A` peak, adjustable `4.75..5.5V`)**: Powers all 4 or 5
          Wyze Cam v2 cameras (`1.60–2.00A` continuous) + `ESP32-WROOM-32` / `Raspberry Pi Pico W`
          (`0.20A`) directly from a dedicated 5V switching rail — **zero external buck converters needed**
          (while retaining floor standoffs if the builder prefers a 24V brick + 2x buck modules).
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

# Support running directly or as package
sys.path.insert(0, str(Path(__file__).resolve().parent))

from cadgen import build123d as bd
from cadgen import step

from arc_lower import build_arc_lower
from arc_upper import build_arc_upper
from camera_boom_bracket import COLUMN_CENTER_X, build_camera_boom_bracket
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

# Constant-radius photogrammetry arc parameters (from arc_lower.py / arc_upper.py)
ARC_CRADLE_RADIUS_MM = ARC_RADIUS  # 240.0 mm
ARC_LENS_OFFSET_MM = 42.0          # Lens front is at +42.0 mm from cradle pivot (-18 + 60)
ARC_LENS_RADIUS_MM = ARC_CRADLE_RADIUS_MM - ARC_LENS_OFFSET_MM  # 198.00 mm
CAMERA_ELEVATIONS_DEG = tuple(list(CAMERA_ANGLES_LOWER) + list(CAMERA_ANGLES_UPPER))

# Single-Column Fixed Gantry Geometry (compatibility constants for check scripts)
ARCH_BASE_X = COLUMN_CENTER_X      # 270.0 mm (single vertical 1-ft 2020 column)
ARCH_PLANE_Y = -52.05              # Midplane of arc_lower / arc_upper (Y = -64.05..-40.05 mm)
MAST_X = COLUMN_CENTER_X
HINGE_PIN_X = COLUMN_CENTER_X
HINGE_PIN_Z = SCAN_TARGET_Z
BOOM_TILT_DEG = 0.0

BRIDGE_STATIONS_MM: tuple[tuple[float, float, str], ...] = (
    # (z_world_mm, x_reach_mm, station_type)
    (56.374, -49.5, "foot"),   # Bridge 1: Locks lower arc foot at Z = 56.374 mm directly to column
    (155.00, -29.5, "mid"),    # Bridge 2: Locks mid-arc web at Z = 155.00 mm (below Cam 1) to column
    (277.90, -68.6, "splice"), # Bridge 3: Locks 32.0 deg lap-splice joint (Z = 277.90 mm) to column
)


def compute_camera_stations() -> list[dict[str, float | int]]:
    """Returns the 5 precision-indexed camera stations along the constant-radius R=240.0 mm
    printed circular arc (`arc_lower` + `arc_upper`), where every camera has an exact
    working distance `R_lens = 198.00 mm` (`0.00 mm` spread).
    """
    stations: list[dict[str, float | int]] = []
    for idx, deg in enumerate(CAMERA_ELEVATIONS_DEG, start=1):
        rad = math.radians(deg)
        wx = ARC_CRADLE_RADIUS_MM * math.cos(rad)
        wz = SCAN_TARGET_Z + ARC_CRADLE_RADIUS_MM * math.sin(rad)
        stations.append(
            {
                "idx": idx,
                "seg_idx": 1 if deg <= 32.0 else 2,
                "seg_angle_deg": deg,
                "elev_deg": deg,
                "s_mm": ARC_CRADLE_RADIUS_MM * rad,
                "wx": wx,
                "wz": wz,
                "r_cradle": ARC_CRADLE_RADIUS_MM,
                "r_lens": ARC_LENS_RADIUS_MM,
            }
        )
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
    """Builds the internal electronics inside `electronics_bay` (at world `(175.0, 42.0, 20.0)`):
      - 1x Mean Well `RD-50B` Dual-Output (`+24V @ 1.4A` + `+5V @ 4.0A`) Enclosed AC/DC PSU
        (`99.0 x 36.0 x 97.0 mm` Case `905B` mounted on its side in the PSU bay)
      - 1x `ESP32-WROOM-32` / `Pi Pico W` Controller Board (`52.0 x 14.0 mm`) + exact `esp32_wroom_32.step`
      - 1x `A4988` / `TMC2209` Stepper Motor Driver Carrier (`20.3 x 15.5 x 8.0 mm`)
    """
    mods: list[bd.Shape] = []
    # Mean Well RD-50B Dual-Rail PSU (99.0 x 36.0 x 97.0 mm on its 99x36mm side) resting on Z=27.0mm standoffs
    rd50b = bd.Pos(175.0, 42.0 + 20.0, 27.1 + 18.0) * bd.Box(99.0, 36.0, 36.0)
    rd50b.label = "psu_meanwell_rd50b_24v_5v"
    rd50b.color = bd.Color(0.72, 0.74, 0.77)
    mods.append(rd50b)

    # MCU Carrier PCB + exact ESP32-WROOM-32 module on the Spine Control Deck (Y_local = -22.0)
    mcu_pcb = bd.Pos(175.0 - 15.0, 42.0 - 22.0, 27.2 + 1.0) * bd.Box(52.0, 14.0, 2.0)
    mcu_pcb.label = "mcu_carrier_pcb"
    mcu_pcb.color = bd.Color(0.12, 0.45, 0.22)
    mods.append(mcu_pcb)

    esp32_mod = _vendor("esp32_wroom_32.step").moved(
        bd.Pos(175.0 - 15.0, 42.0 - 22.0, 29.3) * bd.Rot(0, 0, 90)
    )
    esp32_mod.label = "esp32_wroom_32_module"
    esp32_mod.color = bd.Color(0.78, 0.80, 0.82)
    mods.append(esp32_mod)

    # A4988 / TMC2209 Stepper Driver Carrier next to MCU on the Spine Control Deck
    drv = bd.Pos(175.0 + 28.0, 42.0 - 22.0, 27.2 + 4.0) * bd.Box(20.3, 15.5, 8.0)
    drv.label = "stepper_driver_a4988"
    drv.color = bd.Color(0.65, 0.16, 0.16)
    mods.append(drv)
    return mods


def build_turntable_v2(
    boom_tilt_deg: float = BOOM_TILT_DEG,
    include_fov_cones: bool = False,
) -> bd.Shape:
    _ = boom_tilt_deg
    lower_proto = build_arc_lower()
    upper_proto = build_arc_upper()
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
    gusset_body = _vendor("mcmaster_5537T498_gusset_bracket.step").solids()[0]
    tee_plate_body = _vendor("mcmaster_5537T282_tee_bracket_20mm.step").solids()[0]
    end_cap = _vendor("mcmaster_5537T14_end_cap.step")

    # McMaster 5537T851 Snap-Close 2020 Cable Holder (with twist-in T-slot barb trimmed at rail face)
    ch_step = _vendor("mcmaster_5537T851_cable_holder_20mm.step")
    ch_proto = ch_step - (bd.Pos(0, -15.0, 0) * bd.Box(30.0, 10.0, 50.0))

    # Exact McMaster-Carr Fasteners & T-Nuts
    shcs_m3x8 = _vendor("mcmaster_91292A112_shcs_m3x8.step")
    shcs_m5x12 = _vendor("mcmaster_91292A125_shcs_m5x12.step")
    washer_m3 = _vendor("mcmaster_93475A210_washer_m3.step")
    washer_m5 = _vendor("mcmaster_93475A240_washer_m5.step")
    hex_nut_m3 = _vendor("mcmaster_91828A211_hex_nut_m3.step")

    tnut_m3_body = _vendor("mcmaster_5278N42_tnut_m3_20mm.step").solids()[1]
    t3_bb = tnut_m3_body.bounding_box()
    tnut_m3 = tnut_m3_body.moved(
        bd.Location((-t3_bb.center().X, -t3_bb.center().Y, -t3_bb.center().Z))
    )

    tnut_m5_body = _vendor("mcmaster_5278N44_tnut_m5_20mm.step").solids()[1]
    t5_bb = tnut_m5_body.bounding_box()
    tnut_m5 = tnut_m5_body.moved(
        bd.Location((-t5_bb.center().X, -t5_bb.center().Y, -t5_bb.center().Z))
    )

    # 1. Rigid 2020 Aluminum T-Base Frame & Single Vertical Column (3x McMaster 5537T228 1-ft rails):
    #   1a. Front Cross-Rail (1 ft / 304.8 mm) along Y at X = -34.8 mm, Z = 10.0 mm (Y = -152.4..+152.4 mm)
    rail_cross = rail_1ft.moved(bd.Pos(-34.8, 0.0, 10.0) * bd.Rot(90, 0, 0))
    rail_cross.label = "rail_20mm_1ft_front_cross"

    #   1b. Central Base Spine (1 ft / 304.8 mm) along X at Y = 0.0 mm, Z = 10.0 mm (X = -24.8..+280.0 mm)
    rail_spine = rail_1ft.moved(bd.Pos(127.6, 0.0, 10.0) * bd.Rot(0, 90, 0))
    rail_spine.label = "rail_20mm_1ft_spine"

    #   1c. Single Vertical Arc Column (1 ft / 304.8 mm) along Z at X = 270.0 mm, Y = 0.0 mm (Z = 20.0..324.8 mm)
    rail_column = rail_1ft.moved(bd.Pos(COLUMN_CENTER_X, 0.0, 172.4))
    rail_column.label = "rail_20mm_1ft_column"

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

    gusset_col_front = gusset_body.moved(
        bd.Pos(COLUMN_CENTER_X - 20.0, 0.0, 30.0) * bd.Rot(0, 0, 90)
    )
    gusset_col_front.label = "gusset_corner_col_front"

    #   1f. 4x McMaster 5537T14 End Caps on all 4 exposed rail ends:
    cap_cross_left = end_cap.moved(
        bd.Pos(-34.8, -152.4, 10.0) * bd.Rot(90, 0, 0)
    )
    cap_cross_left.label = "end_cap_cross_left"

    cap_cross_right = end_cap.moved(
        bd.Pos(-34.8, 152.4, 10.0) * bd.Rot(-90, 0, 0)
    )
    cap_cross_right.label = "end_cap_cross_right"

    cap_spine_rear = end_cap.moved(
        bd.Pos(280.0, 0.0, 10.0) * bd.Rot(0, 90, 0)
    )
    cap_spine_rear.label = "end_cap_spine_rear"

    cap_column_top = end_cap.moved(bd.Pos(COLUMN_CENTER_X, 0.0, 324.8))
    cap_column_top.label = "end_cap_column_top"

    #   1g. 2x McMaster 5537T851 Snap-Close 2020 Cable Holders on the rear (+X = 280.0 mm) face of the Vertical Column
    ch_col_low = (
        bd.Pos(COLUMN_CENTER_X + 20.0, 0.0, 110.0) * bd.Rot(90, 0, 0) * bd.Rot(0, 0, -90)
    ) * ch_proto
    ch_col_low.label = "cable_holder_5537T851_1"
    ch_col_low.color = bd.Color(0.18, 0.19, 0.21)

    ch_col_high = (
        bd.Pos(COLUMN_CENTER_X + 20.0, 0.0, 230.0) * bd.Rot(90, 0, 0) * bd.Rot(0, 0, -90)
    ) * ch_proto
    ch_col_high.label = "cable_holder_5537T851_2"
    ch_col_high.color = bd.Color(0.18, 0.19, 0.21)

    # 2. Constant-Radius Circular Camera Arc (`arc_lower` + `arc_upper`, R = 240.0 mm)
    # Placed at Y_world = [-64.05, -40.05] so its +Y face at Y = -40.05 mates flush against both:
    #   - the 3x `camera_boom_bracket` column-to-arc bridges (at Y = [-40.00, -10.05]), and
    #   - the 5x `wyze_v2_cradle` mounting ears (at Y = [-40.00, -28.00])
    lower_loc = (
        bd.Pos(ARC_CRADLE_RADIUS_MM, -40.05, SCAN_TARGET_Z)
        * bd.Rot(90.0, 0.0, 0.0)
        * bd.Rot(0.0, 0.0, 85.0)
    )
    arc_lower_placed = lower_proto.moved(lower_loc)
    arc_lower_placed.label = "arc_lower"
    arc_lower_placed.color = bd.Color(0.20, 0.23, 0.27)

    upper_loc = (
        bd.Pos(0.0, -40.05, SCAN_TARGET_Z)
        * bd.Rot(0.0, -30.0, 0.0)
        * bd.Pos(ARC_CRADLE_RADIUS_MM, 0.0, 0.0)
        * bd.Rot(90.0, 0.0, 0.0)
    )
    arc_upper_placed = upper_proto.moved(upper_loc)
    arc_upper_placed.label = "arc_upper"
    arc_upper_placed.color = bd.Color(0.24, 0.27, 0.32)

    # 3. Turntable Gantry Saddle Housing: sits directly on the 2020 T-Base Frame at Z = 20.0..90.0 mm
    base = base_proto.moved(bd.Location((0.0, 0.0, PLATE_BOTTOM_Z)))
    base.label = "turntable_base"
    base.color = bd.Color(0.25, 0.27, 0.30)

    # 4. Self-Contained Dual-Rail Mean Well RD-50B Power & Control Bay (`electronics_bay`) on Spine at X = 175.0, Y = 42.0, Z = 20.0 mm
    elec_bay = elec_bay_proto.moved(bd.Location((175.0, 42.0, RAIL_TOP_Z)))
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
        rail_column,
        tee_plate,
        gusset_t_left,
        gusset_t_right,
        gusset_col_front,
        cap_cross_left,
        cap_cross_right,
        cap_spine_rear,
        cap_column_top,
        ch_col_low,
        ch_col_high,
        arc_lower_placed,
        arc_upper_placed,
        base,
        elec_bay,
        *_reference_power_and_control_modules(),
        motor_placed,
        bearing_placed,
        collar_placed,
        platter_placed,
    ]

    # 9. Turntable Base + Electronics Bay Frame Fasteners:
    #    6x McMaster 91292A125 M5x12 SHCS + 6x McMaster 93475A240 M5 washers + 6x McMaster 5278N44 M5 T-nuts
    all_m5_frame_mounts = list(FRAME_MOUNT_POINTS) + [(145.0, 0.0), (205.0, 0.0)]
    for idx, (fx, fy) in enumerate(all_m5_frame_mounts, start=1):
        w_m5 = washer_m5.moved(bd.Pos(fx, fy, 26.55))
        w_m5.label = f"washer_m5_frame_{idx}"
        children.append(w_m5)

        s_m5 = shcs_m5x12.moved(bd.Pos(fx, fy, 26.55 + 3.55))
        s_m5.label = f"shcs_m5x12_frame_{idx}"
        children.append(s_m5)

    for idx, (tx, ty, rot_z) in enumerate(
        [
            (-34.8, -52.0, 90.0),
            (-34.8, 52.0, 90.0),
            (38.0, 0.0, 0.0),
            (58.0, 0.0, 0.0),
            (145.0, 0.0, 0.0),
            (205.0, 0.0, 0.0),
        ],
        start=1,
    ):
        tn5 = tnut_m5.moved(bd.Pos(tx, ty, 16.0) * bd.Rot(0, 0, rot_z))
        tn5.label = f"tnut_m5_5278N44_{idx}"
        children.append(tn5)

    # 10. Bearing Outer-Ring Mount Fasteners:
    #     4x McMaster 91292A112 M3x8 SHCS + 4x McMaster 93475A210 M3 washers at R = 46.02 mm
    for idx, (bx, by) in enumerate(
        [(46.02, 0.0), (-46.02, 0.0), (0.0, 46.02), (0.0, -46.02)], start=1
    ):
        w_b = washer_m3.moved(bd.Pos(bx, by, 89.25))
        w_b.label = f"washer_m3_bearing_{idx}"
        children.append(w_b)

        s_b = shcs_m3x8.moved(bd.Pos(bx, by, 89.25 + 2.80))
        s_b.label = f"shcs_m3x8_bearing_{idx}"
        children.append(s_b)

    # 11. Platter split-hub M3 hex nut (McMaster 91828A211) on the rear of the pinch clamp boss
    nut_hub = hex_nut_m3.moved(
        bd.Pos(18.0, -39.0, BEARING_TOP_Z + 5.0) * bd.Rot(90, 0, 0)
    )
    nut_hub.label = "hex_nut_m3_91828A211_hub"
    children.append(nut_hub)

    # 12. 3x Column-to-Arc Structural Bridge Clamps (`camera_boom_bracket`) + 6x McMaster 5278N42 M3 T-nuts
    for b_idx, (z_sta, _x_reach, sta_type) in enumerate(BRIDGE_STATIONS_MM, start=1):
        brk = build_camera_boom_bracket(station_type=sta_type)
        brk_loc = bd.Pos(COLUMN_CENTER_X, -40.00, z_sta) * bd.Rot(-90, 0, 0)
        brk_inst = brk.moved(brk_loc)
        brk_inst.label = f"camera_boom_bracket_{b_idx}_{sta_type}"
        children.append(brk_inst)

        # 2x McMaster 5278N42 M3 drop-in T-nuts inside the vertical column's -Y T-slot (Y = -6.0 mm, X = 270.0 mm)
        for tidx, dz_t in enumerate((-12.0, 12.0), start=1):
            tn3 = tnut_m3.moved(
                bd.Pos(COLUMN_CENTER_X, -6.0, z_sta + dz_t)
                * bd.Rot(90, 0, 0)
                * bd.Rot(0, 0, 90)
            )
            tn3.label = f"tnut_m3_5278N42_{b_idx}_{tidx}"
            children.append(tn3)

    # 13. 5x Fixed Camera Stations (10, 25, 40, 55, 70 deg) bolted directly to `arc_lower` and `arc_upper`
    #     (R_cradle = 240.00 mm, R_lens = 198.00 mm, centered at Y = 0.0 mm; supports 4 or 5 cameras)
    cam_proto = _reference_wyze_v2_cube()

    for st in compute_camera_stations():
        idx = int(st["idx"])
        nom_elev_deg = float(st["elev_deg"])
        nom_cam_x = float(st["wx"])
        nom_cam_z = float(st["wz"])

        aim_loc = (
            bd.Pos(nom_cam_x, 0.0, nom_cam_z)
            * bd.Rot(0.0, -(90.0 + nom_elev_deg), 0.0)
            * bd.Rot(0.0, 0.0, 90.0)
            * bd.Pos(0.0, 0.0, -18.0)
        )

        c_inst = cradle_proto.moved(aim_loc)
        c_inst.label = f"wyze_v2_cradle_{idx}_{int(round(nom_elev_deg))}deg"
        children.append(c_inst)

        cam_inst = cam_proto.moved(aim_loc)
        cam_inst.label = f"ref_wyze_v2_cam_{idx}"
        children.append(cam_inst)

        ring_inst = ring_proto.moved(aim_loc * bd.Pos(0.0, 0.0, 60.0))
        ring_inst.label = f"m12_focus_ring_{idx}"
        children.append(ring_inst)

        if include_fov_cones:
            fov_len = ARC_LENS_RADIUS_MM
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

    assy = bd.Compound(children=children, label="turntable_v2_printed_arc")
    return assy


@step(out="../STEP/turntable_v2_printed_arc.step")
def turntable_v2_printed_arc():
    return build_turntable_v2()


if __name__ == "__main__":
    turntable_v2_printed_arc()
