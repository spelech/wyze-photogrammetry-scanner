"""Shared parametric CAD library for WyzeScan 3D mechanical rig."""
from __future__ import annotations

import math
from cadgen import build123d as bd

# Prusa MK3.5S Max Build Volume (mm)
PRUSA_MK35S_MAX_X = 250.0
PRUSA_MK35S_MAX_Y = 210.0
PRUSA_MK35S_MAX_Z = 210.0

# Fastener & CNC-Kitchen / Voron M3 Brass Heat-Set Insert Constants (mm)
M3_CLEARANCE_D = 3.4
M3_HEAD_CBORE_D = 6.2
M3_INSERT_BORE_D = 4.0
M3_INSERT_LEAD_D = 4.6
M3_INSERT_LEAD_H = 1.0
M3_INSERT_DEPTH = 6.0

# Wyze Cam Pan v1 Reference Geometry (mm)
# Stationary lower base below the horizontal pan split line (Z=0..18mm)
CAM_PAN_BASE_W = 60.2
CAM_PAN_BASE_R = 12.5
CAM_PAN_CLAMP_H = 16.5
CAM_PAN_TOTAL_H = 127.5
# Rotating upper head sleeve zone
CAM_PAN_HEAD_W = 60.4
CAM_PAN_HEAD_R = 12.6
CAM_PAN_CROWN_ENGAGE_H = 20.0

# Wyze Cam v2 Bare Cube Reference Geometry (grey folding base removed) (mm)
WYZE_V2_CUBE_W = 50.0
WYZE_V2_CUBE_D = 50.0
WYZE_V2_CUBE_H = 56.0
WYZE_V2_POCKET_W = 50.4
WYZE_V2_POCKET_D = 50.4
WYZE_V2_CORNER_R = 6.5
WYZE_V2_M12_BARREL_D = 14.2

# Scanner Optical & Arc Geometry (mm & degrees)
PLATTER_DIAMETER = 160.0
PLATTER_THICKNESS = 5.0
PLATTER_TOP_Z = 138.0  # Height of scanning platter surface above table datum Z=0
ARC_RADIUS = 240.0     # Nominal radial distance from platter center to arc mounting rail
RADIAL_DISTANCES = (200.0, 240.0, 280.0)
CAMERA_ANGLES_LOWER = (10.0, 25.0)
CAMERA_ANGLES_UPPER = (40.0, 55.0, 70.0)
ARC_SPLIT_ANGLE = 32.0


def rounded_rect_prism(width: float, depth: float, height: float, corner_r: float) -> bd.Shape:
    """Create a centered XY extruded rounded rectangle prism from Z=0 to Z=height."""
    sk = bd.RectangleRounded(width, depth, corner_r)
    solid = bd.extrude(sk, amount=height)
    return solid


def m3_heatset_cutter(depth: float = M3_INSERT_DEPTH) -> bd.Shape:
    """Create a cutter for an M3 brass heat-set insert extending from Z=0 to Z=-depth.

    Top entrance sits at Z=0 with a Ø4.6mm x 1.0mm lead-in counterbore and a Ø4.0mm main bore.
    """
    main_bore = bd.Pos(0, 0, -depth / 2.0) * bd.Cylinder(
        radius=M3_INSERT_BORE_D / 2.0,
        height=depth + 0.4,
    )
    lead_in = bd.Pos(0, 0, -M3_INSERT_LEAD_H / 2.0) * bd.Cylinder(
        radius=M3_INSERT_LEAD_D / 2.0,
        height=M3_INSERT_LEAD_H + 0.2,
    )
    return main_bore + lead_in


def m3_clearance_cutter(length: float, counterbore_depth: float = 0.0) -> bd.Shape:
    """Create an M3 clearance hole cutter centered on Z=0 of total `length`."""
    hole = bd.Cylinder(radius=M3_CLEARANCE_D / 2.0, height=length + 1.0)
    if counterbore_depth > 0.0:
        cbore = bd.Pos(0, 0, (length / 2.0) - (counterbore_depth / 2.0)) * bd.Cylinder(
            radius=M3_HEAD_CBORE_D / 2.0,
            height=counterbore_depth + 0.5,
        )
        hole = hole + cbore
    return hole


def annular_sector_prism(
    r_inner: float,
    r_outer: float,
    start_deg: float,
    span_deg: float,
    height: float,
) -> bd.Shape:
    """Create a true bounded annular sector prism from Z=0 to Z=height centered at (0,0)."""
    profile = bd.Pos(r_inner, 0.0, 0.0) * bd.Rectangle(
        r_outer - r_inner, height, align=(bd.Align.MIN, bd.Align.MIN)
    )
    xz_profile = bd.Plane.XZ * profile
    revolved = bd.revolve(xz_profile, axis=bd.Axis.Z, revolution_arc=span_deg)
    return bd.Rot(0.0, 0.0, start_deg) * revolved


def arc_point_xz(angle_deg: float, radius: float = ARC_RADIUS) -> tuple[float, float]:
    """Return (X, Z_rel) on the vertical camera arc relative to platter center (0, 0)."""
    rad = math.radians(angle_deg)
    return (radius * math.cos(rad), radius * math.sin(rad))
