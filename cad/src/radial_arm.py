"""Part 3: Radial Distance Arm (`radial_arm.py`).

Rigid triangulated beam connecting the Pan Dock Base (at X=44..64mm) to the base of the
Lower Vertical Arc (at selectable working radii R=200mm, R=240mm nominal, or R=280mm).
Total length = 218mm (fits easily inside Prusa MK3.5S 250mm X-axis).
"""
from __future__ import annotations

from cadgen import build123d as bd
from cadgen import step, stl

from lib.hardware import (
     m3_clearance_cutter,
    m3_heatset_cutter,
)

ARM_LEN_X = 216.0
ARM_WIDTH_Y = 44.0
ARM_HEIGHT_Z = 18.0


def build_radial_arm() -> bd.Shape:
    # Local origin X=0 corresponds to Global X=48mm (mating tongue start)
    # Extends from local X=0 to X=216mm (Global X=48..264mm)
    main_beam = bd.Pos(ARM_LEN_X / 2.0, 0.0, ARM_HEIGHT_Z / 2.0) * bd.Box(
        ARM_LEN_X, ARM_WIDTH_Y, ARM_HEIGHT_Z
    )

    # Proximal step-out tabs at X=0..24mm to straddle and bolt into the Pan Dock Base
    # Wait: Pan Dock Base has an inner slot (Y=-14..+14, Z=6..18) and 4 M3 inserts on outer rails (Y=-18, +18) at Global X=44, 64.
    # Let's make the proximal flange span Y=-22..+22, Z=12..24 at local X=-8..20 (Global X=40..68)
    prox_flange = bd.Pos(6.0, 0.0, ARM_HEIGHT_Z + 3.0) * bd.Box(28.0, ARM_WIDTH_Y, 6.0)
    # Central tenon fits neatly into the Pan Dock Base slot (Y=-13.8..+13.8)
    side_trim_pos = bd.Pos(6.0, 18.2, 6.0) * bd.Box(30.0, 8.0, 12.2)
    side_trim_neg = bd.Pos(6.0, -18.2, 6.0) * bd.Box(30.0, 8.0, 12.2)

    # Distal Arc Base Upright Socket at local X=178.5 (Global X=226.5, matching Lower Arc foot at X=-13.5 relative to R=240)
    arc_pedestal = bd.Pos(178.5, 0.0, ARM_HEIGHT_Z + 18.0) * bd.Box(36.0, ARM_WIDTH_Y, 36.0)

    body = main_beam + prox_flange + arc_pedestal - side_trim_pos - side_trim_neg

    # Truss weight-reduction pockets along the middle span (local X=38..156)
    pockets = bd.Compound(
        children=[
            bd.Pos(px, 0.0, -1.0)
            * bd.extrude(bd.RectangleRounded(28.0, 22.0, 4.0), amount=ARM_HEIGHT_Z + 2.0)
            for px in (55.0, 95.0, 135.0)
        ]
    )

    # 4x M3 clearance holes at proximal end (local X=-4.0, +16.0 -> Global X=44.0, 64.0; Y=-18.0, +18.0)
    prox_holes = bd.Compound(
        children=[
            bd.Pos(lx, ly, ARM_HEIGHT_Z + 3.0) * m3_clearance_cutter(16.0, counterbore_depth=2.5)
            for lx in (-4.0, 16.0)
            for ly in (-18.0, 18.0)
        ]
    )

    # Distal mortise slot in `arc_pedestal` (local X=178.5, Y=-12.2..+12.2, Z=34..55) to receive Lower Arc tenon
    distal_slot = bd.Pos(178.5, 0.0, ARM_HEIGHT_Z + 27.0) * bd.Box(26.0, 24.4, 22.0)

    # 4x M3 heat-set inserts on the +Y side of `arc_pedestal` and 4x M3 clearance holes through -Y side
    pedestal_inserts = bd.Compound(
        children=[
            bd.Pos(lx, ARM_WIDTH_Y / 2.0, lz)
            * bd.Rot(90, 0, 0)
            * m3_heatset_cutter(depth=7.0)
            for lx in (172.5, 184.5)
            for lz in (40.0, 49.0)
        ]
    )
    pedestal_thru = bd.Compound(
        children=[
            bd.Pos(lx, 0.0, lz)
            * bd.Rot(90, 0, 0)
            * m3_clearance_cutter(ARM_WIDTH_Y, counterbore_depth=3.0)
            for lx in (172.5, 184.5)
            for lz in (40.0, 49.0)
        ]
    )

    # Extra vertical M3 heat-set inserts along the arm at R=200mm (local X=152) for macro mode
    macro_inserts = bd.Compound(
        children=[
            bd.Pos(lx, ly, ARM_HEIGHT_Z) * m3_heatset_cutter(depth=8.0)
            for lx in (144.0, 160.0)
            for ly in (-16.0, 16.0)
        ]
    )

    result = (
        body
        - pockets
        - prox_holes
        - distal_slot
        - pedestal_thru
        - pedestal_inserts
        - macro_inserts
    )
    result.label = "radial_arm"
    result.color = bd.Color(0.22, 0.25, 0.29)
    return result


@step(out="../STEP/radial_arm.step")
@stl(out="../STL/radial_arm.stl")
def radial_arm():
    return build_radial_arm()


if __name__ == "__main__":
    radial_arm()
