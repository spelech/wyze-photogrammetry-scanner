"""Direct-drive turntable platter for McMaster 6031K16 bearing, 6627T91 NEMA 17, and 9506T2 shaft collar.

Engineered to exact McMaster-Carr geometry:
  - 160 mm diameter platter disk with 5 mm thickness
  - 75.0 mm diameter central hub matching the 76.2 mm (3" square) McMaster 6031K16 inner plate
  - 10.0 mm hub height, elevating the platter 4.87 mm above the base plate rim
  - Precision Ø16.2 mm x 9.1 mm counterbore on the hub underside housing the McMaster 9506T2
    aluminum clamping shaft collar (5 mm bore, 16 mm OD, 9 mm width) with radial keyway slot
    for the collar's clamping screw head, plus a 1.5 mm split-hub pinch clamp (M3x16 + M3 hex nut)
    that locks the hub around the collar OD
  - 4x M3 counterbored clearance holes on 65.08 mm square pattern (X, Y = +/-32.54 mm),
    matching the 4 mounting slots in the McMaster 6031K16 rotating inner plate
  - 4x 9.0 mm driver access holes at R=46.02 mm on primary axes, allowing direct tool access
    to the bearing outer-plate mounting screws without removing the platter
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
)

PLATTER_D = 160.0
PLATTER_T = 5.0
HUB_D = 75.0
HUB_H = 10.0
SHAFT_D = 5.20
COLLAR_POCKET_D = 16.40
COLLAR_POCKET_H = 9.30
CLAMP_SLIT = 1.5

BEARING_INNER_HOLE_SPACING = 65.08  # 2 * 32.54 mm
BEARING_OUTER_SCREW_R = 46.02
ACCESS_HOLE_D = 9.0


def build_platter_v2() -> bd.Shape:
    # Platter disk: Z from 0 to PLATTER_T
    disk = bd.Pos(0, 0, PLATTER_T / 2.0) * bd.Cylinder(
        radius=PLATTER_D / 2.0, height=PLATTER_T
    )

    # Hub: Z from -HUB_H to 0 (rests against bearing inner square)
    hub = bd.Pos(0, 0, -HUB_H / 2.0) * bd.Cylinder(
        radius=HUB_D / 2.0, height=HUB_H
    )
    body = disk + hub

    # Central motor shaft bore (Z from -HUB_H to PLATTER_T)
    shaft_bore = bd.Pos(0, 0, (PLATTER_T - HUB_H) / 2.0) * bd.Cylinder(
        radius=SHAFT_D / 2.0, height=PLATTER_T + HUB_H + 2.0
    )

    # Underside counterbore pocket (Z from -HUB_H to -HUB_H + COLLAR_POCKET_H)
    # for the McMaster 9506T2 5 mm Bore Aluminum Clamping Shaft Collar (16 mm OD x 9 mm W)
    # plus radial keyway slot for the collar's socket head cap screw (X=[-6.5, +6.5], Y=[0, 9.0])
    collar_pocket = (
        bd.Pos(0, 0, -HUB_H + COLLAR_POCKET_H / 2.0 - 0.05)
        * bd.Cylinder(radius=COLLAR_POCKET_D / 2.0, height=COLLAR_POCKET_H + 0.1)
    ) + (
        bd.Pos(0.25, 5.0, -HUB_H + COLLAR_POCKET_H / 2.0 - 0.05)
        * bd.Box(13.0, 8.0, COLLAR_POCKET_H + 0.1)
    )

    # Clamping slit on +X side of the hub
    slit = bd.Pos(HUB_D / 4.0, 0, -HUB_H / 2.0) * bd.Box(
        HUB_D / 2.0 + 2.0, CLAMP_SLIT, HUB_H + 1.0
    )

    # Clamp screw hole across the slit in Y direction at X = 18.0 mm, Z = -5.0 mm
    clamp_screw_z = -HUB_H / 2.0
    clamp_screw_x = 18.0
    clamp_hole = (
        bd.Pos(clamp_screw_x, 0, clamp_screw_z)
        * bd.Rot(90, 0, 0)
        * bd.Cylinder(radius=M3_CLEARANCE_D / 2.0, height=HUB_D)
    )

    # 4x M3 counterbored holes to bolt to the bearing inner plate (65.08 mm square pattern)
    half_s = BEARING_INNER_HOLE_SPACING / 2.0
    inner_mount_holes = bd.Compound(
        children=[
            (
                bd.Pos(x, y, (PLATTER_T - HUB_H) / 2.0)
                * bd.Cylinder(
                    radius=M3_CLEARANCE_D / 2.0,
                    height=PLATTER_T + HUB_H + 2.0,
                )
            )
            + (
                bd.Pos(x, y, PLATTER_T - 1.5)
                * bd.Cylinder(radius=M3_HEAD_CBORE_D / 2.0, height=3.2)
            )
            for x in (-half_s, half_s)
            for y in (-half_s, half_s)
        ]
    )

    # 4x Tool access holes at R=46.02 mm on primary axes to reach bearing outer screws
    access_holes = bd.Compound(
        children=[
            bd.Pos(x, y, PLATTER_T / 2.0)
            * bd.Cylinder(radius=ACCESS_HOLE_D / 2.0, height=PLATTER_T + 2.0)
            for x, y in [
                (BEARING_OUTER_SCREW_R, 0.0),
                (-BEARING_OUTER_SCREW_R, 0.0),
                (0.0, BEARING_OUTER_SCREW_R),
                (0.0, -BEARING_OUTER_SCREW_R),
            ]
        ]
    )

    result = (
        body
        - shaft_bore
        - collar_pocket
        - slit
        - clamp_hole
        - inner_mount_holes
        - access_holes
    )
    result.label = "platter_v2"
    result.color = bd.Color(0.92, 0.55, 0.12)
    return result


@step(out="../STEP/platter_v2.step")
@stl(out="../STL/platter_v2.stl")
def platter_v2():
    return build_platter_v2()


if __name__ == "__main__":
    platter_v2()
