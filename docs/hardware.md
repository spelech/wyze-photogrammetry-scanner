# Printing & Hardware Assembly Guide

## 1. Recommended PrusaSlicer Settings (Prusa MK3.5S)

Every STL in this project is designed to print **flat on the build plate with zero supports**.

- **Material:** Matte dark grey or black PETG / PLA (minimizes stray light reflections during scanning)
- **Layer Height:** `0.20 mm` Structural / Speed
- **Perimeters:** `4 perimeters` (ensures strong walls around the `Ø4.0 mm` M3 heat-set insert bosses)
- **Infill:** `25% Gyroid`
- **Supports:** **None required**
  - Orient `turntable_platter.stl` upside-down with the flat `Ø160 mm` face on the build sheet.

---

## 2. Wyze Cam v2 Macro Focus Prep (15 Minutes Total)

1. **Pop Off the Folding Grey Base:** Gently spread the hinge arms at the bottom of each Wyze Cam v2 to remove the folding grey stand, leaving the `50 × 50 × 56 mm` white cube.
2. **Unlock the M12 Lens:**
   - Pry off the black front lens ring bezel (held by 3 plastic clips).
   - Scrape away the tiny drop of factory hot glue on the M12 lens threads using an X-Acto blade.
   - Snap the black front bezel back on, slip your 3D-printed **`m12_focus_ring.stl`** onto the protruding lens barrel, and turn counter-clockwise ~1/3 turn as a starting point for `240 mm` macro focus.

---

## 3. Mechanical Rig Assembly

<div class="showcase-grid">
  <div class="showcase-card">
    <img src="/renders/assembly_iso.png" alt="Full Scanner Rig Isometric" />
    <div class="showcase-card-body">
      <h3>Complete Scanner Rig</h3>
      <p>Pan dock hub, radial distance arm, split vertical arc, and 5× camera cradles.</p>
    </div>
  </div>
  <div class="showcase-card">
    <img src="/renders/radial_arm_iso.png" alt="Radial Distance Arm" />
    <div class="showcase-card-body">
      <h3>Radial Distance Arm</h3>
      <p>Select 200 mm, 240 mm, or 280 mm working distance via M3 mounting holes.</p>
    </div>
  </div>
</div>

1. **Install M3 Heat-Set Inserts:** Press M3 brass inserts flush into all stepped `Ø4.0 mm` bores using a soldering iron at ~220°C (PLA) or ~250°C (PETG).
2. **Mount the Wyze Cam Pan Turntable:** Seat the stationary base of the Wyze Cam Pan into `pan_dock_base.stl` and snug the M3 pinch clamp, routing the Micro-USB cable through the rear slot.
3. **Seat the Ø160 mm Platter:** Slip `turntable_platter.stl` over the rotating head of the Wyze Cam Pan and secure with the 4× radial M3 set screws.
4. **Attach the ChArUco Mat:** Print [`charuco_platter_160mm.svg`](/downloads/calibration/charuco_platter_160mm.svg) at **100% / 1:1 scale**, verify the `50.0 mm` calibration bar with calipers, and place it over the two `Ø3.0 mm` registration pins on the platter.
5. **Assemble the Radial Arm & Vertical Arc:** Bolt `radial_arm.stl` into the Pan Dock dovetail, attach `arc_lower.stl` at your chosen working distance (`240 mm` default), and splice `arc_upper.stl` onto the top double-shear lap joint.
6. **Mount the 5× Camera Cradles:** Bolt `wyze_v2_cradle.stl` at the `10°`, `25°`, `40°`, `55°`, and `70°` stations, insert the 5 prepared Wyze Cam v2 units, and route Micro-USB power leads along the rear spine tie-downs.
