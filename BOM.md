# WyzeScan 3D — Verified Master Bill of Materials (3-Way Architecture Comparison)

Generated deterministically by [`cad/src/lib/bom.py`](cad/src/lib/bom.py) from the verified [`turntable_v2.py`](cad/src/turntable_v2.py) assembly (Option C: Direct-Bolted 2020 Arch without Pivot/Rotation Hardware), [`turntable_v2_printed_arc.py`](cad/src/turntable_v2_printed_arc.py) (Option B: Full Printed Circular Arc), and [`turntable_v2_3seg.py`](cad/src/turntable_v2_3seg.py) (Option A: Full McMaster Pivot Arch).

## 1. Three-Way Architecture Comparison

| Feature / Metric | **Option C: 2020 Arch, No Pivots (`turntable_v2.py`)** | **Option B: Printed Arc (`turntable_v2_printed_arc.py`)** | **Option A: 2020 Pivot Arch (`turntable_v2_3seg.py`)** |
| :--- | :--- | :--- | :--- |
| **Camera Arch Structure** | **3×** `6"` McMaster `5537T011` 2020 rails joined by **3×** tiny `8g` printed [`arch_knuckle.py`](cad/src/arch_knuckle.py) gussets (`0°, 40°, 78°`) | **1×** `1-ft` 2020 column + large 3D-printed circular arc (`arc_lower` + `arc_upper` + `3×` `camera_boom_bracket`) | **3×** `6"` McMaster `5537T011` 2020 rails + **3×** `5537T82` Locking L-Handle Pivots (`$70.47`) |
| **Camera Mounting (`4` or `5` Cams)** | **Direct M3 T-Nut Bolt-On (`$0` pivots)**: `wyze_v2_cradle` ear (`Y=-40.00 mm`) bolts directly into `5278N42` M3 T-nut in 2020 `+Y` slot (`Y=-40.05 mm`) | Bolts to fixed M3 heat-set stations on printed arc (`14` extra M3 inserts) | **5×** McMaster `3136N53` 360° Rotation Mounts (`$68.90`) |
| **Arch 3D-Printing Volume / Mass** | **`49.5 cm³` (`~24g PETG`, `<1 hr` print)** — **84% less arch printing!** | `308.9 cm³` (`~98g PETG`, `~5.5 hr` print + `20` extra M3 heat-set inserts) | **`0.0 cm³`** (all purchased hardware) |
| **Total M3 Heat-Set Inserts** | **`26` inserts** (base, electronics bay, platter, cradles) | `46` inserts | `26` inserts |
| **Lens Working Distance ($R_{\text{lens}}$)** | **`201.94..210.55 mm` (`8.61 mm` spread / `±2.1%`)** | `198.00 mm` (`0.00 mm` spread) | `201.94..210.55 mm` (`8.61 mm` spread) |
| **Power Supply** | **Mean Well `RD-50B` (`53.6W`)** Dual-Rail (`+24V @ 1.4A` + `+5V @ 4.0A`) | Mean Well `RD-50B` (`53.6W`) Dual-Rail | `24V 3A` Brick + `2×` `24V->5V` Bucks |
| **Complete Build Cost** | **`$221.37`** (**saves `$104.12`** vs. Option A while keeping real 2020 aluminum arch!) | `$183.14` | `$325.49` |

## McMaster Framing & Motion (Subtotal: `$134.52`)

| Item ID | Component | Part No / Spec | Source | Qty | Unit | Total | CAD File | Notes |
| :--- | :--- | :--- | :--- | :---: | :---: | :---: | :--- | :--- |
| `turntable_bearing_exact` | Turntable Slew Bearing (4" OD / 3" Inner Square, 200 lb cap) | `McMaster 6031K16` | mcmaster.com | **1** | `$7.48` | **`$7.48`** | `cad/vendor/mcmaster_6031K16_turntable.step` | Seats in 104x104x3mm pocket on turntable_base; 4x M3 outer + 4x M3 inner slots |
| `stepper_motor_exact` | NEMA 17 Stepper Motor (1.8 deg, 1.05 A/phase, 84 in-oz, 5mm shaft) | `McMaster 6627T91` | mcmaster.com | **1** | `$28.50` | **`$28.50`** | `cad/vendor/mcmaster_6627T91_nema17.step` | Direct-drives platter_v2 hub via 9506T2 shaft collar; powered from Mean Well RD-50B +24V CH2 rail (~0.38A) |
| `shaft_collar_5mm_exact` | Aluminum Clamping Shaft Collar for 5 mm Shaft (16 mm OD, 9 mm W) | `McMaster 9506T2` | mcmaster.com | **1** | `$6.12` | **`$6.12`** | `cad/vendor/mcmaster_9506T2_shaft_collar_5mm.step` | Clamps 5mm NEMA 17 shaft and keys into platter_v2 drive pocket (zero slip) |
| `rail_20mm_1ft` | 20x20mm T-Slotted Aluminum Framing Rail, Black, 1 ft (304.8 mm) | `McMaster 5537T228` | mcmaster.com | **2** | `$9.82` | **`$19.64`** | `cad/vendor/mcmaster_5537T228_rail_20mm_1ft.step` | 1x Front Crossbar (X=-34.8, Y=-152.4..+152.4) + 1x Center Base Spine (X=-24.8..+280.0, Y=0.0) |
| `rail_20mm_0p5ft` | 20x20mm T-Slotted Aluminum Framing Rail, Black, 6" (152.4 mm) | `McMaster 5537T011` | mcmaster.com | **4** | `$6.11` | **`$24.44`** | `cad/vendor/mcmaster_5537T011_rail_20mm_0p5ft.step` | 1x Rear Arch Crossbar (X=245.0, Z=30.0) + 3x 6-in Camera Arch Segments (0°, 40°, 78° at Y=-50.05) |
| `cable_holder_20mm` | Snap-Close Cable Holder with Two Openings for 20mm Rail, Black | `McMaster 5537T851` | mcmaster.com | **3** | `$4.72` | **`$14.16`** | `cad/vendor/mcmaster_5537T851_cable_holder_20mm.step` | Clips into rear (+X) T-slot of Arch Segments 1, 2 & 3 to route 5V USB camera cables cleanly |
| `tee_bracket_20mm` | Black Tee Surface Bracket for 20mm T-Slot Rail (with mounting hardware) | `McMaster 5537T282` | mcmaster.com | **1** | `$8.35` | **`$8.35`** | `cad/vendor/mcmaster_5537T282_tee_bracket_20mm.step` | Joins Front Crossbar and Center Spine on the bottom (Z=0) of the T-base |
| `gusset_bracket_20mm` | Black Gusset Corner Bracket for 20mm T-Slot Rail (with mounting hardware) | `McMaster 5537T498` | mcmaster.com | **3** | `$6.25` | **`$18.75`** | `cad/vendor/mcmaster_5537T498_gusset_bracket.step` | 2x horizontal T-junction gussets (Y=+/-20) + 1x vertical Rear Crossbar-to-Spine gusset |
| `end_cap_20mm` | Push-In End Cap for 20mm Square Rail, Black | `McMaster 5537T14` | mcmaster.com | **6** | `$1.18` | **`$7.08`** | `cad/vendor/mcmaster_5537T14_end_cap.step` | Caps all 6 exposed rail ends (Front Crossbar +/-Y, Spine +X, Rear Crossbar +/-Y, Arch Seg 3 top) |

## 3D-Printed PETG (Prusa MK3.5S) (Subtotal: `$7.00`)

| Item ID | Component | Part No / Spec | Source | Qty | Unit | Total | CAD File | Notes |
| :--- | :--- | :--- | :--- | :---: | :---: | :---: | :--- | :--- |
| `turntable_base` | Frame-Mounted Turntable Base Housing (140 x 140 x 71.2 mm) | `PETG ~98g (308.60 cm^3)` | printed-PETG | **1** | `$2.45` | **`$2.45`** | `cad/STEP/turntable_base.step` | Bolts directly to 2020 T-Base at 4x M5 T-slot mounts; houses NEMA 17 + 6031K16 bearing (4x M3 inserts) |
| `electronics_bay` | Dual-Rail Mean Well RD-50B Power & Control Electronics Bay (112 x 104 x 23.2 mm) | `PETG ~31g (102.33 cm^3)` | printed-PETG | **1** | `$0.80` | **`$0.80`** | `cad/STEP/electronics_bay.step` | Bolts to Center Spine (X=135, 195mm); houses Mean Well RD-50B (24V+5V) or 2x bucks + ESP32/Pico W & A4988 (6x M3 inserts) |
| `platter_v2` | Direct-Drive Scanning Platter & Collar-Keyed Hub (Ø160 x 15 mm) | `PETG ~44g (139.20 cm^3)` | printed-PETG | **1** | `$1.15` | **`$1.15`** | `cad/STEP/platter_v2.step` | Keyed pocket for McMaster 9506T2 shaft collar + 4x M3 holes to 6031K16 inner plate (1x M3 insert) |
| `arch_knuckle` | Fixed-Angle 2020 Aluminum Arch Knuckle Gusset Plate (base 0°, lower 40°, upper 78°) | `PETG ~8g ea (16.50 cm^3)` | printed-PETG | **3** | `$0.20` | **`$0.60`** | `cad/STEP/arch_knuckle.step` | Replaces 3x $23.49 McMaster 5537T82 locking pivots AND eliminates printing arc_lower/arc_upper/bridges (0 inserts needed) |
| `wyze_v2_cradle` | Bare-Cube Wyze Cam v2 Aiming Cradle (50.4x50.4mm pocket) | `PETG ~13g ea (39.28 cm^3)` | printed-PETG | **5** | `$0.35` | **`$1.75`** | `cad/STEP/wyze_v2_cradle.step` | Bolts directly to +Y T-slot of 2020 arch segments via M3 T-nuts (replaces 5x $13.78 3136N53 rotation pivots); 3x M3 inserts ea |
| `m12_focus_ring` | Knurled M12 Macro Focus Gear Ring (Ø14.2mm split clamp) | `PETG ~1g ea (3.10 cm^3)` | printed-PETG | **5** | `$0.05` | **`$0.25`** | `cad/STEP/m12_focus_ring.step` | Slip-on macro focus gear for Wyze Cam v2 M12 lens (calibrates at R_lens = 201.9..210.5 mm) |

## Fasteners & Inserts (Subtotal: `$57.20`)

| Item ID | Component | Part No / Spec | Source | Qty | Unit | Total | CAD File | Notes |
| :--- | :--- | :--- | :--- | :---: | :---: | :---: | :--- | :--- |
| `heatset_insert_m3_hanglife_5x4` | HANGLIFE Brass Knurled Heat-Set Inserts, M3 x D5.0 x L4.0 mm (26 installed, 100-pack) | `Amazon B0CS6VZYL8 (M3x5x4)` | amazon.com (user-supplied) | **1** | `$6.99` | **`$6.99`** | `cad/src/lib/hardware.py` | Installed = 26x M3 inserts (4 base + 6 electronics_bay + 1 platter + 15 cradles; 20 fewer inserts than Printed Arc!) |
| `tnut_m5_20mm_exact` | Self-Aligning Drop-In T-Nut for 20mm Rail, M5 Thread | `McMaster 5278N44` | mcmaster.com | **16** | `$1.96` | **`$31.36`** | `cad/vendor/mcmaster_5278N44_tnut_m5_20mm.step` | 4x turntable_base + 2x electronics_bay + 10x arch_knuckle gusset plates (2 base + 4 lower + 4 upper) |
| `shcs_m5x12_exact` | 18-8 Stainless Steel Socket Head Cap Screw, M5 x 12 mm | `McMaster 91292A125` | mcmaster.com | **16** | `$0.22` | **`$3.52`** | `cad/vendor/mcmaster_91292A125_shcs_m5x12.step` | 4x turntable_base + 2x electronics_bay + 10x arch_knuckle gusset plates |
| `washer_m5_exact` | 18-8 Stainless Steel Flat Washer for M5 Screw (5.3 mm ID, 10 mm OD) | `McMaster 93475A240` | mcmaster.com | **16** | `$0.08` | **`$1.28`** | `cad/vendor/mcmaster_93475A240_washer_m5.step` | Distributes M5x12 clamping load on turntable_base (4x), electronics_bay (2x), and arch_knuckle gussets (10x) |
| `tnut_m3_20mm_exact` | Self-Aligning Drop-In T-Nut for 20mm Rail, M3 Thread | `McMaster 5278N42` | mcmaster.com | **5** | `$1.96` | **`$9.80`** | `cad/vendor/mcmaster_5278N42_tnut_m3_20mm.step` | 5x M3 drop-in T-nuts inside the +Y T-slot of the 2020 arch segments mounting all 5 wyze_v2_cradle cameras directly |
| `shcs_m3x8_exact` | 18-8 Stainless Steel Socket Head Cap Screw, M3 x 8 mm | `McMaster 91292A112` | mcmaster.com | **12** | `$0.14` | **`$1.68`** | `cad/vendor/mcmaster_91292A112_shcs_m3x8.step` | 4x bearing outer plate + 4x motor face mount + 2x Mean Well RD-50B side mount + 2x MCU standoffs |
| `washer_m3_exact` | 18-8 Stainless Steel Flat Washer for M3 Screw (3.2 mm ID, 7 mm OD) | `McMaster 93475A210` | mcmaster.com | **4** | `$0.06` | **`$0.24`** | `cad/vendor/mcmaster_93475A210_washer_m3.step` | Clamps 6031K16 bearing outer square slots at R = 46.02 mm on turntable_base |
| `shcs_m3x12_exact` | 18-8 Stainless Steel Socket Head Cap Screw, M3 x 12 mm | `McMaster 91292A114` | mcmaster.com | **15** | `$0.15` | **`$2.25`** | `cad/vendor/mcmaster_91292A114_shcs_m3x12.step` | 5x wyze_v2_cradle ears to M3 T-nuts in 2020 arch + 4x platter_v2 to bearing inner plate + 5x cradle thumbscrews + 1x hub clamp |
| `hex_nut_m3_exact` | 18-8 Stainless Steel Hex Nut, M3 x 0.5 mm | `McMaster 91828A211` | mcmaster.com | **1** | `$0.08` | **`$0.08`** | `cad/vendor/mcmaster_91828A211_hex_nut_m3.step` | Secondary M3 pinch-clamp lock nut on platter_v2 hub |

## Imaging & Electronics (Subtotal: `$30.50`)

| Item ID | Component | Part No / Spec | Source | Qty | Unit | Total | CAD File | Notes |
| :--- | :--- | :--- | :--- | :---: | :---: | :---: | :--- | :--- |
| `psu_meanwell_rd50b` | Mean Well RD-50B Dual-Output Enclosed AC/DC PSU (+24V @ 1.4A / +5V @ 4.0A, 53.6W) | `Mean Well RD-50B (or RD-65B 68W)` | digikey.com / mouser.com / amazon.com | **1** | `$21.50` | **`$21.50`** | `cad/STEP/electronics_bay.step` | Supplies native +24V (1.4A rated / 2.0A max) to NEMA 17 & native +5V (4.0A rated / 6.0A max) to 4-5 cameras + MCU |
| `wyze_cam_v2_cube` | Wyze Cam v2 (1080p CMOS, Thingino Firmware, Folding Base Removed) | `Wyze Cam v2 (Ingenic T20)` | user-supplied | **5** | `$0.00` | **`$0.00`** | `cad/src/turntable_v2.py` | Bare 50x50x56mm camera cubes bolted directly to +Y T-slot of 3-segment 2020 arch (supports 4 or 5 cameras) |
| `esp32_or_pico_w_mcu` | ESP32-WROOM-32 DevKit V1 or Raspberry Pi Pico W Controller | `ESP32-WROOM-32 / RP2040-W` | amazon.com / step.parts | **1** | `$6.50` | **`$6.50`** | `cad/vendor/esp32_wroom_32.step` | Mounts on Spine Control Deck in electronics_bay; powered directly from Mean Well RD-50B +5V CH1 rail |
| `a4988_driver_carrier` | A4988 / TMC2209 Stepper Motor Driver Carrier + Heatsink + 100uF 35V Cap | `Pololu 1182 / StepStick` | amazon.com | **1** | `$2.50` | **`$2.50`** | `cad/STEP/electronics_bay.step` | Powered directly from Mean Well RD-50B +24V CH2 rail; current-limited to <= 1.05 A/phase |

### Option C Grand Total: **`$229.22`** (saves **`$104.12`** vs. Option A & eliminates **84% of arch 3D printing** vs. Option B)
