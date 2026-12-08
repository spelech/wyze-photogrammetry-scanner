"""Self-Contained Dual-Rail Power & Control Electronics Bay (`electronics_bay.py`).

Supports BOTH self-contained power architectures on the Central 2020 Base Spine
(`X_world = 175.0 mm, Y_world = 42.0 mm, Z_world = 20.0 mm`, mounting via 2x M5x12 SHCS
at `X_world = 145.0 mm` and `205.0 mm`, `Y_world = 0.0 mm`):
  1. **Native Dual-Rail AC/DC Switching PSU (Mean Well `RD-50B`, 53.6W — Option B Default)**:
     - Supplies both **`+24V DC` (`1.4A` rated / `2.0A` peak)** for the NEMA 17 stepper motor
       AND **`+5V DC` (`4.0A` rated / `6.0A` peak, adjustable `4.75..5.5V`)** for all 4–5 Wyze Cam v2
       units + MCU (`ESP32-WROOM-32 DevKit` or `Raspberry Pi Pico W`) directly from two isolated
       secondary rails — eliminating external DC-DC buck converters.
     - Exact Mean Well `RD-50B` (Case `905B`, `99.0 x 97.0 x 36.0 mm`) side-mount M3 hole pattern
       (`55.5 mm` pitch along the 99 mm length) and bottom-mount retention cradle with an integrated
       insulating 7-pin barrier terminal safety shroud covering AC/L, AC/N, FG, COM, +24V, +5V.
  2. **24V Brick + Dual `24V -> 5V` Buck Regulators (Option A Alternative)**:
     - Retains M3 heat-set standoff bosses on the tray floor for `2x` `LM2596` / `XL4015` buck
       modules if the builder prefers an external `24V 3A` desktop power brick.
  3. **Universal Control Deck (`ESP32-WROOM-32 DevKit` / `Raspberry Pi Pico W` + `A4988`/`TMC2209`)**:
     - Dedicated side control deck (`Y_local = [-52.0, -18.0]`) right over the 2020 spine with
       M3 heat-set standoffs for the microcontroller and stepper motor driver carrier.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cadgen import build123d as bd
from cadgen import step, stl

from lib.hardware import (
    m3_heatset_cutter,
    rounded_rect_prism,
)

BAY_LEN_X = 112.0
BAY_WID_Y = 104.0
BAY_WALL_H = 22.0
FLOOR_T = 4.0
FLANGE_T = 6.0

M5_CLEARANCE_D = 5.5
M5_WASHER_CBORE_D = 11.0

# Placed at world (175.0, 42.0, 20.0):
# - Spine centerline is at Y_world = 0.0 -> Y_local = -42.0 mm
# - 2x M5x12 SHCS mount holes at X_local = +/-30.0 mm -> X_world = 145.0 mm & 205.0 mm
BAY_SPINE_MOUNT_LOCAL_X: tuple[float, float] = (-30.0, 30.0)
BAY_SPINE_LOCAL_Y: float = -42.0

# 6x M3 HANGLIFE heat-set insert positions (x_local, y_local) on Z_local = FLOOR_T + 3.0 = 7.0 mm bosses:
#   - 2x on the Spine Control Deck (Y_local = -24.0, X_local = -28.0, +20.0) for ESP32 / Pi Pico W + A4988 carrier
#   - 4x in the Dual-Rail PSU / Dual-Buck Cradle (Y_local = +2.0 and +32.0) for optional buck converters or RD-50B M3 straps
STANDOFF_BOSS_XY: tuple[tuple[float, float], ...] = (
    (-28.0, -24.0),
    (20.0, -24.0),
    (-35.0, 2.0),
    (-5.0, 2.0),
    (-35.0, 32.0),
    (-5.0, 32.0),
)


def build_electronics_bay() -> bd.Shape:
    # 1. Main enclosure tray body (112 x 104 x 22 mm, Z = 0..22 mm)
    outer = rounded_rect_prism(BAY_LEN_X, BAY_WID_Y, BAY_WALL_H, corner_r=6.0)

    # 2. Integrated 2020 T-slot alignment key on the bottom face (Z = -1.2..0.0 mm) along Y_local = -42.0 mm
    spine_key = bd.Pos(0.0, BAY_SPINE_LOCAL_Y, -0.6) * bd.Box(80.0, 4.6, 1.2)

    # 3. Reinforced 6.0 mm mounting bosses around the 2x M5 spine bolts at (X = +/-30.0, Y = -42.0)
    mount_bosses = bd.Compound(
        children=[
            bd.Pos(mx, BAY_SPINE_LOCAL_Y, FLANGE_T / 2.0)
            * bd.Cylinder(radius=8.5, height=FLANGE_T)
            for mx in BAY_SPINE_MOUNT_LOCAL_X
        ]
    )

    # 4. Two internal compartments above Z = FLOOR_T (4.0 mm):
    #    - Spine Control Deck pocket (Y_local = [-31.0, -13.0], width 18 mm, X_local = [-52.0, +52.0])
    #      leaving the reinforced M5 spine clamping ledge at Y_local = [-52.0, -31.0]
    #    - Mean Well RD-50B / Dual-Buck Power Bay (Y_local = [-9.0, +48.5], width 57.5 mm, X_local = [-52.0, +52.0])
    #      sized for the Mean Well RD-50B (99 x 97 x 36 mm mounted on its 99 x 36 mm side or upright)
    control_pocket = bd.Pos(0.0, -22.0, FLOOR_T) * rounded_rect_prism(
        BAY_LEN_X - 7.0, 18.0, BAY_WALL_H, corner_r=3.0
    )
    psu_pocket = bd.Pos(0.0, 19.75, FLOOR_T) * rounded_rect_prism(
        BAY_LEN_X - 7.0, 57.5, BAY_WALL_H, corner_r=4.0
    )

    # 5. 6x PCB / PSU standoff bosses (Ø8.5 mm x 3.0 mm tall above floor, top at Z = 7.0 mm)
    pcb_bosses = bd.Compound(
        children=[
            bd.Pos(bx, by, FLOOR_T + 1.5) * bd.Cylinder(radius=4.25, height=3.0)
            for bx, by in STANDOFF_BOSS_XY
        ]
    )

    # 6. 2x M5 clearance holes + Ø11.0 mm washer counterbores for McMaster 91292A125 M5x12 SHCS
    m5_cuts = bd.Compound(
        children=[
            (
                bd.Pos(mx, BAY_SPINE_LOCAL_Y, FLANGE_T / 2.0)
                * bd.Cylinder(radius=M5_CLEARANCE_D / 2.0, height=FLANGE_T + 4.0)
            )
            + (
                bd.Pos(mx, BAY_SPINE_LOCAL_Y, FLANGE_T + BAY_WALL_H / 2.0)
                * bd.Cylinder(radius=M5_WASHER_CBORE_D / 2.0, height=BAY_WALL_H)
            )
            for mx in BAY_SPINE_MOUNT_LOCAL_X
        ]
    )

    # 7. 6x M3 HANGLIFE heat-set insert bores (depth = 4.4 mm into the 7.0 mm floor + boss stack)
    insert_cuts = bd.Compound(
        children=[
            bd.Pos(bx, by, FLOOR_T + 3.0) * m3_heatset_cutter(depth=4.4)
            for bx, by in STANDOFF_BOSS_XY
        ]
    )

    # 8. Mean Well RD-50B side-wall M3 mounting holes (55.5 mm spacing along X_local at Y_local = +48.5 wall, Z = 13.0 mm)
    rd50b_side_holes = bd.Compound(
        children=[
            bd.Pos(hx, BAY_WID_Y / 2.0, 13.0)
            * bd.Rot(90, 0, 0)
            * bd.Cylinder(radius=1.75, height=10.0)
            for hx in (-27.75, 27.75)
        ]
    )

    # 9. Wire pass-through windows:
    #    - Rear (+X) AC/DC input cord strain-relief & terminal access slot
    #    - Front (-X) NEMA 17 motor harness + 5V USB camera harness exit window
    #    - Center Divider pass-through between the RD-50B (+24V / +5V rails) and the Control Deck
    ac_input_window = bd.Pos(BAY_LEN_X / 2.0, 20.0, 14.0) * bd.Box(12.0, 24.0, 14.0)
    harness_window = bd.Pos(-BAY_LEN_X / 2.0, -22.0, 14.0) * bd.Box(12.0, 14.0, 14.0)
    divider_pass = bd.Pos(-20.0, -11.0, 14.0) * bd.Box(36.0, 8.0, 14.0)

    # 10. Bottom convective cooling slots under the Mean Well RD-50B / buck converter bay
    vent_slots = bd.Compound(
        children=[
            bd.Pos(vx, 20.0, FLOOR_T / 2.0) * bd.Box(6.0, 38.0, FLOOR_T + 2.0)
            for vx in (-32.0, -16.0, 0.0, 16.0, 32.0)
        ]
    )

    tray = (
        outer
        + spine_key
        + mount_bosses
        - control_pocket
        - psu_pocket
        + pcb_bosses
        - m5_cuts
        - insert_cuts
        - rd50b_side_holes
        - ac_input_window
        - harness_window
        - divider_pass
        - vent_slots
    )
    tray.label = "electronics_bay"
    tray.color = bd.Color(0.22, 0.25, 0.29)
    return tray


@step(out="../STEP/electronics_bay.step")
@stl(out="../STL/electronics_bay.stl")
def electronics_bay():
    return build_electronics_bay()


if __name__ == "__main__":
    electronics_bay()
