"""Part 5: Upper Vertical Camera Arc (`arc_upper.py`).

Curved twin-rail truss (R=240mm) covering elevation angles 40° to 75°, mounting
Cam 4 (55°) and Cam 5 (70°), with a mated M3 lap-splice joint at 42° that bolts onto
the Lower Vertical Camera Arc.
"""
from __future__ import annotations

import math
from cadgen import build123d as bd
from cadgen import step, stl

from lib.hardware import (
    ARC_RADIUS,
    ARC_SPLIT_ANGLE,
    CAMERA_ANGLES_UPPER,
    annular_sector_prism,
    m3_clearance_cutter,
    m3_heatset_cutter,
)

ARC_RADIAL_THICK = 22.0
ARC_WIDTH_Z = 24.0


def build_arc_upper() -> bd.Shape:
    # Authored in the same flat print orientation, rotated by -30° so it sits near (0,0) on the print bed
    base_rot = 30.0
    r_inner = ARC_RADIUS - ARC_RADIAL_THICK / 2.0
    r_outer = ARC_RADIUS + ARC_RADIAL_THICK / 2.0

    # Sector spans from 28° to 76° (rel -2° to +46° = 48° span) so the lap joint overlaps 30°..34°
    sector = bd.Pos(-ARC_RADIUS, 0.0, 0.0) * annular_sector_prism(
        r_inner=r_inner,
        r_outer=r_outer,
        start_deg=-2.0,
        span_deg=48.0,
        height=ARC_WIDTH_Z,
    )

    pads = []
    station_inserts = []
    cable_slots = []

    for abs_deg in CAMERA_ANGLES_UPPER:
        rel_deg = abs_deg - base_rot
        rad = math.radians(rel_deg)
        cx = -ARC_RADIUS + ARC_RADIUS * math.cos(rad)
        cy = ARC_RADIUS * math.sin(rad)

        pad = (
            bd.Pos(cx, cy, ARC_WIDTH_Z / 2.0)
            * bd.Rot(0, 0, rel_deg)
            * bd.Box(ARC_RADIAL_THICK + 6.0, 26.0, ARC_WIDTH_Z)
        )
        pads.append(pad)

        for dy_local in (-7.0, 7.0):
            ins = (
                bd.Pos(cx, cy, ARC_WIDTH_Z)
                * bd.Rot(0, 0, rel_deg)
                * bd.Pos(0.0, dy_local, 0.0)
                * m3_heatset_cutter(depth=8.0)
            )
            thru = (
                bd.Pos(cx, cy, ARC_WIDTH_Z / 2.0)
                * bd.Rot(0, 0, rel_deg)
                * bd.Pos(0.0, dy_local, 0.0)
                * m3_clearance_cutter(ARC_WIDTH_Z, counterbore_depth=3.0)
            )
            station_inserts.append(ins)
            station_inserts.append(thru)

        c_slot = (
            bd.Pos(cx, cy, ARC_WIDTH_Z / 2.0)
            * bd.Rot(0, 0, rel_deg)
            * bd.Pos(ARC_RADIAL_THICK / 2.0 + 1.0, 0.0, 0.0)
            * bd.Box(4.0, 8.0, 12.0)
        )
        cable_slots.append(c_slot)

    body = sector + bd.Compound(children=pads)

    # Truss lightening windows at relative angles 17.5° (47.5° abs) and 32.5° (62.5° abs)
    windows = []
    for w_deg in (17.5, 32.5):
        w_rad = math.radians(w_deg)
        wx = -ARC_RADIUS + ARC_RADIUS * math.cos(w_rad)
        wy = ARC_RADIUS * math.sin(w_rad)
        win = (
            bd.Pos(wx, wy, ARC_WIDTH_Z / 2.0)
            * bd.Rot(0, 0, w_deg)
            * bd.Box(10.0, 16.0, ARC_WIDTH_Z + 2.0)
        )
        windows.append(win)

    # Lower lap-joint step at relative angle 2.0° (42° abs): remove lower half Z = 0..12
    sp_rel = ARC_SPLIT_ANGLE - base_rot
    sp_rad = math.radians(sp_rel)
    sx = -ARC_RADIUS + ARC_RADIUS * math.cos(sp_rad)
    sy = ARC_RADIUS * math.sin(sp_rad)
    lap_cut = (
        bd.Pos(sx, sy, ARC_WIDTH_Z * 0.25 - 0.5)
        * bd.Rot(0, 0, sp_rel)
        * bd.Box(ARC_RADIAL_THICK + 10.0, 28.0, ARC_WIDTH_Z / 2.0 + 1.0)
    )
    lap_holes = bd.Compound(
        children=[
            bd.Pos(sx, sy, ARC_WIDTH_Z * 0.75)
            * bd.Rot(0, 0, sp_rel)
            * bd.Pos(dx_l, dy_l, 0.0)
            * m3_clearance_cutter(ARC_WIDTH_Z / 2.0, counterbore_depth=2.5)
            for dx_l in (-5.0, 5.0)
            for dy_l in (-4.0, 6.0)
        ]
    )

    result = (
        body
        - bd.Compound(children=windows)
        - bd.Compound(children=station_inserts)
        - bd.Compound(children=cable_slots)
        - lap_cut
        - lap_holes
    )
    result.label = "arc_upper"
    result.color = bd.Color(0.24, 0.27, 0.32)
    return result


@step(out="../STEP/arc_upper.step")
@stl(out="../STL/arc_upper.stl")
def arc_upper():
    return build_arc_upper()


if __name__ == "__main__":
    arc_upper()
