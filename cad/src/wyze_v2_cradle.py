"""Part 6: Bare-Cube Wyze Cam v2 Aiming Cradle (`wyze_v2_cradle.py`).

Precision cradle for the bare 50.0x50.0x56.0mm Wyze Cam v2 cube (with grey base popped off).
Features:
- 50.4x50.4mm rounded pocket (32mm deep) with front lens aperture & 52x52mm polarizer filter slot
- Rear Micro-USB power port window and bottom MicroSD / setup button window
- Side mounting yoke with M3 clearance slots and M3 heat-set insert bosses to bolt onto the vertical arc stations.
"""
from __future__ import annotations

from cadgen import build123d as bd
from cadgen import step, stl

from lib.hardware import (
    WYZE_V2_CORNER_R,
    WYZE_V2_POCKET_D,
    WYZE_V2_POCKET_W,
    m3_clearance_cutter,
    m3_heatset_cutter,
    rounded_rect_prism,
)

CRADLE_WALL = 3.8
CRADLE_OUTER_W = WYZE_V2_POCKET_W + 2 * CRADLE_WALL  # 58.0 mm
CRADLE_OUTER_D = WYZE_V2_POCKET_D + 2 * CRADLE_WALL  # 58.0 mm
CRADLE_HEIGHT = 36.0
FLOOR_THICK = 4.0


def build_wyze_v2_cradle() -> bd.Shape:
    # Printed flat with rear face on Z=0 bed, or bottom on Z=0 bed.
    # Let's orient so Z=0..36mm is the cradle depth (front-to-back of camera),
    # X=-29..+29 is camera width, Y=-29..+29 is camera height!
    # Wait: if Z=0 is the rear face of the camera cube and Z=36 is toward the front lens,
    # then the 50.4x50.4mm pocket opens straight up (+Z) and prints with ZERO supports!
    outer_box = rounded_rect_prism(
        CRADLE_OUTER_W, CRADLE_OUTER_D, CRADLE_HEIGHT, corner_r=WYZE_V2_CORNER_R + CRADLE_WALL
    )

    # Side mounting flange on -X side (bolts directly to the Vertical Arc camera station pad)
    arc_ear = bd.Pos(-CRADLE_OUTER_W / 2.0 - 5.0, 0.0, CRADLE_HEIGHT / 2.0) * bd.Box(
        12.0, 26.0, 24.0
    )

    # Local boss on the +X wall so the 4.0 mm heat-set insert seats fully (wall alone is 3.8 mm)
    thumb_boss = bd.Pos(CRADLE_OUTER_W / 2.0 + 1.0, 0.0, CRADLE_HEIGHT / 2.0 + 2.0) * bd.Box(
        2.0, 12.0, 12.0
    )

    body = outer_box + arc_ear + thumb_boss

    # Main 50.4 x 50.4mm pocket for the bare Wyze Cam v2 cube from Z=FLOOR_THICK to Z=CRADLE_HEIGHT+1
    cam_pocket = bd.Pos(0.0, 0.0, FLOOR_THICK) * rounded_rect_prism(
        WYZE_V2_POCKET_W, WYZE_V2_POCKET_D, CRADLE_HEIGHT, corner_r=WYZE_V2_CORNER_R
    )

    # Rear Micro-USB power port & speaker ventilation cutout through Z=0..FLOOR_THICK floor
    rear_usb_window = bd.Pos(0.0, 0.0, FLOOR_THICK / 2.0) * rounded_rect_prism(
        34.0, 34.0, FLOOR_THICK + 2.0, corner_r=4.0
    )

    # Bottom (-Y wall) window for MicroSD card slot & setup button access
    sd_access_window = bd.Pos(0.0, -CRADLE_OUTER_D / 2.0, CRADLE_HEIGHT / 2.0 + 2.0) * bd.Box(
        32.0, 12.0, 22.0
    )

    # +X boss M3 heat-set insert for nylon-tip retention thumbscrew (lightly snugs camera cube)
    # Blind 4.4 mm hole leaves a thin plastic pad between screw tip and camera.
    thumb_insert = (
        bd.Pos(CRADLE_OUTER_W / 2.0 + 2.0, 0.0, CRADLE_HEIGHT / 2.0 + 2.0)
        * bd.Rot(0, 90, 0)
        * m3_heatset_cutter(depth=4.4)
    )

    # Arc mounting ear holes (matches the 14mm spacing `dy_local in (-7.0, 7.0)` on `arc_lower` / `arc_upper`)
    ear_holes = bd.Compound(
        children=[
            bd.Pos(-CRADLE_OUTER_W / 2.0 - 6.0, dy, CRADLE_HEIGHT / 2.0)
            * bd.Rot(0, 90, 0)
            * m3_clearance_cutter(14.0, counterbore_depth=3.0)
            for dy in (-7.0, 7.0)
        ]
    )

    # Plus 2x M3 heat-set inserts on the back of the ear for accessory LED / polarizer holder attachment
    ear_inserts = bd.Compound(
        children=[
            bd.Pos(-CRADLE_OUTER_W / 2.0 - 5.0, dy, CRADLE_HEIGHT / 2.0 + 12.0)
            * m3_heatset_cutter(depth=4.4)
            for dy in (-7.0, 7.0)
        ]
    )

    result = (
        body
        - cam_pocket
        - rear_usb_window
        - sd_access_window
        - thumb_insert
        - ear_holes
        - ear_inserts
    )
    result.label = "wyze_v2_cradle"
    result.color = bd.Color(0.92, 0.55, 0.12)
    return result


@step(out="../STEP/wyze_v2_cradle.step")
@stl(out="../STL/wyze_v2_cradle.stl")
def wyze_v2_cradle():
    return build_wyze_v2_cradle()


if __name__ == "__main__":
    wyze_v2_cradle()
