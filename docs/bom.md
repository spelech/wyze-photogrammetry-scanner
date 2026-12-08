# Bill of Materials (BOM)

WyzeScan 3D supports **two hardware variations**:
1. **2020 Extrusion Hardware Variation (`turntable_v2`)** — Rigid 20×20 mm aluminum T-slot framing, `6031K16` slew bearing, `6627T91` NEMA 17 stepper, and Mean Well `RD-50B` dual-rail PSU.
2. **Compact Printed Rig (`wyze_scanner_assembly`)** — Minimal-hardware build using a stock Wyze Cam Pan v1 as the motorized turntable and 7 zero-support printed parts.

<McmasterQuickOrder />

---

## 1. 2020 Extrusion Variation: Three-Way Architecture Comparison

Generated deterministically by `cad/src/lib/bom.py` across the three `turntable_v2` sub-configurations:

| Feature / Metric | **Option C: 2020 Arch, No Pivots (`turntable_v2`)** | **Option B: Printed Arc (`turntable_v2_printed_arc`)** | **Option A: 2020 Pivot Arch (`turntable_v2_3seg`)** |
| :--- | :--- | :--- | :--- |
| **Camera Arch Structure** | **3×** 6" `5537T011` 2020 rails + **3×** `8 g` printed `arch_knuckle` gussets (`0°, 40°, 78°`) | **1×** 1-ft 2020 column + printed circular arc (`arc_lower` + `arc_upper` + `camera_boom_bracket`) | **3×** 6" `5537T011` 2020 rails + **3×** `5537T82` Locking L-Handle Pivots (`$70.47`) |
| **Camera Mounting (`5×` Cams)** | **Direct M3 T-Nut Bolt-On**: `wyze_v2_cradle` ear bolts directly into `5278N42` M3 T-nut | Fixed M3 heat-set stations on printed arc | **5×** McMaster `3136N53` 360° Rotation Mounts (`$68.90`) |
| **Total M3 Heat-Set Inserts** | **26 inserts** | 46 inserts | 26 inserts |
| **Lens Working Distance** | `201.94–210.55 mm` | `198.00 mm` | `201.94–210.55 mm` |
| **Power Supply** | **Mean Well `RD-50B`** Dual-Rail (`+24V @ 1.4A` + `+5V @ 4.0A`) | Mean Well `RD-50B` Dual-Rail | `24V 3A` Brick + `2×` `24V→5V` Bucks |
| **Complete Build Cost** | **`$221.37`** (recommended hardware build) | `$183.14` | `$325.49` |

---

## 2. Option C (`turntable_v2`) McMaster Framing & Motion (`$134.52`)

| Part No | Component | Qty | Unit | Total | Notes |
| :--- | :--- | :---: | :---: | :---: | :--- |
| `6031K16` | Turntable Slew Bearing (4" OD / 3" Inner Square, 200 lb cap) | 1 | `$7.48` | `$7.48` | Seats in `turntable_base` pocket |
| `6627T91` | NEMA 17 Stepper Motor (1.8°, 1.05 A/phase, 84 in-oz, 5 mm shaft) | 1 | `$28.50` | `$28.50` | Direct-drives `platter_v2` hub |
| `9506T2` | Aluminum Clamping Shaft Collar (5 mm bore, 16 mm OD) | 1 | `$6.12` | `$6.12` | Keys NEMA 17 shaft into `platter_v2` |
| `5537T228` | 20×20 mm T-Slotted Rail, Black, 1 ft (304.8 mm) | 2 | `$9.82` | `$19.64` | Front crossbar + center spine |
| `5537T011` | 20×20 mm T-Slotted Rail, Black, 6" (152.4 mm) | 4 | `$6.11` | `$24.44` | Rear crossbar + 3× arch segments |
| `5537T851` | Snap-Close Dual Cable Holder for 20 mm Rail, Black | 3 | `$4.72` | `$14.16` | Clips into rear arch T-slot |
| `5537T282` | Black Tee Surface Bracket for 20 mm Rail | 1 | `$8.35` | `$8.35` | Joins front crossbar & spine |
| `5537T498` | Black Gusset Corner Bracket for 20 mm Rail | 3 | `$6.25` | `$18.75` | T-junction & rear crossbar gussets |
| `5537T14` | Push-In End Cap for 20 mm Square Rail, Black | 6 | `$1.18` | `$7.08` | Caps all 6 exposed rail ends |

---

## 3. Option C Fasteners, Inserts & Electronics

### Fasteners & Heat-Set Inserts
- **M5 Drop-In T-Nuts (`McMaster 5278N44`):** 16× (`$1.96` ea)
- **M5 × 12 mm SHCS (`McMaster 91292A125`):** 16× (`$0.22` ea)
- **M5 Flat Washers (`McMaster 93475A240`):** 16× (`$0.08` ea)
- **M3 Drop-In T-Nuts (`McMaster 5278N42`):** 5× (`$1.96` ea) — mounts all 5 `wyze_v2_cradle` units directly to the 2020 arch
- **M3 × 8 mm SHCS (`McMaster 91292A112`):** 12× (`$0.14` ea)
- **M3 Flat Washers (`McMaster 93475A210`):** 4× (`$0.06` ea)
- **M3 × 12 mm SHCS (`McMaster 91292A114`):** 15× (`$0.15` ea)
- **M3 Hex Nut (`McMaster 91828A211`):** 1× (`$0.08` ea)
- **M3 Brass Heat-Set Inserts (`M3 × D5.0 × L4.0 mm`):** 26× installed (`$6.99` 100-pack)

### Electronics & Imaging
- **5× Wyze Cam v2** (Ingenic T20, Thingino `wyze_c2`, folding base removed)
- **1× Mean Well `RD-50B`** Dual-Output PSU (`+24V @ 1.4A` + `+5V @ 4.0A`, `$21.50`)
- **1× ESP32-WROOM-32 DevKit V1** (or Raspberry Pi Pico W, `$6.50`)
- **1× A4988 / TMC2209 Stepper Driver Carrier** + heatsink + 100 µF 35V cap (`$2.50`)

---

## 4. Compact Printed Rig BOM (`wyze_scanner_assembly`)

If you prefer a minimal-hardware build without 2020 extrusions or a NEMA 17 controller:
- **5× Wyze Cam v2** + **1× Wyze Cam Pan v1** (repurposed as the 360° turntable)
- **52× M3 Brass Heat-Set Inserts** + **52× M3 SHCS (`M3×8` to `M3×20`)**
- **7× Printed Modules:** `pan_dock_base.stl`, `turntable_platter.stl`, `radial_arm.stl`, `arc_lower.stl`, `arc_upper.stl`, 5× `wyze_v2_cradle.stl`, 5× `m12_focus_ring.stl` (all available on [Downloads](/downloads)).
