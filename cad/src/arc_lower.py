"""Part 4: Lower Vertical Camera Arc (`arc_lower.py`).

Curved twin-rail truss (R=240mm centered on platter top Z=+138mm) covering elevation angles
0° to 42°, with camera cradle mounting stations at 10° (Cam 1), 25° (Cam 2), and 40° (Cam 3).
Prints flat on the XY bed of the Prusa MK3.5S with zero supports.
"""
from __future__ import annotations

import math
from cadgen import build123d as bd
from cadgen import step, stl

from lib.hardware import (
    ARC_RADIUS,
    ARC_SPLIT_ANGLE,
    CAMERA_ANGLES_LOWER,
    annular_sector_prism,
    m3_clearance_cutter,
    m3_heatset_cutter,
)

ARC_RADIAL_THICK = 22.0
ARC_WIDTH_Z = 24.0  # Printed flat on XY plane, Z is the width of the arc beam (24mm)


def build_arc_lower() -> bd.Shape:
    # We author `arc_lower` in its flat print orientation on the XY plane!
    # In print coordinates:
    # - The arc center of curvature is at (-ARC_RADIUS, 0, 0) so the 0° foot sits near (0, 0, 0).
    # - Angle theta (0°..44°) sweeps in the +Y direction along circle of radius R=240mm centered at (-240, 0).
    r_inner = ARC_RADIUS - ARC_RADIAL_THICK / 2.0
    r_outer = ARC_RADIUS + ARC_RADIAL_THICK / 2.0

    # Annular sector from -18° to +35° (53° span) centered at (-ARC_RADIUS, 0)
    # At -18°, Z = 138 - 240*sin(18°) = 63.8mm; the bottom foot drops down to Y=-104mm into the Radial Arm pedestal!
    sector = bd.Pos(-ARC_RADIUS, 0.0, 0.0) * annular_sector_prism(
        r_inner=r_inner,
        r_outer=r_outer,
        start_deg=-18.0,
        span_deg=53.0,
        height=ARC_WIDTH_Z,
    )

    # Bottom tenon foot at theta=-18° (X = -13.5mm, Y = -74.2mm) dropping to Y = -104mm
    foot = bd.Pos(-13.5, -88.0, ARC_WIDTH_Z / 2.0) * bd.Box(22.0, 32.0, ARC_WIDTH_Z)

    # Camera station mounting pads at 10°, 25°, 40° with M3 heat-set insert bosses
    pads = []
    station_inserts = []
    cable_slots = []

    for deg in CAMERA_ANGLES_LOWER:
        rad = math.radians(deg)
        cx = -ARC_RADIUS + ARC_RADIUS * math.cos(rad)
        cy = ARC_RADIUS * math.sin(rad)

        # Mounting boss on the inner face pointing toward center (-X/-Y) and top/bottom trunnion faces
        pad = (
            bd.Pos(cx, cy, ARC_WIDTH_Z / 2.0)
            * bd.Rot(0, 0, deg)
            * bd.Box(ARC_RADIAL_THICK + 6.0, 26.0, ARC_WIDTH_Z)
        )
        pads.append(pad)

        # Two M3 heat-set inserts on the top face (Z = ARC_WIDTH_Z) and two M3 clearance through-holes
        # so each Wyze Cam v2 Cradle bolts rigidly at its exact elevation angle
        for dy_local in (-7.0, 7.0):
            ins = (
                bd.Pos(cx, cy, ARC_WIDTH_Z)
                * bd.Rot(0, 0, deg)
                * bd.Pos(0.0, dy_local, 0.0)
                * m3_heatset_cutter(depth=8.0)
            )
            thru = (
                bd.Pos(cx, cy, ARC_WIDTH_Z / 2.0)
                * bd.Rot(0, 0, deg)
                * bd.Pos(0.0, dy_local, 0.0)
                * m3_clearance_cutter(ARC_WIDTH_Z, counterbore_depth=3.0)
            )
            station_inserts.append(ins)
            station_inserts.append(thru)

        # Outer spine Micro-USB cable tie-down slot
        c_slot = (
            bd.Pos(cx, cy, ARC_WIDTH_Z / 2.0)
            * bd.Rot(0, 0, deg)
            * bd.Pos(ARC_RADIAL_THICK / 2.0 + 1.0, 0.0, 0.0)
            * bd.Box(4.0, 8.0, 12.0)
        )
        cable_slots.append(c_slot)

    body = sector + foot + bd.Compound(children=pads)

    # Truss lightening windows between camera stations (at -12°, -2°, 17.5°)
    windows = []
    for w_deg in (-12.0, -2.0, 17.5):
        w_rad = math.radians(w_deg)
        wx = -ARC_RADIUS + ARC_RADIUS * math.cos(w_rad)
        wy = ARC_RADIUS * math.sin(w_rad)
        win = (
            bd.Pos(wx, wy, ARC_WIDTH_Z / 2.0)
            * bd.Rot(0, 0, w_deg)
            * bd.Box(10.0, 16.0, ARC_WIDTH_Z + 2.0)
        )
        windows.append(win)

    # Bottom foot M3 cross-bolt holes matching Radial Arm pedestal (2x2 pattern at local Y=-98, -89)
    foot_holes = bd.Compound(
        children=[
            bd.Pos(fx, fy, ARC_WIDTH_Z / 2.0) * m3_clearance_cutter(ARC_WIDTH_Z + 2.0)
            for fx in (-19.5, -7.5)
            for fy in (-98.0, -89.0)
        ]
    )

    # Upper lap-joint half-thickness step at theta = 41°..46° (Z = 12..25 cut away) + 2x M3 heat-set inserts in lower half
    sp_rad = math.radians(ARC_SPLIT_ANGLE)
    sx = -ARC_RADIUS + ARC_RADIUS * math.cos(sp_rad)
    sy = ARC_RADIUS * math.sin(sp_rad)
    lap_cut = (
        bd.Pos(sx, sy, ARC_WIDTH_Z * 0.75 + 0.5)
        * bd.Rot(0, 0, ARC_SPLIT_ANGLE)
        * bd.Box(ARC_RADIAL_THICK + 10.0, 32.0, ARC_WIDTH_Z / 2.0 + 1.0)
    )
    lap_inserts = bd.Compound(
        children=[
            bd.Pos(sx, sy, ARC_WIDTH_Z / 2.0)
            * bd.Rot(0, 0, ARC_SPLIT_ANGLE)
            * bd.Pos(dx_l, dy_l, 0.0)
            * m3_heatset_cutter(depth=8.0)
            for dx_l in (-5.0, 5.0)
            for dy_l in (-4.0, 6.0)
        ]
    )

    raw_result = (
        body
        - bd.Compound(children=windows)
        - bd.Compound(children=station_inserts)
        - bd.Compound(children=cable_slots)
        - foot_holes
        - lap_cut
        - lap_inserts
    )
    # Rotate 85° in XY plane so the ~238mm chord aligns with the Prusa MK3.5S 250mm X-axis!
    result = bd.Rot(0, 0, -85.0) * raw_result
    result.label = "arc_lower"
    result.color = bd.Color(0.20, 0.23, 0.27)
    return result


@step(out="../STEP/arc_lower.step")
@stl(out="../STL/arc_lower.stl")
def arc_lower():
    return build_arc_lower()


if __name__ == "__main__":
    arc_lower()
