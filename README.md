# WyzeScan 3D: Multi-Camera Wyze Cam v2 & Cam Pan 3D Scanner

[![Documentation](https://img.shields.io/badge/docs-VitePress%20Showcase-3b82f6)](https://spelech.github.io/wyze-photogrammetry-scanner/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

Turn **5x Wyze Cam v2** units + **1x Wyze Cam Pan v1** into a computer-controlled, metric-calibrated multi-angle 3D scanner powered by your **Prusa MK3.5S** and **NVIDIA CUDA / COLMAP**.

**[View the Interactive Docs, Bill of Materials & STL/STEP Downloads →](https://spelech.github.io/wyze-photogrammetry-scanner/)**

---

## 1. 3D CAD Models & Prusa MK3.5S Print Manifest

Every part is authored in parametric `build123d` (`cadgen==0.7.21`) under [`cad/src/`](cad/src/) and verified by [`cad/checks/check_all_cad.py`](cad/checks/check_all_cad.py) to print flat on the **Prusa MK3.5S (`250 × 210 × 210 mm`)** build sheet with **zero supports** using standard **M3 screws** and **M3 brass heat-set inserts** (`Ø4.0 mm` bore with `Ø4.6 mm × 1.0 mm` entrance counterbore).

| Part | STEP File | STL / GLB File | Bounding Box (mm) | Qty | M3 Heat-Set Inserts |
| :--- | :--- | :--- | :---: | :---: | :---: |
| **Full Scanner Assembly** | [`wyze_scanner_assembly.step`](cad/STEP/wyze_scanner_assembly.step) | [`wyze_scanner_assembly.glb`](cad/GLB/wyze_scanner_assembly.glb) | `344.0 × 160.0 × 381.5` | — | — |
| **1. Pan Dock Base** | [`pan_dock_base.step`](cad/STEP/pan_dock_base.step) | [`pan_dock_base.stl`](cad/STL/pan_dock_base.stl) | `118.0 × 92.0 × 24.0` | 1 | 6× M3 |
| **2. Turntable Platter** | [`turntable_platter.step`](cad/STEP/turntable_platter.step) | [`turntable_platter.stl`](cad/STL/turntable_platter.stl) | `160.0 × 160.0 × 27.0` | 1 | 4× M3 |
| **3. Radial Distance Arm** | [`radial_arm.step`](cad/STEP/radial_arm.step) | [`radial_arm.stl`](cad/STL/radial_arm.stl) | `224.0 × 44.0 × 54.0` | 1 | 8× M3 |
| **4. Lower Vertical Arc** | [`arc_lower.step`](cad/STEP/arc_lower.step) | [`arc_lower.stl`](cad/STL/arc_lower.stl) | `246.2 × 75.6 × 24.0` | 1 | 8× M3 |
| **5. Upper Vertical Arc** | [`arc_upper.step`](cad/STEP/arc_upper.step) | [`arc_upper.stl`](cad/STL/arc_upper.stl) | `93.3 × 189.3 × 24.0` | 1 | 6× M3 |
| **6. Wyze Cam v2 Cradle** | [`wyze_v2_cradle.step`](cad/STEP/wyze_v2_cradle.step) | [`wyze_v2_cradle.stl`](cad/STL/wyze_v2_cradle.stl) | `69.0 × 58.0 × 36.0` | 5 | 3× M3 ea (15) |
| **7. M12 Macro Focus Ring** | [`m12_focus_ring.step`](cad/STEP/m12_focus_ring.step) | [`m12_focus_ring.stl`](cad/STL/m12_focus_ring.stl) | `34.4 × 28.0 × 7.0` | 5 | 1× M3 ea (5) |

### Recommended PrusaSlicer Settings (Prusa MK3.5S)
- **Material:** PETG or PLA (Matte dark grey/black recommended for structural parts to minimize stray light reflections)
- **Layer Height:** `0.20 mm` Structural / Speed
- **Perimeters:** `4 perimeters` (ensures thick walls around the Ø4.0mm M3 brass heat-set insert bosses)
- **Infill:** `25% Gyroid`
- **Supports:** **None required** (orient `turntable_platter.stl` upside-down with the flat `Ø160mm` face on the build plate)

---

## 2. Wyze Cam v2 Hardware Prep (15 Minutes Total)

1. **Pop Off the Folding Grey Base:** Gently spread the hinge arms at the bottom of each Wyze Cam v2 to pop out the folding grey stand, leaving the clean `50 × 50 × 56 mm` white cube.
2. **Unlock Macro Focus on the M12 Lens:**
   - Pry off the black front lens ring bezel (held by 3 plastic clips).
   - Scrape away the tiny drop of factory hot glue on the M12 lens threads using an X-Acto blade.
   - Snap the black front bezel back on, slip your 3D-printed **`m12_focus_ring.stl`** onto the protruding lens barrel, and turn counter-clockwise ~1/3 turn to focus at `240 mm` (platter center).

---

## 3. Single-MicroSD Thingino Flashing & Provisioning

Generate your Wi-Fi auto-provisioning bundle for all 5 cameras + the Wyze Cam Pan turntable:

```bash
git clone https://github.com/spelech/wyze-photogrammetry-scanner.git
cd wyze-photogrammetry-scanner
uv run wyzescan provision-sd --ssid "Your24GHzWiFi" --password "YourPassword" --out-dir provision/sd_card
```

1. Download the `Thingino` autoinstall images for `wyze_c2` (Wyze Cam v2) and `wyze_cp1` (Wyze Cam Pan v1).
2. Using a single FAT32 MicroSD card, copy `demo.bin` and the corresponding `thingino-camX.env` (renamed to `uEnv.txt`) onto the card.
3. Hold the `SETUP` button while plugging in Micro-USB power for 6 seconds; wait 90 seconds for internal NOR flash programming to complete, then move the same SD card to the next camera.

---

## 4. Calibrating Focus & Running Your First 3D Scan

1. **Print the 1:1 Scale ChArUco Platter Mat:**
   - Print [`calibration/charuco_platter_160mm.svg`](calibration/charuco_platter_160mm.svg) at **100% / 1:1 scale** on matte paper/sticker stock (verify the `50.0 mm` scale check bar with calipers) and place it over the two `Ø3.0 mm` registration pins on `turntable_platter.stl`.
2. **Dial in Razor-Sharp M12 Focus Across All 5 Cameras:**
   ```bash
   uv run wyzescan focus-assist --config config/scanner.yaml
   ```
   Twist each camera's 3D-printed M12 focus gear ring until all 5 rows show `LOCKED / SHARP`.
3. **Run an Automated 30-Step (150-Photo) Scan:**
   ```bash
   uv run wyzescan scan --scan-dir scans/object_01 --steps 30 --config config/scanner.yaml
   ```
   - Locks exposure, ISO 100, white balance, and disables `sinter/temper` denoising on all 5 cameras.
   - Steps the Wyze Cam Pan by `12.0°` × 30 steps, captures 5 parallel 1080p stills per step (`150` images total), solves exact metric millimeter camera poses & foreground masks from the ChArUco platter, and automatically rewinds the turntable `-360°` back to home.
4. **Reconstruct on Your RTX 4070 Ti Super:**
   ```bash
   # Generate CUDA COLMAP script + Nerfstudio transforms.json (add --execute-colmap to run immediately)
   uv run wyzescan reconstruct --scan-dir scans/object_01 --execute-colmap
   ```
