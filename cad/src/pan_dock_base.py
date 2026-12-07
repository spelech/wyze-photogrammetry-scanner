"""Part 1: Wyze Cam Pan Dock & Anti-Rotation Base (`pan_dock_base.py`).

Clamps the stationary bottom 16.5mm of the Wyze Cam Pan v1 (60.2x60.2mm rounded square)
with M3 heat-set pinch clamps, rear Micro-USB cable channel, bottom 1/4"-20 / M3 retention
hole, and a front M3 heat-set tongue receiver for the Radial Distance Arm.
"""
from __future__ import annotations

from cadgen import build123d as bd
from cadgen import step, stl

from lib.hardware import (
    CAM_PAN_BASE_R,
    CAM_PAN_BASE_W,
    CAM_PAN_CLAMP_H,
    M3_CLEARANCE_D,
    m3_clearance_cutter,
    m3_heatset_cutter,
    rounded_rect_prism,
)

DOCK_OUTER_W = 92.0
DOCK_OUTER_Y = 92.0
DOCK_FLOOR_H = 7.5
DOCK_TOTAL_H = DOCK_FLOOR_H + CAM_PAN_CLAMP_H  # 24.0 mm
ARM_TONGUE_X = 34.0
ARM_TONGUE_Y = 44.0
ARM_TONGUE_H = 18.0


def build_pan_dock_base() -> bd.Shape:
    # Main octagonal/rounded base block centered at (0,0), Z=0..24mm
    hub = rounded_rect_prism(DOCK_OUTER_W, DOCK_OUTER_Y, DOCK_TOTAL_H, corner_r=14.0)

    # Front radial boss (+X direction) extending from X=36 to X=72, Y=-22..+22, Z=0..18
    front_boss = bd.Pos(54.0, 0.0, ARM_TONGUE_H / 2.0) * bd.Box(
        36.0, ARM_TONGUE_Y, ARM_TONGUE_H
    )
    body = hub + front_boss

    # Pocket for Wyze Cam Pan stationary base (Z = DOCK_FLOOR_H .. DOCK_TOTAL_H + 1)
    pan_pocket = bd.Pos(0.0, 0.0, DOCK_FLOOR_H) * rounded_rect_prism(
        CAM_PAN_BASE_W, CAM_PAN_BASE_W, CAM_PAN_CLAMP_H + 2.0, corner_r=CAM_PAN_BASE_R
    )

    # Bottom 1/4"-20 (6.5mm clearance) + counterbore for optional tripod screw lock
    tripod_hole = bd.Pos(0.0, 0.0, DOCK_FLOOR_H / 2.0) * bd.Cylinder(
        radius=3.35, height=DOCK_FLOOR_H + 2.0
    )
    tripod_cbore = bd.Pos(0.0, 0.0, 2.0) * bd.Cylinder(radius=7.0, height=4.0)

    # Rear Micro-USB power cord exit channel (-X side, X=-46..0, Y=-8..+8, Z=DOCK_FLOOR_H..DOCK_TOTAL_H+1)
    usb_channel = bd.Pos(-32.0, 0.0, DOCK_FLOOR_H + (CAM_PAN_CLAMP_H / 2.0)) * bd.Box(
        36.0, 16.0, CAM_PAN_CLAMP_H + 2.0
    )

    # Rear flex-slit pinch slot (-X side, Y=-1.5..+1.5) + transverse M3 pinch bolt + M3 heat-set insert
    # Side M3 set-screw heat-set inserts on +Y and -Y walls to lightly clamp the Cam Pan base
    side_insert_pos_y = (
        bd.Pos(0.0, DOCK_OUTER_Y / 2.0, DOCK_FLOOR_H + 8.5)
        * bd.Rot(90, 0, 0)
        * m3_heatset_cutter(depth=7.0)
    )
    side_thru_pos_y = (
        bd.Pos(0.0, DOCK_OUTER_Y / 4.0, DOCK_FLOOR_H + 8.5)
        * bd.Rot(90, 0, 0)
        * bd.Cylinder(radius=M3_CLEARANCE_D / 2.0, height=DOCK_OUTER_Y / 2.0)
    )
    side_insert_neg_y = (
        bd.Pos(0.0, -DOCK_OUTER_Y / 2.0, DOCK_FLOOR_H + 8.5)
        * bd.Rot(-90, 0, 0)
        * m3_heatset_cutter(depth=7.0)
    )
    side_thru_neg_y = (
        bd.Pos(0.0, -DOCK_OUTER_Y / 4.0, DOCK_FLOOR_H + 8.5)
        * bd.Rot(-90, 0, 0)
        * bd.Cylinder(radius=M3_CLEARANCE_D / 2.0, height=DOCK_OUTER_Y / 2.0)
    )

    # Front Radial Arm mating socket: recessed mortise slot (X=56..73, Y=-14..+14, Z=6..18)
    arm_slot = bd.Pos(60.0, 0.0, 12.5) * bd.Box(26.0, 28.4, 13.0)

    # 4x Vertical M3 heat-set inserts inside the front radial boss floor/rails for bolting Radial Arm
    arm_inserts = bd.Compound(
        children=[
            bd.Pos(dx, dy, ARM_TONGUE_H) * m3_heatset_cutter(depth=8.0)
            for dx in (44.0, 64.0)
            for dy in (-18.0, 18.0)
        ]
    )

    # 4x Corner M3 mounting ears / rubber feet holes
    corner_holes = bd.Compound(
        children=[
            bd.Pos(cx, cy, DOCK_TOTAL_H / 2.0) * m3_clearance_cutter(DOCK_TOTAL_H, counterbore_depth=3.0)
            for cx in (-36.0, 36.0)
            for cy in (-36.0, 36.0)
        ]
    )

    result = (
        body
        - pan_pocket
        - tripod_hole
        - tripod_cbore
        - usb_channel
        - side_insert_pos_y
        - side_thru_pos_y
        - side_insert_neg_y
        - side_thru_neg_y
        - arm_slot
        - arm_inserts
        - corner_holes
    )
    result.label = "pan_dock_base"
    result.color = bd.Color(0.18, 0.20, 0.23)
    return result


@step(out="../STEP/pan_dock_base.step")
@stl(out="../STL/pan_dock_base.stl")
def pan_dock_base():
    return build_pan_dock_base()


if __name__ == "__main__":
    pan_dock_base()
