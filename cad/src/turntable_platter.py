"""Part 2: Wyze Cam Pan Turntable Platter & Crown (`turntable_platter.py`).

Slips over the top 20mm of the rotating Wyze Cam Pan v1 head (60.4x60.4mm rounded square)
with 4x M3 heat-set centering screws and provides a flat Ø160mm circular scanning platter
with registration pins for the printable ChArUco target sheet.
Printed flat upside-down on the Prusa MK3.5S PEI sheet with zero supports.
"""
from __future__ import annotations

from cadgen import build123d as bd
from cadgen import step, stl

from lib.hardware import (
    CAM_PAN_CROWN_ENGAGE_H,
    CAM_PAN_HEAD_R,
    CAM_PAN_HEAD_W,
    M3_CLEARANCE_D,
    PLATTER_DIAMETER,
    PLATTER_THICKNESS,
    m3_heatset_cutter,
    rounded_rect_prism,
)

CROWN_OUTER_W = 70.0
CROWN_OUTER_R = 15.0
TOTAL_PLATTER_H = PLATTER_THICKNESS + CAM_PAN_CROWN_ENGAGE_H  # 25.0 mm


def build_turntable_platter() -> bd.Shape:
    # Top circular scanning platter (placed at Z = CAM_PAN_CROWN_ENGAGE_H .. TOTAL_PLATTER_H)
    disk = bd.Pos(0.0, 0.0, CAM_PAN_CROWN_ENGAGE_H + PLATTER_THICKNESS / 2.0) * bd.Cylinder(
        radius=PLATTER_DIAMETER / 2.0,
        height=PLATTER_THICKNESS,
    )

    # Lower crown skirt that slips over top 20mm of Wyze Cam Pan head (Z = 0 .. CAM_PAN_CROWN_ENGAGE_H)
    crown_outer = rounded_rect_prism(
        CROWN_OUTER_W, CROWN_OUTER_W, CAM_PAN_CROWN_ENGAGE_H + 1.0, corner_r=CROWN_OUTER_R
    )

    # 4 radial stiffening ribs under the platter connecting the crown to the outer rim
    ribs = bd.Compound(
        children=[
            bd.Rot(0, 0, angle)
            * bd.Pos(52.0, 0.0, CAM_PAN_CROWN_ENGAGE_H - 4.0)
            * bd.Box(38.0, 4.0, 8.0)
            for angle in (0.0, 90.0, 180.0, 270.0)
        ]
    )

    # 2x Ø3.0mm x 2.0mm ChArUco calibration mat alignment pins at Y = +-72mm on top platter surface
    align_pins = bd.Compound(
        children=[
            bd.Pos(0.0, py, TOTAL_PLATTER_H + 1.0) * bd.Cylinder(radius=1.5, height=2.0)
            for py in (-72.0, 72.0)
        ]
    )

    # External bosses on the 4 flat crown faces so the 4.0 mm inserts have a solid floor
    crown_bosses = bd.Compound(
        children=[
            bd.Rot(0, 0, angle)
            * bd.Pos(CROWN_OUTER_W / 2.0 + 1.0, 0.0, 10.0)
            * bd.Box(2.0, 12.0, 12.0)
            for angle in (0.0, 90.0, 180.0, 270.0)
        ]
    )

    body = disk + crown_outer + ribs + align_pins + crown_bosses

    # Inner pocket for Wyze Cam Pan rotating head (Z = -0.5 .. CAM_PAN_CROWN_ENGAGE_H)
    head_pocket = bd.Pos(0.0, 0.0, -0.5) * rounded_rect_prism(
        CAM_PAN_HEAD_W, CAM_PAN_HEAD_W, CAM_PAN_CROWN_ENGAGE_H + 0.5, corner_r=CAM_PAN_HEAD_R
    )

    # 4x M3 heat-set insert bores on the 4 flat faces of the crown skirt (Z = 10mm) for nylon-tip lock screws
    crown_inserts = bd.Compound(
        children=[
            bd.Rot(0, 0, angle)
            * bd.Pos(CROWN_OUTER_W / 2.0 + 2.0, 0.0, 10.0)
            * bd.Rot(0, 90, 0)
            * m3_heatset_cutter(depth=4.4)
            for angle in (0.0, 90.0, 180.0, 270.0)
        ]
    )
    crown_thru = bd.Compound(
        children=[
            bd.Rot(0, 0, angle)
            * bd.Pos(CROWN_OUTER_W / 2.0 - 2.5, 0.0, 10.0)
            * bd.Rot(0, 90, 0)
            * bd.Cylinder(radius=M3_CLEARANCE_D / 2.0, height=8.0)
            for angle in (0.0, 90.0, 180.0, 270.0)
        ]
    )

    # Center Ø4.0mm sight pinhole for top-down centering verification
    center_pinhole = bd.Pos(0.0, 0.0, TOTAL_PLATTER_H / 2.0) * bd.Cylinder(
        radius=2.0, height=TOTAL_PLATTER_H + 4.0
    )

    result = body - head_pocket - crown_inserts - crown_thru - center_pinhole
    result.label = "turntable_platter"
    result.color = bd.Color(0.92, 0.55, 0.12)
    return result


@step(out="../STEP/turntable_platter.step")
@stl(out="../STL/turntable_platter.stl")
def turntable_platter():
    return build_turntable_platter()


if __name__ == "__main__":
    turntable_platter()
