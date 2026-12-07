# WyzeScan Full CAD Assembly & BOM Plan (Planning Doc — No Build Yet)

**Goal:** One master CAD assembly containing *every* physical component of the finished
stepper-driven scanner rig — printed parts, purchased McMaster hardware, electronics
modules, cameras, and fasteners — positioned in true assembled coordinates, from which a
verified, costed BOM is generated automatically.

**Status:** Planning only. No assembly work has started.

## 0. Decisions (locked in planning session)

| Decision | Choice |
| :--- | :--- |
| Turntable in master assembly | **Both variants** — current Wyze Cam Pan rig stays as `wyze_scanner_assembly`, plus a new `turntable_v2` assembly for the NEMA 17 + McMaster bearing rig |
| Vendor CAD acquisition | **Both accounts available** — drive the browser to log in to McMaster and GrabCAD and download STEP files into `cad/vendor/` in Phase 1 |
| Controller | **ESP32-WROOM DevKit** — keep the soldered male headers (no desolder); design the tray with a matching header-receptacle pattern so the DevKit plugs in header-side-down with M2/M3 standoffs as backup retention |

---

## 1. Current State (what exists today)

| Asset | Location | Notes |
| :--- | :--- | :--- |
| 7 parametric printed parts | `cad/src/*.py` | build123d via `cadgen==0.7.21`, verified by `cad/checks/check_all_cad.py` |
| Existing assembly | `cad/src/wyze_scanner_assembly.py` | Cameras + Wyze Cam Pan are **approximate reference boxes**, not real geometry |
| Shared constants / fastener library | `cad/src/lib/hardware.py` | M3 heat-set insert cutters, platter/arc geometry |
| Viewer | GitHub Pages + local STEP/GLB | STL/STEP/GLB downloads on VitePress site |
| S2 holder pin offset (+2 mm toward back wall) | pending | Test print approved for USB side; pin reposition not yet re-modeled/printed |

**Gaps:** no purchased-hardware CAD, no electronics CAD, no stepper turntable design,
no BOM generation, no assembly-level collision checks.

---

## 2. Component Source Matrix

Four tiers, by where the CAD comes from:

### Tier A — We author (parametric build123d)
All printed parts (existing 7 + new parts in §4). These stay script-driven so every
dimension stays tunable after test prints.

### Tier B — McMaster-Carr STEP downloads (exact catalog geometry)
McMaster product pages expose a **CAD** button with free STEP download (account login
required; ~$0.50–$1.50 each at McMaster list, per-download free).

| Component | Candidate Part # | Needed For |
| :--- | :--- | :--- |
| Turntable bearing | `6031K16` (4" OD) | Bearing saddle + platter seating |
| NEMA 17 stepper | `6627T…` series (≤1.5 A/phase) | Motor mount, GT2 pulley bore |
| 2020 extrusion (stock lengths) | `47065T…` family | Base chassis |
| M3 / M5 screws, drop-in nuts | various | Assembly datum checks |
| 24 V PSU (bracket-mount brick) | `Plug-In / Enclosed DC` selection | Electronics tray cutout |

### Tier C — GrabCAD / community STEP (electronics + cameras)
Models are vendor approximations — we download, then **audit key dimensions** against
physical parts before trusting them.

| Component | GrabCAD Search Term |
| :--- | :--- |
| ESP32-WROOM DevKit | `ESP32 DevKit V1` / `ESP32-WROOM-32` |
| Pi Pico W | `Raspberry Pi Pico W` |
| A4988 carrier | `A4988` / `Pololu 1182` / `StepStick` |
| LM2596 buck module | `LM2596 module` |
| Wyze Cam v2 (bare cube) | `Wyze Cam v2` / `WyzeCam V2` |
| Wyze Cam Pan v1 | `Wyze Cam Pan` |
| NEMA 17 alternate | `17HS4401` (high-download generic) |

### Tier D — BOM-only line items (no CAD needed)
GT2 belt loop, dupont/JST wiring, 2.1 mm barrel plug, wiring loom — modeled as nothing,
listed in BOM only (optionally as bounding-box "wiring volume" placeholders for clearance).

---

## 3. Repository Layout Additions

```
cad/
  vendor/                    # downloaded third-party STEP (Tier B + C), never hand-edited
    vendor_manifest.yaml     # source URL, part #, license, audit status per model
  src/
    lib/
      vendor.py              # STEP import + origin/orientation normalization helpers
      bom.py                 # BOM registry: every component declares part_no/source/qty/cost
    turntable_base.py        # NEW printed part
    stepper_bracket.py       # NEW
    gt2_ring.py              # NEW (if belt drive)
    platter_v2.py            # NEW (bearing-seated platter, replaces pan-crown platter)
    electronics_tray.py      # NEW (A4988 + ESP32/Pico + LM2596 + PSU mounting)
  checks/
    check_all_cad.py         # extended: vendor dimension audit + assembly clearance checks
  BOM.csv / docs/BOM.md      # generated outputs
```

---

## 4. New Printed Parts to Author

1. **`turntable_base.py`** — 2020 extrusion chassis plate: `6031K16` bearing saddle,
   NEMA 17 mount region, platter support ribs, M5 drop-in nut mounting.
2. **`stepper_bracket.py`** — NEMA 17 mount with slotted tension holes (belt) or fixed
   pilot bore (direct drive).
3. **`platter_v2.py`** — Ø160 mm platter redesigned to seat on the bearing + couple to
   the motor (hub or GT2 ring underside).
4. **`gt2_ring.py`** — printed 60T GT2 ring (3:1 reduction → 9,600 µsteps/rev) if we go belt.
5. **`electronics_tray.py`** — mounts A4988 (heat-set), LM2596 (screw slots), PSU
   (saddle), ESP32-WROOM DevKit **plugged in header-side-down** into a matching
   receptacle pattern (keeps the soldered male headers), with wiring exit channels.
6. **S2 holder revision** — pins move ~2 mm toward back wall; USB-side geometry from the
   approved test print stays.

---

## 5. BOM Generation Design

Every placed component registers itself in `bom.py` metadata:

| Field | Example |
| :--- | :--- |
| `name` | `Turntable Bearing` |
| `part_no` | `McMaster 6031K16` |
| `source` | `mcmaster.com` / `grabcad.com` / `printed-PETG` |
| `qty` | `1` |
| `unit_cost_usd` | `3.75` (discounted) |
| `model_file` | `cad/vendor/6031K16.step` or `cad/STEP/turntable_platter.step` |

Assembly script emits `cad/BOM.csv` (order-ready) + `docs/BOM.md` (human-readable,
linked to STEP/STL). Fastener counts are totaled across all printed parts automatically
from the M3 hole metadata we already have in `hardware.py`.

---

## 6. Execution Phases (after plan approval)

1. **Vendor acquisition** — download Tier B/C models; record URLs/licenses in
   `vendor_manifest.yaml`. (Needs your McMaster/GrabCAD logins in the browser.)
2. **Dimension audit** — script measures bounding boxes / critical features of each
   vendor model; compare against catalog spec sheet; fix orientation & origin.
3. **Author new printed parts** — one part per iteration, iso render each for review.
4. **Assembly composition** — place everything; clearance checks between moving
   (platter sweep vs. cradle/focus-ring) and static parts; fix collisions.
5. **BOM generation + docs** — emit BOM, update README viewer links, regenerate GLB.

---

## 7. Verification Checklist

- [ ] All vendor STEP files open cleanly and have audited dims recorded
- [ ] Every printed part still fits the Prusa plate, prints flat, zero supports
- [ ] Platter full-rotation sweep has ≥2 mm clearance to all 5 camera cradles + rings
- [ ] Bearing/motor/mount fits (interference check against vendor geometry, not boxes)
- [ ] Fastener count in BOM matches heat-set inserts summed from part scripts
- [ ] BOM.csv totals match expected cart (McMaster + electronics + printed)
