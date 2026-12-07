# Bill of Materials (BOM)

WyzeScan 3D is built around off-the-shelf Wyze cameras flashed with open-source **Thingino** firmware, standard **M3 socket-head cap screws**, and **M3 brass heat-set inserts**.

---

## 1. Cameras & Turntable Hardware

| Qty | Item | Role | Notes |
| :---: | :--- | :--- | :--- |
| **5** | Wyze Cam v2 | Multi-elevation 1080p imaging nodes | Pop off grey folding stand; unglue M12 lens for macro focus |
| **1** | Wyze Cam Pan v1 | Motorized 360° turntable base | Flashed with Thingino `wyze_cp1` for stepper control |
| **1** | FAT32 MicroSD Card | Single-card Thingino flasher | Reused sequentially across all 6 cameras |
| **6** | Micro-USB Power Cables + 5V USB Hub | Camera & turntable power | Standard 5V/1A per camera |

---

## 2. Fasteners & Heat-Set Inserts

All printed joints use **CNC-Kitchen / Voron-standard M3 brass heat-set inserts** (`Ø4.0 mm` bore, `Ø4.6 mm × 1.0 mm` entrance counterbore) so screws never thread directly into plastic.

| Qty | Hardware | Where Used |
| :---: | :--- | :--- |
| **52** | M3 Brass Heat-Set Inserts (`OD 4.6 mm × L 4.0–5.7 mm`) | Pan Dock (6), Platter (4), Radial Arm (8), Lower Arc (8), Upper Arc (6), 5× Cradles (15), 5× Focus Rings (5) |
| **52** | M3 Socket-Head Cap Screws (`M3×8` to `M3×20`) | Structural joints, cradle trunnions, focus ring pinch clamps |

---

## 3. 3D Printed Parts (Prusa MK3.5S Manifest)

| Qty | Part File | Bounding Box (mm) | M3 Inserts |
| :---: | :--- | :---: | :---: |
| **1** | [`pan_dock_base.stl`](/downloads/stl/pan_dock_base.stl) | `118.0 × 92.0 × 24.0` | 6 |
| **1** | [`turntable_platter.stl`](/downloads/stl/turntable_platter.stl) | `160.0 × 160.0 × 27.0` | 4 |
| **1** | [`radial_arm.stl`](/downloads/stl/radial_arm.stl) | `224.0 × 44.0 × 54.0` | 8 |
| **1** | [`arc_lower.stl`](/downloads/stl/arc_lower.stl) | `246.2 × 75.6 × 24.0` | 8 |
| **1** | [`arc_upper.stl`](/downloads/stl/arc_upper.stl) | `93.3 × 189.3 × 24.0` | 6 |
| **5** | [`wyze_v2_cradle.stl`](/downloads/stl/wyze_v2_cradle.stl) | `69.0 × 58.0 × 36.0` | 3 ea (15) |
| **5** | [`m12_focus_ring.stl`](/downloads/stl/m12_focus_ring.stl) | `34.4 × 28.0 × 7.0` | 1 ea (5) |

---

## 4. Calibration & Optional Lighting Accessories

- **Matte Sticker / Heavyweight Paper:** For printing [`charuco_platter_160mm.svg`](/downloads/calibration/charuco_platter_160mm.svg) at 1:1 scale.
- **Linear Polarizer Film (`52 × 52 mm`, optional):** Slides into the front filter slot of each `wyze_v2_cradle.stl` for cross-polarized specular-free scanning of glossy objects.
