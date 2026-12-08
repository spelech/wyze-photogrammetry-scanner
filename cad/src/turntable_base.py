"""Integrated Turntable Gantry Saddle Housing (`turntable_base.py`).

Engineered to exact McMaster-Carr geometry and materials so the turntable is rigidly
framed into the 2020 aluminum gantry base (eliminating floating plastic table legs):
  - Full-width box-section saddle housing (140 x 140 x 70 mm) whose bottom flange sits
    directly on the 2020 Aluminum Base Frame at Z_world = 20.0 mm
  - Locks into BOTH the Front Cross-Rail (`5537T228` at X = -50.0 mm, Y = +/-52.0 mm)
    AND the Central Base Spine (`5537T228` at X = +38.0 mm and +58.0 mm, Y = 0.0 mm)
    using 4x McMaster 91292A125 M5x12 socket head cap screws, 4x McMaster 93475A240
    M5 flat washers, and 4x McMaster 5278N44 M5 drop-in T-nuts
  - Integrated 4.8 x 1.2 mm T-slot alignment keys on the bottom mounting face (Z_local = -60.0 mm)
    that register directly into both perpendicular 2020 base rails
  - Ventilated NEMA 17 motor enclosure with rear JST-XH connector window (+Y) and side cooling windows
  - Precise Ø23.0 mm central clearance bore for the NEMA 17 Ø21.97 mm x 2.03 mm pilot boss
  - 4x M3 motor face-mount holes at 31.0 mm square pattern with Ø6.5 mm x 3.5 mm counterbores
    in the bearing pocket floor so McMaster 91292A112 M3x8 SHCS sit flush under the bearing
  - 104.0 x 104.0 x 3.0 mm square locating pocket for the McMaster 6031K16 4" outer bearing plate
  - 4x M3 heat-set insert holes (HANGLIFE 5.0x4.0 mm profile) at R = 46.02 mm on primary axes
"""
from __future__ import annotations

import sys
from pathlib import Path

# Support running directly or as package
sys.path.insert(0, str(Path(__file__).resolve().parent))

from cadgen import build123d as bd
from cadgen import step, stl
from lib.hardware import (
    M3_CLEARANCE_D,
    M3_HEAD_CBORE_D,
    m3_heatset_cutter,
    rounded_rect_prism,
)

PLATE_X = 140.0
PLATE_Y = 140.0
PLATE_T = 10.0
HOUSING_DROP_H = 60.0  # From Z=0 down to Z=-60.0 (rests flush on 2020 rail tops at Z_world=20.0)
BASE_FLANGE_T = 6.0    # Bottom flange from Z=-60.0 to Z=-54.0

BEARING_RECESS_W = 104.0
BEARING_RECESS_D = 3.0
BEARING_SCREW_R = 46.02

MOTOR_SPACING = 31.0
MOTOR_HOLE_D = M3_CLEARANCE_D  # 3.4 mm
PILOT_BORE_D = 23.0            # clears 21.97 mm NEMA 17 pilot boss

M5_CLEARANCE_D = 5.5
M5_WASHER_CBORE_D = 11.0       # clears McMaster 93475A240 M5 washer (10.0 mm OD) and 91292A125 head (8.5 mm OD)

# 4x M5 T-slot frame mounting coordinates in (X, Y)
FRAME_MOUNT_POINTS: tuple[tuple[float, float], ...] = (
    (-34.8, -52.0),  # Front Cross-Rail -Y wing
    (-34.8, 52.0),   # Front Cross-Rail +Y wing
    (38.0, 0.0),     # Central Base Spine proximal
    (58.0, 0.0),     # Central Base Spine distal
)


def build_turntable_base() -> bd.Shape:
    # 1. Top bearing & motor mounting deck: Z from 0.0 to +10.0 mm (140 x 140 x 10 mm rounded square)
    top_plate = rounded_rect_prism(PLATE_X, PLATE_Y, PLATE_T, corner_r=10.0)

    # 2. Rigid box-section housing skirt dropping from Z=0.0 down to Z=-60.0 mm (Z_world = 80.0 down to 20.0)
    # Spanning X = [-66.0, +68.0] (134 mm), Y = [-66.0, +66.0] (132 mm)
    outer_skirt = bd.Pos(1.0, 0.0, -HOUSING_DROP_H) * rounded_rect_prism(
        134.0, 132.0, HOUSING_DROP_H, corner_r=10.0
    )

    # 3. Integrated 2020 T-slot alignment keys on the bottom face (Z = -60.0 mm, projecting 1.2 mm into the 5 mm T-slots):
    #   - Front cross-rail keys at X = -34.8 mm, Y = +/-52.0 mm (aligned along Y)
    #   - Central spine key at X = +48.0 mm, Y = 0.0 mm (aligned along X)
    key_cross_neg = bd.Pos(-34.8, -52.0, -HOUSING_DROP_H - 0.6) * bd.Box(4.6, 20.0, 1.2)
    key_cross_pos = bd.Pos(-34.8, 52.0, -HOUSING_DROP_H - 0.6) * bd.Box(4.6, 20.0, 1.2)
    key_spine = bd.Pos(48.0, 0.0, -HOUSING_DROP_H - 0.6) * bd.Box(30.0, 4.6, 1.2)

    body = top_plate + outer_skirt + key_cross_neg + key_cross_pos + key_spine

    # 4. Internal motor cavity (X = [-32.0, +26.0], Y = [-34.0, +34.0], Z = [-61.0, 0.0])
    # Clears the NEMA 17 motor body (42.4 x 43.16 x 48.0 mm) with generous airflow
    motor_cavity = bd.Pos(-3.0, 0.0, -HOUSING_DROP_H - 1.0) * rounded_rect_prism(
        58.0, 68.0, HOUSING_DROP_H + 1.0, corner_r=6.0
    )

    # 5. Side weight-reduction & tool-access pockets above the 6 mm bottom rail-clamping flange (Z = -54.0 to -6.0 mm)
    # Leaves a 6.0 mm solid bottom flange at Z = [-60.0, -54.0] where the 4x M5 screws + washers clamp to the 2020 rails!
    front_access_arch = bd.Pos(-48.0, 0.0, -29.0) * bd.Box(44.0, 140.0, 50.0)
    rear_spine_access = bd.Pos(48.0, 0.0, -29.0) * bd.Box(44.0, 26.0, 50.0)
    rear_left_pocket = bd.Pos(48.0, -44.0, -30.0) * bd.Box(44.0, 38.0, 62.0)
    rear_right_pocket = bd.Pos(48.0, 44.0, -30.0) * bd.Box(44.0, 38.0, 62.0)
    motor_cable_window = bd.Pos(-3.0, 35.0, -30.0) * bd.Box(28.0, 70.0, 36.0)

    # 6. 4x M5 clearance holes (Ø5.5 mm) through the 6.0 mm bottom flange (Z = -60.0 to -54.0 mm)
    # plus Ø11.0 mm counterbore chimneys above Z = -54.0 mm for the M5 washer + socket head cap screw!
    frame_mount_cutters = bd.Compound(
        children=[
            (
                bd.Pos(fx, fy, -HOUSING_DROP_H + BASE_FLANGE_T / 2.0)
                * bd.Cylinder(radius=M5_CLEARANCE_D / 2.0, height=BASE_FLANGE_T + 4.0)
            )
            + (
                bd.Pos(fx, fy, (-HOUSING_DROP_H + BASE_FLANGE_T + PLATE_T) / 2.0)
                * bd.Cylinder(
                    radius=M5_WASHER_CBORE_D / 2.0,
                    height=HOUSING_DROP_H - BASE_FLANGE_T + PLATE_T + 2.0,
                )
            )
            for fx, fy in FRAME_MOUNT_POINTS
        ]
    )

    # 7. Bearing locating pocket from top (Z = PLATE_T down by BEARING_RECESS_D)
    bearing_pocket = bd.Pos(
        0, 0, PLATE_T - BEARING_RECESS_D / 2.0
    ) * bd.Box(BEARING_RECESS_W, BEARING_RECESS_W, BEARING_RECESS_D + 0.1)

    # 8. Central pilot bore through the plate for motor pilot boss & shaft clearance
    pilot_hole = bd.Pos(0, 0, PLATE_T / 2.0) * bd.Cylinder(
        radius=PILOT_BORE_D / 2.0, height=PLATE_T + 2.0
    )

    # 9. Motor M3 mounting holes: 31 mm spacing, counterbored from bearing pocket floor
    pocket_floor_z = PLATE_T - BEARING_RECESS_D
    motor_holes = bd.Compound(
        children=[
            (
                bd.Pos(x, y, PLATE_T / 2.0)
                * bd.Cylinder(radius=MOTOR_HOLE_D / 2.0, height=PLATE_T + 2.0)
            )
            + (
                bd.Pos(x, y, pocket_floor_z - 1.75)
                * bd.Cylinder(radius=M3_HEAD_CBORE_D / 2.0, height=3.6)
            )
            for x in (-MOTOR_SPACING / 2.0, MOTOR_SPACING / 2.0)
            for y in (-MOTOR_SPACING / 2.0, MOTOR_SPACING / 2.0)
        ]
    )

    # 10. 4x Bearing mounting holes at R=46.02 mm on primary axes with heat-set inserts + M3 screw clearance
    bearing_mounts = bd.Compound(
        children=[
            bd.Pos(x, y, pocket_floor_z) * m3_heatset_cutter(depth=4.4)
            + bd.Pos(x, y, pocket_floor_z / 2.0)
            * bd.Cylinder(radius=M3_CLEARANCE_D / 2.0, height=pocket_floor_z + 1.0)
            for x, y in [
                (BEARING_SCREW_R, 0.0),
                (-BEARING_SCREW_R, 0.0),
                (0.0, BEARING_SCREW_R),
                (0.0, -BEARING_SCREW_R),\
            ]
        ]
    )

    result = (
        body
        - motor_cavity
        - front_access_arch
        - rear_spine_access
        - rear_left_pocket
        - rear_right_pocket
        - motor_cable_window
        - frame_mount_cutters
        - bearing_pocket
        - pilot_hole
        - motor_holes
        - bearing_mounts
    )
    result.label = "turntable_base"
    result.color = bd.Color(0.25, 0.27, 0.30)
    return result


@step(out="../STEP/turntable_base.step")
@stl(out="../STL/turntable_base.stl")
def turntable_base():
    return build_turntable_base()


if __name__ == "__main__":
    turntable_base()
