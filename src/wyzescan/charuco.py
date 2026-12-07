"""Printable 160mm ChArUco turntable target generator & OpenCV metric pose/scale solver."""
from __future__ import annotations

import base64
from pathlib import Path
import cv2
import numpy as np


def get_charuco_dictionary_and_board(
    squares_x: int = 6,
    squares_y: int = 6,
    square_length_mm: float = 18.0,
    marker_length_mm: float = 13.5,
) -> tuple[cv2.aruco.Dictionary, cv2.aruco.CharucoBoard]:
    """Create the canonical ChArUco board used on the Ø160mm turntable platter.

    A 6x6 grid of 18.0mm squares is 108.0 x 108.0 mm (diagonal = 152.7 mm),
    which fits inside the Ø160mm platter alongside the two Ø3.0mm registration pins at Y=±72mm.
    """
    dictionary = cv2.aruco.getPredefinedDictionary(cv2.aruco.DICT_4X4_50)
    board = cv2.aruco.CharucoBoard(
        (squares_x, squares_y),
        square_length_mm,
        marker_length_mm,
        dictionary,
    )
    return dictionary, board


def render_charuco_board_png(
    pixels_per_mm: int = 10,
    squares_x: int = 6,
    squares_y: int = 6,
    square_length_mm: float = 18.0,
    marker_length_mm: float = 13.5,
) -> np.ndarray:
    """Render the ChArUco board to a grayscale numpy array."""
    _, board = get_charuco_dictionary_and_board(
        squares_x=squares_x,
        squares_y=squares_y,
        square_length_mm=square_length_mm,
        marker_length_mm=marker_length_mm,
    )
    board_w_mm = int(round(squares_x * square_length_mm))
    board_h_mm = int(round(squares_y * square_length_mm))
    img = board.generateImage(
        (board_w_mm * pixels_per_mm, board_h_mm * pixels_per_mm),
        marginSize=0,
        borderBits=1,
    )
    return img


def generate_charuco_platter_svg(
    out_svg: Path,
    diameter_mm: float = 160.0,
    square_length_mm: float = 18.0,
    marker_length_mm: float = 13.5,
) -> Path:
    """Generate a 1:1 true-millimeter printable SVG sheet for the Ø160mm Turntable Platter.

    Includes:
    - Outer Ø160.0mm cut circle
    - Center Ø4.0mm sight hole at (0, 0)
    - Two Ø3.2mm alignment pin holes at (0, -72.0mm) and (0, +72.0mm) matching `turntable_platter.stl`
    - Embedded high-DPI 6x6 ChArUco board (`18.0mm` squares, `13.5mm` ArUco markers)
    """
    board_img = render_charuco_board_png(
        pixels_per_mm=12,
        squares_x=6,
        squares_y=6,
        square_length_mm=square_length_mm,
        marker_length_mm=marker_length_mm,
    )
    ok, png_buf = cv2.imencode(".png", board_img)
    if not ok:
        raise RuntimeError("Failed to encode ChArUco board PNG")
    b64_png = base64.b64encode(png_buf.tobytes()).decode("ascii")

    margin_mm = 10.0
    page_w = diameter_mm + 2 * margin_mm
    page_h = diameter_mm + 2 * margin_mm
    cx = page_w / 2.0
    cy = page_h / 2.0
    board_span = 6.0 * square_length_mm  # 108.0 mm
    bx = cx - board_span / 2.0
    by = cy - board_span / 2.0

    svg_content = f"""<?xml version="1.0" encoding="UTF-8" standalone="no"?>
<svg xmlns="http://www.w3.org/2000/svg"
     width="{page_w:.1f}mm" height="{page_h:.1f}mm"
     viewBox="0 0 {page_w:.3f} {page_h:.3f}">
  <title>WyzeScan 3D 160mm ChArUco Calibration Platter Target (1:1 Scale)</title>
  <rect x="0" y="0" width="{page_w:.3f}" height="{page_h:.3f}" fill="#ffffff"/>
  <!-- Outer 160mm Platter Cut Circle -->
  <circle cx="{cx:.3f}" cy="{cy:.3f}" r="{diameter_mm / 2.0:.3f}"
          fill="#ffffff" stroke="#000000" stroke-width="0.4" stroke-dasharray="2,1"/>
  <!-- Embedded 6x6 ChArUco Board (108.0 x 108.0 mm) -->
  <image x="{bx:.3f}" y="{by:.3f}" width="{board_span:.3f}" height="{board_span:.3f}"
         href="data:image/png;base64,{b64_png}" image-rendering="pixelated"/>
  <!-- Registration Pin Holes at Y = +-72.0 mm (matching turntable_platter.stl) -->
  <circle cx="{cx:.3f}" cy="{cy - 72.0:.3f}" r="1.6" fill="#ffffff" stroke="#d00000" stroke-width="0.3"/>
  <circle cx="{cx:.3f}" cy="{cy + 72.0:.3f}" r="1.6" fill="#ffffff" stroke="#d00000" stroke-width="0.3"/>
  <!-- Center Sight Hole (Dia 4.0mm) -->
  <circle cx="{cx:.3f}" cy="{cy:.3f}" r="2.0" fill="#ffffff" stroke="#0066cc" stroke-width="0.3"/>
  <!-- Scale Verification Bar (50.0 mm) -->
  <line x1="{cx - 25.0:.3f}" y1="{cy + 64.0:.3f}" x2="{cx + 25.0:.3f}" y2="{cy + 64.0:.3f}"
        stroke="#000000" stroke-width="0.5"/>
  <text x="{cx:.3f}" y="{cy + 68.0:.3f}" font-family="monospace" font-size="2.8"
        text-anchor="middle" fill="#000000">SCALE CHECK: 50.0 mm (Sq=18.0mm, Mkr=13.5mm)</text>
</svg>
"""
    out_svg.parent.mkdir(parents=True, exist_ok=True)
    out_svg.write_text(svg_content, encoding="utf-8")
    return out_svg


def default_wyze_v2_intrinsics(width: int = 1920, height: int = 1080) -> tuple[np.ndarray, np.ndarray]:
    """Return nominal camera matrix K and distortion coefficients for Wyze Cam v2 (f ~ 2.8mm / 110 deg FOV)."""
    fx = fy = 1150.0 * (width / 1920.0)
    cx = width / 2.0
    cy = height / 2.0
    k_mat = np.array([[fx, 0.0, cx], [0.0, fy, cy], [0.0, 0.0, 1.0]], dtype=np.float64)
    dist = np.zeros((5, 1), dtype=np.float64)
    return k_mat, dist


def detect_charuco_pose_and_mask(
    image_bgr: np.ndarray,
    camera_matrix: np.ndarray | None = None,
    dist_coeffs: np.ndarray | None = None,
    platter_radius_mm: float = 80.0,
    cylinder_height_mm: float = 140.0,
) -> dict:
    """Detect the ChArUco platter in `image_bgr`, solve metric extrinsics (R, t in mm), and build foreground mask."""
    h, w = image_bgr.shape[:2]
    k_mat, dist = default_wyze_v2_intrinsics(w, h)
    if camera_matrix is not None:
        k_mat = camera_matrix
    if dist_coeffs is not None:
        dist = dist_coeffs

    gray = cv2.cvtColor(image_bgr, cv2.COLOR_BGR2GRAY) if image_bgr.ndim == 3 else image_bgr
    _, board = get_charuco_dictionary_and_board()
    detector = cv2.aruco.CharucoDetector(board)
    charuco_corners, charuco_ids, marker_corners, marker_ids = detector.detectBoard(gray)

    num_corners = 0 if charuco_ids is None else len(charuco_ids)
    if charuco_ids is None or num_corners < 6:
        return {
            "pose_valid": False,
            "num_corners": num_corners,
            "rvec": None,
            "tvec_mm": None,
            "cam_to_world_4x4": None,
            "foreground_mask": np.ones((h, w), dtype=np.uint8) * 255,
        }

    obj_pts, img_pts = board.matchImagePoints(charuco_corners, charuco_ids)
    # Center the board coordinates at the center of the 6x6 board (54.0, 54.0, 0.0)
    board_center_offset = np.array([[54.0, 54.0, 0.0]], dtype=np.float32)
    obj_pts_centered = obj_pts.reshape(-1, 3) - board_center_offset

    ok, rvec, tvec = cv2.solvePnP(
        obj_pts_centered,
        img_pts.reshape(-1, 2),
        k_mat,
        dist,
        flags=cv2.SOLVEPNP_ITERATIVE,
    )
    if not ok:
        return {
            "pose_valid": False,
            "num_corners": num_corners,
            "rvec": None,
            "tvec_mm": None,
            "cam_to_world_4x4": None,
            "foreground_mask": np.ones((h, w), dtype=np.uint8) * 255,
        }

    rot_mat, _ = cv2.Rodrigues(rvec)
    # World-to-camera is [R | t]; Camera-to-world is [R^T | -R^T * t]
    c2w = np.eye(4, dtype=np.float64)
    c2w[:3, :3] = rot_mat.T
    c2w[:3, 3] = (-rot_mat.T @ tvec).ravel()

    # Build a 3D cylindrical bounding volume above the platter (R=platter_radius_mm, Z=0..-cylinder_height_mm)
    # and project its convex hull onto the image to mask out the stationary room background!
    angles = np.linspace(0.0, 2.0 * np.pi, 36, endpoint=False)
    ring_bottom = np.stack(
        [platter_radius_mm * np.cos(angles), platter_radius_mm * np.sin(angles), np.zeros_like(angles)],
        axis=-1,
    )
    ring_top = np.stack(
        [
            platter_radius_mm * np.cos(angles),
            platter_radius_mm * np.sin(angles),
            np.full_like(angles, -cylinder_height_mm),
        ],
        axis=-1,
    )
    cyl_pts_3d = np.vstack([ring_bottom, ring_top]).astype(np.float32)
    proj_2d, _ = cv2.projectPoints(cyl_pts_3d, rvec, tvec, k_mat, dist)
    hull = cv2.convexHull(proj_2d.reshape(-1, 2).astype(np.int32))
    mask = np.zeros((h, w), dtype=np.uint8)
    cv2.fillConvexPoly(mask, hull, 255)

    return {
        "pose_valid": True,
        "num_corners": int(num_corners),
        "rvec": rvec.ravel().tolist(),
        "tvec_mm": tvec.ravel().tolist(),
        "cam_to_world_4x4": c2w.tolist(),
        "foreground_mask": mask,
    }
