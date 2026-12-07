"""Full WyzeScan 3D Mechanical Rig Assembly (`wyze_scanner_assembly.py`).

Composes all 7 3D-printed modules in their assembled world coordinates alongside
reference visual models of the Wyze Cam Pan v1 (turntable) and 5x bare Wyze Cam v2
units aimed at the platter center from 10°, 25°, 40°, 55°, and 70° elevation angles.
"""
from __future__ import annotations

import math
from cadgen import build123d as bd
from cadgen import glb, step

from arc_lower import arc_lower
from arc_upper import arc_upper
from lib.hardware import (
    ARC_RADIUS,
    CAMERA_ANGLES_LOWER,
    CAMERA_ANGLES_UPPER,
    CAM_PAN_BASE_R,
    CAM_PAN_BASE_W,
    CAM_PAN_TOTAL_H,
    PLATTER_TOP_Z,
    WYZE_V2_CUBE_D,
    WYZE_V2_CUBE_H,
    WYZE_V2_CUBE_W,
    rounded_rect_prism,
)
from m12_focus_ring import m12_focus_ring
from pan_dock_base import pan_dock_base
from radial_arm import radial_arm
from turntable_platter import turntable_platter
from wyze_v2_cradle import wyze_v2_cradle


def _reference_wyze_cam_pan() -> bd.Shape:
    body = bd.Pos(0, 0, 7.5) * rounded_rect_prism(
        CAM_PAN_BASE_W - 0.4, CAM_PAN_BASE_W - 0.4, CAM_PAN_TOTAL_H, corner_r=CAM_PAN_BASE_R
    )
    body.label = "ref_wyze_cam_pan"
    body.color = bd.Color(0.92, 0.92, 0.94)
    return body


def _reference_wyze_v2_cube() -> bd.Shape:
    # Oriented in the cradle's local frame (Z=4..60 is front-to-back of camera cube, lens at +Z=60 pointing inward)
    cube = bd.Pos(0, 0, 4.0) * rounded_rect_prism(
        WYZE_V2_CUBE_W, WYZE_V2_CUBE_D, WYZE_V2_CUBE_H, corner_r=6.5
    )
    lens = bd.Pos(0, 0, 4.0 + WYZE_V2_CUBE_H + 3.0) * bd.Cylinder(radius=7.0, height=6.0)
    cam = cube + lens
    cam.color = bd.Color(0.93, 0.93, 0.95)
    return cam


@step(out="../STEP/wyze_scanner_assembly.step")
@glb(out="../GLB/wyze_scanner_assembly.glb")
def wyze_scanner_assembly():
    dock = pan_dock_base()
    dock_placed = dock.moved(bd.Location((0.0, 0.0, 0.0)))
    dock_placed.label = "pan_dock_base"

    cam_pan_ref = _reference_wyze_cam_pan()

    platter = turntable_platter()
    platter_placed = platter.moved(bd.Location((0.0, 0.0, PLATTER_TOP_Z - 25.0)))
    platter_placed.label = "turntable_platter"

    arm = radial_arm()
    arm_placed = arm.moved(bd.Location((48.0, 0.0, 0.0)))
    arm_placed.label = "radial_arm"

    # Place Lower Arc in the vertical XZ plane centered on (0, 0, PLATTER_TOP_Z):
    # Note: `arc_lower` was rotated -85° around local Z for optimal 250mm X-axis bed packing, so we un-rotate +85° around local Z first!
    lower = arc_lower()
    lower_loc = (
        bd.Pos(ARC_RADIUS, 12.0, PLATTER_TOP_Z)
        * bd.Rot(90.0, 0.0, 0.0)
        * bd.Rot(0.0, 0.0, 85.0)
    )
    lower_placed = lower.moved(lower_loc)
    lower_placed.label = "arc_lower"

    # Place Upper Arc in the vertical XZ plane (rotated by +30° around the arc center)
    upper = arc_upper()
    upper_loc = (
        bd.Pos(0.0, 12.0, PLATTER_TOP_Z)
        * bd.Rot(0.0, -30.0, 0.0)
        * bd.Pos(ARC_RADIUS, 0.0, 0.0)
        * bd.Rot(90.0, 0.0, 0.0)
    )
    upper_placed = upper.moved(upper_loc)
    upper_placed.label = "arc_upper"

    cradle_proto = wyze_v2_cradle()
    ring_proto = m12_focus_ring()
    cam_proto = _reference_wyze_v2_cube()

    children = [
        dock_placed,
        cam_pan_ref,
        platter_placed,
        arm_placed,
        lower_placed,
        upper_placed,
    ]

    all_angles = list(CAMERA_ANGLES_LOWER) + list(CAMERA_ANGLES_UPPER)
    for idx, deg in enumerate(all_angles, start=1):
        rad = math.radians(deg)
        # Position on the inner side of the vertical arc aiming inward toward (0, 0, PLATTER_TOP_Z)
        r_cam = ARC_RADIUS - 38.0
        cx = r_cam * math.cos(rad)
        cz = PLATTER_TOP_Z + r_cam * math.sin(rad)

        # Orient cradle so its +Z axis (where the camera lens emerges at Z=+60) points INWARD
        # toward the platter origin (0, 0, PLATTER_TOP_Z):
        # Rotating by -(90 + deg) about Y points local +Z along (-cos(deg), 0, -sin(deg))!
        aim_loc = (
            bd.Pos(cx, 0.0, cz)
            * bd.Rot(0.0, -(90.0 + deg), 0.0)
            * bd.Pos(0.0, 0.0, -30.0)
        )

        cradle_inst = cradle_proto.moved(aim_loc)
        cradle_inst.label = f"wyze_v2_cradle_{idx}_{int(deg)}deg"
        children.append(cradle_inst)

        cam_inst = cam_proto.moved(aim_loc)
        cam_inst.label = f"ref_wyze_v2_cam_{idx}"
        children.append(cam_inst)

        ring_loc = aim_loc * bd.Pos(0.0, 0.0, 60.0)
        ring_inst = ring_proto.moved(ring_loc)
        ring_inst.label = f"m12_focus_ring_{idx}"
        children.append(ring_inst)

    assy = bd.Compound(children=children, label="wyze_scanner_assembly")
    return assy


if __name__ == "__main__":
    wyze_scanner_assembly()
