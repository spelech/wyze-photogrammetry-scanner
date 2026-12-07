"""Part 7: External M12 Macro Focus Gear Ring (`m12_focus_ring.py`).

Press-fits onto the unglued Ø14.2mm M12 lens barrel of the Wyze Cam v2 with a split-clamp
flex slit and M3 pinch screw / heat-set insert so the user can dial macro focus from the outside.
"""
from __future__ import annotations

import math
from cadgen import build123d as bd
from cadgen import step, stl

from lib.hardware import (
    WYZE_V2_M12_BARREL_D,
    m3_clearance_cutter,
    m3_heatset_cutter,
)

RING_OUTER_D = 28.0
RING_HEIGHT = 7.0
NUM_KNURLS = 18


def build_m12_focus_ring() -> bd.Shape:
    core = bd.Pos(0, 0, RING_HEIGHT / 2.0) * bd.Cylinder(
        radius=RING_OUTER_D / 2.0, height=RING_HEIGHT
    )

    # Knurled finger flutes around the perimeter
    flutes = []
    for i in range(NUM_KNURLS):
        ang = math.radians(i * (360.0 / NUM_KNURLS))
        fx = (RING_OUTER_D / 2.0) * math.cos(ang)
        fy = (RING_OUTER_D / 2.0) * math.sin(ang)
        flutes.append(
            bd.Pos(fx, fy, RING_HEIGHT / 2.0) * bd.Cylinder(radius=1.4, height=RING_HEIGHT + 1.0)
        )

    # Pinch clamp ear at +X
    pinch_ear = bd.Pos(RING_OUTER_D / 2.0 + 2.5, 0.0, RING_HEIGHT / 2.0) * bd.Box(
        8.0, 9.0, RING_HEIGHT
    )

    body = (core - bd.Compound(children=flutes)) + pinch_ear

    # Center bore for M12 lens barrel (Ø14.2mm)
    center_bore = bd.Pos(0, 0, RING_HEIGHT / 2.0) * bd.Cylinder(
        radius=WYZE_V2_M12_BARREL_D / 2.0, height=RING_HEIGHT + 2.0
    )

    # Split-clamp flex slit along +X axis
    slit = bd.Pos(RING_OUTER_D / 2.0, 0.0, RING_HEIGHT / 2.0) * bd.Box(
        RING_OUTER_D, 1.2, RING_HEIGHT + 2.0
    )

    # M3 heat-set insert on +Y side of pinch ear and M3 clearance hole on -Y side
    ear_insert = (
        bd.Pos(RING_OUTER_D / 2.0 + 3.0, 4.5, RING_HEIGHT / 2.0)
        * bd.Rot(90, 0, 0)
        * m3_heatset_cutter(depth=3.8)
    )
    ear_hole = (
        bd.Pos(RING_OUTER_D / 2.0 + 3.0, 0.0, RING_HEIGHT / 2.0)
        * bd.Rot(90, 0, 0)
        * m3_clearance_cutter(9.0)
    )

    result = body - center_bore - slit - ear_insert - ear_hole
    result.label = "m12_focus_ring"
    result.color = bd.Color(0.95, 0.75, 0.15)
    return result


@step(out="../STEP/m12_focus_ring.step")
@stl(out="../STL/m12_focus_ring.stl")
def m12_focus_ring():
    return build_m12_focus_ring()


if __name__ == "__main__":
    m12_focus_ring()
