"""Part 10: Fixed-Angle 2020 Aluminum Arch Knuckle & Base Riser Gusset (`arch_knuckle.py`).

Replaces the `3x` `$23.49` McMaster `5537T82` Locking L-Handle Pivot Joints on the
3-segment McMaster `5537T011` 2020 aluminum camera arch with compact, rock-solid
3D-printed PETG gusset plates (`~6-9g` each, `<25 min` print time on Prusa MK3.5S)
so the camera arch is built from real 2020 aluminum extrusion with **minimal 3D printing**
and **zero expensive pivot joints or rotation mounts**:
  - `joint_type="base"` (`0 deg` Base Riser on Rear Arch Crossbar at `X = 245.0, Z = 55.0 mm`):
    Bolts to the top T-slot (`Z = 40.0 mm`) of the Rear Arch Crossbar (`5537T011`) and supports
    the bottom of Arch Segment 1 (`Z = 70.0 mm`) while clamping its `-Y` face (`Y = -60.05 mm`).
  - `joint_type="lower"` (`0 deg -> 40 deg` Lower Knuckle at `X = 245.0, Z = 237.4 mm`):
    Clamps to the outer (`-Y = -60.05 mm`) face of Segment 1 and Segment 2, with integrated
    `4.6 x 1.2 mm` T-slot alignment keys registering into both `-Y` T-slots and `4x` M5x12 SHCS
    (`McMaster 91292A125`) + M5 T-nuts (`5278N44`).
  - `joint_type="upper"` (`40 deg -> 78 deg` Upper Knuckle at `X = 127.7, Z = 377.1 mm`):
    Clamps to the outer (`-Y = -60.05 mm`) face of Segment 2 and Segment 3 with integrated
    T-slot alignment keys and `4x` M5x12 SHCS + M5 T-nuts.
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from cadgen import build123d as bd
from cadgen import step, stl

M5_CLEARANCE_D = 5.5
M5_WASHER_CBORE_D = 11.0
PLATE_T = 8.0
ARM_LEN = 42.0
ARM_W = 20.0
ARCH_JOINT_HALF_MM = 15.0


def build_arch_knuckle(joint_type: str = "lower") -> bd.Shape:
    """Built in flat print orientation (`Z_p = 0..8.0 mm` plate on the print bed).

    When placed in world coordinates at joint center `(jx, -60.05, jz)` via
    `bd.Pos(jx, -60.05, jz) * bd.Rot(90, 0, 0)`:
      `X_world = jx + X_p`
      `Y_world = -60.05 - Z_p` (spans `Y_world = [-68.05, -60.05]`, flush with `-Y` rail face at `-60.00`)
      `Z_world = jz + Y_p`
    """
    if joint_type == "base":
        ang_low, ang_high = 0.0, 0.0
    elif joint_type == "lower":
        ang_low, ang_high = 0.0, 40.0
    else:
        ang_low, ang_high = 40.0, 78.0

    d = ARCH_JOINT_HALF_MM  # 15.0 mm

    # Central hub disk (Ø24 mm x 8 mm) bridging the 30 mm joint gap
    hub = bd.Pos(0.0, 0.0, PLATE_T / 2.0) * bd.Cylinder(
        radius=12.0, height=PLATE_T
    )

    # Upper arm along `ang_high` (reaching from center 0 to d + ARM_LEN = 57 mm)
    u_len = d + ARM_LEN
    upper_arm = (
        bd.Rot(0, 0, ang_high)
        * bd.Pos(0.0, u_len / 2.0, PLATE_T / 2.0)
        * bd.Box(ARM_W, u_len, PLATE_T)
    )
    upper_key = (
        bd.Rot(0, 0, ang_high)
        * bd.Pos(0.0, d + ARM_LEN / 2.0, -0.6)
        * bd.Box(4.6, ARM_LEN - 6.0, 1.2)
    )

    if joint_type == "base":
        # Lower portion extends down to Y_p = -14.95 mm (Z_world = 40.05 mm, resting on Rear Crossbar top Z=40.0)
        # PLUS a 20 x 20 x 29.9 mm solid pedestal block at Z_p = [-19.95, 0.0] (Y_world = [-60.05, -40.10])
        # that sits directly between the Rear Crossbar (Z = 40.0) and Segment 1 bottom (Z = 70.0)!
        low_arm = bd.Pos(0.0, -7.475, PLATE_T / 2.0) * bd.Box(ARM_W, 14.95, PLATE_T)
        pedestal = bd.Pos(0.0, 0.0, -9.975) * bd.Box(ARM_W, 29.9, 19.95)
        body = hub + upper_arm + upper_key + low_arm + pedestal

        # 2x M5 clearance holes on the upper arm at s = 12.0 and 30.0 mm into Segment 1 (Y_p = 27.0, 45.0)
        holes = [
            bd.Pos(0.0, d + s_off, PLATE_T / 2.0)
            * bd.Cylinder(radius=M5_CLEARANCE_D / 2.0, height=PLATE_T + 6.0)
            for s_off in (12.0, 30.0)
        ]
        return (body - bd.Compound(children=holes)).moved(bd.Location((0, 0, 0)))

    # Standard angled knuckle (`lower` or `upper`):
    # Lower arm along `ang_low` (reaching from center 0 down to -(d + ARM_LEN) = -57 mm)
    lower_arm = (
        bd.Rot(0, 0, ang_low)
        * bd.Pos(0.0, -u_len / 2.0, PLATE_T / 2.0)
        * bd.Box(ARM_W, u_len, PLATE_T)
    )
    lower_key = (
        bd.Rot(0, 0, ang_low)
        * bd.Pos(0.0, -(d + ARM_LEN / 2.0), -0.6)
        * bd.Box(4.6, ARM_LEN - 6.0, 1.2)
    )

    body = hub + upper_arm + upper_key + lower_arm + lower_key

    # 2x M5 clearance holes in upper arm + 2x M5 clearance holes in lower arm (at s_off = 12.0, 30.0 mm from rail end)
    hole_cutters = []
    for s_off in (12.0, 30.0):
        hole_cutters.append(
            bd.Rot(0, 0, ang_high)
            * bd.Pos(0.0, d + s_off, PLATE_T / 2.0)
            * bd.Cylinder(radius=M5_CLEARANCE_D / 2.0, height=PLATE_T + 6.0)
        )
        hole_cutters.append(
            bd.Rot(0, 0, ang_low)
            * bd.Pos(0.0, -(d + s_off), PLATE_T / 2.0)
            * bd.Cylinder(radius=M5_CLEARANCE_D / 2.0, height=PLATE_T + 6.0)
        )

    result = body - bd.Compound(children=hole_cutters)
    result.label = f"arch_knuckle_{joint_type}"
    result.color = bd.Color(0.20, 0.23, 0.27)
    return result


@step(out="../STEP/arch_knuckle.step")
@stl(out="../STL/arch_knuckle.stl")
def arch_knuckle():
    return build_arch_knuckle("lower")


if __name__ == "__main__":
    arch_knuckle()
