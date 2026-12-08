"""Part 9: 2020 Column-to-Arc Structural Bridge Clamp (`camera_boom_bracket.py`).

Precision 3D-printed structural bridge that mounts the curved constant-radius
Vertical Camera Arc (`arc_lower` + `arc_upper`, `R = 240.0 mm`) directly to the
SINGLE vertical McMaster 20x20 mm aluminum column (`5537T228`, 1 ft / `304.8 mm` long)
standing at `X = 270.0 mm, Y = 0.0 mm, Z = 20.0..324.8 mm`.

Why this single-column 3-bridge architecture eliminates redundant extrusions:
- Because the 5 cameras sit at fixed photogrammetry stations (`10°, 25°, 40°, 55°, 70°`)
  on the constant-radius printed arc (`R_cradle = 240.0 mm`, `R_lens = 198.0 mm`, centered at `Y = 0.0 mm`),
  only ONE vertical 1-ft 2020 column (`5537T228`) is needed behind the arc—no second
  "sister" aluminum rail on the arc and zero wasted extrusion sticking out above the cameras!
- Three `camera_boom_bracket` structural bridges lock the circular arc along the single
  vertical 2020 column (`X = 270.0 mm, Y = [-10.0, +10.0]`) at:
  1. Lower Arc Foot Bridge (`Z = 56.374 mm`, `station_type="foot"`): bolts directly through
     the lower arc foot's M3 cross-bolt pattern and clamps to the `-Y` face of the column.
  2. Mid-Arc Stabilization Bridge (`Z = 155.00 mm`, `station_type="mid"`): locks the middle
     of `arc_lower` below Cam 1 (`10°`) to the `-Y` face of the column.
  3. Upper Lap-Splice Bridge (`Z = 277.90 mm`, `station_type="splice"`): bolts directly
     through the 4x M3 lap-joint holes uniting `arc_lower` and `arc_upper` at `32°` and
     clamps to the `-Y` face of the single vertical 2020 column.
- Prints flat on `Z_p = 0` on the Prusa MK3.5S bed with zero supports.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from cadgen import build123d as bd
from cadgen import step, stl
from lib.hardware import (
    m3_clearance_cutter,
    m3_heatset_cutter,
)

# Column center X in world coordinates (single 1-ft vertical 2020 column at Y = 0.0 mm)
COLUMN_CENTER_X = 270.0


def build_camera_boom_bracket(
    station_type: str = "splice",
) -> bd.Shape:
    """Build in print orientation with the flat arc-mating face (`Y_world = -40.00 mm`) on `Z_p = 0`.

    When placed in world coordinates on the single vertical 2020 column (`X = 270.0, Y = 0.0`) via
    `bd.Pos(COLUMN_CENTER_X, -40.00, z_station) * bd.Rot(-90, 0, 0)`:
      `X_world = COLUMN_CENTER_X + X_p`
      `Y_world = Z_p - 40.00`
      `Z_world = z_station - Y_p`
    So:
      - `Z_p = 0.0` is `Y_world = -40.00`, mating flush against the `+Y_world` face (`Y_world = -40.05`)
        of `arc_lower` and `arc_upper`!
      - `Z_p = 0.0..29.95` (`Y_world = -40.00..-10.05`) is the solid structural column clamp block
        at `X_p = [-10.0, +10.0]` (`X_world = [260.0, 280.0]`) mating with the `-Y_world` face (`Y_world = -10.00`)
        of the single vertical 2020 column!
      - On the `Z_p = 29.95` top face (`Y_world = -10.05`), an integrated `4.6 x 34.0 x 1.2 mm` T-slot
        alignment key projects to `Z_p = 31.15` (`Y_world = -8.85`), registering directly inside the
        `-Y` T-slot (`X_world = 270.0 mm`) of the vertical 2020 column!
      - `Z_p = 0.0..9.0` (`Y_world = -40.00..-31.00`) is the lateral structural web reaching from the
        column block (`X_p = +10.0`) to the arc station (`X_p = x_min`), keeping `Y_world > -30.0`
        100% clear of the camera cradles!
    """
    bridge_h = 29.95  # Spans Y_world = -40.00 to -10.05 (0.05 mm clearance to column -Y face at Y=-10.0)

    if station_type == "foot":
        # Spans X_p = [-54.0, +10.0] (X_world = [216.0, 280.0], reaching arc_lower foot at X_world=220.5..232.5)
        x_min, x_max = -54.0, 10.0
        y_span = 36.0
    elif station_type == "mid":
        # Spans X_p = [-38.0, +10.0] (X_world = [232.0, 280.0], reaching mid-arc web at X_world=229..251)
        x_min, x_max = -38.0, 10.0
        y_span = 36.0
    else:
        # "splice": Spans X_p = [-78.0, +10.0] (X_world = [192.0, 280.0], covering 32 deg lap-splice at X_world=196..210)
        x_min, x_max = -78.0, 10.0
        y_span = 36.0

    # 1. Column clamping block at X_p = [-10.0, +10.0], Y_p = [-18.0, +18.0], Z_p = [0.0, 29.95]
    col_block = bd.Pos(0.0, 0.0, bridge_h / 2.0) * bd.Box(20.0, y_span, bridge_h)

    # 2. Integrated T-slot alignment key on the Z_p = 29.95 face (registers into vertical column -Y T-slot at X_p = 0)
    slot_key = bd.Pos(0.0, 0.0, bridge_h + 0.6) * bd.Box(4.6, y_span - 2.0, 1.2)

    # 3. Lateral structural web reaching the arc station (Z_p = [0.0, 9.0] so M3x16 screws engage arc inserts cleanly)
    web_h = 9.0
    web_w = x_max - x_min
    web_cx = 0.5 * (x_min + x_max)
    arm_web = bd.Pos(web_cx, 0.0, web_h / 2.0) * bd.Box(web_w, 26.0, web_h)
    if station_type == "splice":
        # Clearance scallop on the lower edge (Y_p = [+8.0, +14.0], X_p = [-58.0, -42.0])
        # so the top rear corner of wyze_v2_cradle_2_25deg (Z_max = 268.16 mm) has > 2.2 mm clearance
        arm_web = arm_web - (
            bd.Pos(-50.0, 11.5, web_h / 2.0) * bd.Box(20.0, 7.0, web_h + 2.0)
        )

    body = col_block + slot_key + arm_web

    # 4. 2x M3 counterbored clearance holes along Z_p at X_p = 0.0, Y_p = +/-12.0
    #    (M3x12 SHCS enters from Z_p = 0..21.95 counterbore and threads into McMaster 5278N42 M3 T-nut at Z_p = 30..34!)
    col_holes = bd.Compound(
        children=[
            (
                bd.Pos(0.0, py, bridge_h / 2.0)
                * bd.Cylinder(radius=1.7, height=bridge_h + 4.0)
            )
            + (
                bd.Pos(0.0, py, (bridge_h - 8.0) / 2.0 - 0.5)
                * bd.Cylinder(radius=3.2, height=bridge_h - 8.0 + 1.0)
            )
            for py in (-12.0, 12.0)
        ]
    )

    # 5. Arc mounting holes / heat-set inserts on the Z_p = 0..9.0 web matching the arc's M3 pattern
    if station_type == "foot":
        # Matches the 2x2 foot_holes in arc_lower at X_world = 220.5, 232.5 (X_p = -49.5, -37.5)
        # and Z_world = 51.874, 60.874 (Y_p = +4.5, -4.5 when z_station = 56.374)
        arc_holes = bd.Compound(
            children=[
                bd.Pos(xp, yp, 0.0)
                * bd.Rot(180, 0, 0)
                * m3_heatset_cutter(depth=4.4)
                for xp in (-49.5, -37.5)
                for yp in (-4.5, 4.5)
            ]
        )
    elif station_type == "mid":
        # 2x M3 heat-set inserts on Z_p = 0 face at X_p = -29.5 (X_world = 240.5), Y_p = +/-6.0
        arc_holes = bd.Compound(
            children=[
                bd.Pos(-29.5, yp, 0.0)
                * bd.Rot(180, 0, 0)
                * m3_heatset_cutter(depth=4.4)
                for yp in (-6.0, 6.0)
            ]
        )
    else:
        # "splice": Matches the 4x M3 lap-splice holes uniting arc_lower and arc_upper at 32.0 deg!
        # In world coords around z_station = 277.90 mm, the 4 lap holes lie at:
        #   (-5.0, -4.0) -> (201.41, 271.01) -> X_p = -68.59, Y_p = +6.89
        #   (-5.0, +6.0) -> (196.11, 279.49) -> X_p = -73.89, Y_p = -1.59
        #   (+5.0, -4.0) -> (209.89, 276.31) -> X_p = -60.11, Y_p = +1.59
        #   (+5.0, +6.0) -> (204.59, 284.79) -> X_p = -65.41, Y_p = -6.89
        lap_pts = [
            (-68.59, 6.89),
            (-73.89, -1.59),
            (-60.11, 1.59),
            (-65.41, -6.89),
        ]
        arc_holes = bd.Compound(
            children=[
                bd.Pos(xp, yp, web_h / 2.0)
                * m3_clearance_cutter(web_h + 1.0, counterbore_depth=3.0)
                for xp, yp in lap_pts
            ]
        )

    result = body - col_holes - arc_holes
    result.label = "camera_boom_bracket"
    result.color = bd.Color(0.22, 0.25, 0.29)
    return result


@step(out="../STEP/camera_boom_bracket.step")
@stl(out="../STL/camera_boom_bracket.stl")
def camera_boom_bracket():
    return build_camera_boom_bracket("splice")


if __name__ == "__main__":
    camera_boom_bracket()
