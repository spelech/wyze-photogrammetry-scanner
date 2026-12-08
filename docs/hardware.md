# Printing & Hardware Assembly Guide

## 1. Choose Your Hardware Variation

| Variation | Best For | Key Hardware |
| :--- | :--- | :--- |
| **2020 Extrusion Hardware Rig (`turntable_v2`)** | Maximum rigidity, repeatability, direct-drive NEMA 17 precision | 20×20 mm McMaster T-slot rails, `6031K16` slew bearing, `6627T91` NEMA 17, Mean Well `RD-50B`, ESP32/Pico W |
| **Compact Printed Rig (`wyze_scanner_assembly`)** | Lowest cost, fastest weekend build with zero aluminum framing | Stock Wyze Cam Pan v1 turntable + 7 zero-support printed parts + M3 hardware |

---

## 2. Recommended PrusaSlicer Settings (Prusa MK3.5S)

Every STL in both variations is designed to print **flat on the build plate with zero supports**.

- **Material:** Matte dark grey or black PETG / PLA (minimizes stray light reflections during scanning)
- **Layer Height:** `0.20 mm` Structural / Speed
- **Perimeters:** `4 perimeters` (ensures strong walls around M3 heat-set insert bosses)
- **Infill:** `25% Gyroid`
- **Supports:** **None required**
  - Orient `turntable_platter.stl` and `platter_v2.stl` upside-down with the flat `Ø160 mm` face on the build sheet.

---

## 3. Wyze Cam v2 Macro Focus Prep (15 Minutes Total)

1. **Pop Off the Folding Grey Base:** Gently spread the hinge arms at the bottom of each Wyze Cam v2 to remove the folding grey stand, leaving the `50 × 50 × 56 mm` white cube.
2. **Unlock the M12 Lens:**
   - Pry off the black front lens ring bezel (held by 3 plastic clips).
   - Scrape away the tiny drop of factory hot glue on the M12 lens threads using an X-Acto blade.
   - Snap the black front bezel back on, slip your 3D-printed **`m12_focus_ring.stl`** onto the protruding lens barrel, and turn counter-clockwise ~1/3 turn as a starting point for `200–240 mm` macro focus.

---

## 4. Variation A: 2020 Extrusion Hardware Assembly (`turntable_v2`)

<div class="showcase-grid">
  <div class="showcase-card">
    <img src="/renders/turntable_v2_iso.png" alt="2020 Extrusion Rig Isometric" />
    <div class="showcase-card-body">
      <h3>Option C: Direct-Bolted 2020 Arch</h3>
      <p>3× 6" 2020 rails joined by printed arch knuckles with direct M3 T-nut camera mounting.</p>
    </div>
  </div>
  <div class="showcase-card">
    <img src="/renders/turntable_v2_front.png" alt="2020 Extrusion Rig Front View" />
    <div class="showcase-card-body">
      <h3>NEMA 17 + 6031K16 Slew Bearing Base</h3>
      <p>Direct-drive platter_v2 keyed via 9506T2 shaft collar on a 200 lb rated slew bearing.</p>
    </div>
  </div>
</div>

1. **Assemble the 2020 T-Base:** Join the two 1-ft `5537T228` rails using the `5537T282` tee bracket and `5537T498` gusset brackets, then attach the 6" `5537T011` rear arch crossbar.
2. **Mount the Turntable & Bearing:** Install 4× M3 heat-set inserts into `turntable_base.stl`, mount the `6627T91` NEMA 17 stepper and `6031K16` slew bearing, and bolt the base onto the 2020 spine with M5 drop-in T-nuts (`5278N44`).
3. **Key the Platter:** Clamp the `9506T2` shaft collar onto the NEMA 17 shaft, seat `platter_v2.stl` over the collar and bearing inner plate with 4× M3×12 screws, and attach the 1:1 [`charuco_platter_160mm.svg`](/downloads/calibration/charuco_platter_160mm.svg) mat.
4. **Build the 3-Segment 2020 Arch:** Join the three 6" `5537T011` arch rails using the three `arch_knuckle.stl` gusset plates (`0°`, `40°`, `78°`) and M5 T-nuts.
5. **Install Electronics Bay & Cradles:** Bolt `electronics_bay.stl` (Mean Well `RD-50B` + ESP32/Pico W + A4988/TMC2209) to the center spine, bolt the 5× `wyze_v2_cradle.stl` units directly into the `+Y` T-slot using `5278N42` M3 T-nuts, and route USB cables through the `5537T851` rail clips.

---

## 5. Variation B: Compact Printed Rig Assembly (`wyze_scanner_assembly`)

<div class="showcase-grid">
  <div class="showcase-card">
    <img src="/renders/assembly_iso.png" alt="Compact Printed Rig Isometric" />
    <div class="showcase-card-body">
      <h3>Complete Printed Rig</h3>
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

1. **Install M3 Heat-Set Inserts:** Press M3 brass inserts flush into all stepped `Ø4.0 mm` bores.
2. **Mount the Wyze Cam Pan Turntable:** Seat the stationary base of the Wyze Cam Pan into `pan_dock_base.stl` and snug the M3 pinch clamp, routing the Micro-USB cable through the rear slot.
3. **Seat the Ø160 mm Platter & ChArUco Mat:** Slip `turntable_platter.stl` over the rotating head of the Wyze Cam Pan, secure with 4× radial M3 screws, and place [`charuco_platter_160mm.svg`](/downloads/calibration/charuco_platter_160mm.svg) over the `Ø3.0 mm` registration pins.
4. **Assemble the Radial Arm & Split Vertical Arc:** Bolt `radial_arm.stl` into the Pan Dock dovetail, attach `arc_lower.stl` (`10°`, `25°`, `40°`), splice `arc_upper.stl` (`55°`, `70°`), and mount the 5× `wyze_v2_cradle.stl` cradles.
