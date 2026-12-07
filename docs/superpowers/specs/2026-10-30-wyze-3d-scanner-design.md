# WyzeScan 3D: Multi-Camera Vertical Arc & Motorized Cam Pan 3D Scanner Specification

**Date:** 2026-10-30
**Repository:** `wyze-photogrammetry-scanner`
**Hardware Baseline:**
- **Imaging Sensors:** 5x Wyze Cam v2 (Ingenic T20 SoC, 1920x1080 CMOS sensor, M12 lens unglued & refocused for 200–240mm macro working distance, grey folding base removed to expose bare `50.0 × 50.0 × 56.0 mm` cube)
- **Motorized Turntable:** 1x Wyze Cam Pan v1 (Ingenic T20 SoC, integrated horizontal stepper base used as a computer-controlled 360° turntable)
- **3D Printer & Fasteners:** Prusa MK3.5S (`250 × 210 × 210 mm` build volume), standard M3 socket head cap screws (`M3×8`, `M3×12`, `M3×16`, `M3×20`) and CNC-Kitchen / Voron-standard brass M3 heat-set inserts (`OD 4.6 mm × L 4.0–5.7 mm`)
- **Host Workstation:** Intel Core i7-14700K + NVIDIA RTX 4070 Ti Super (CUDA 12.x accelerated photogrammetry & neural surface reconstruction)

---

## 1. System Architecture Overview

```mermaid
flowchart LR
    subgraph Bed["Prusa MK3.5S (250x210mm) Printed Modules"]
        BASE1["1. Pan-Dock Center Hub (95x95mm)"]
        PLAT["2. ChArUco Platter Crown (160mm Dia)"]
        RAD["3. Radial Lock-Arm (215mm)"]
        ARC1["4. Lower Arc Segment (0 to 42 deg)"]
        ARC2["5. Upper Arc Segment (42 to 75 deg)"]
        CRADLE["6. 5x Wyze Cube Cradles (50.4x50.4mm + M3 Inserts)"]
        FOCUS["7. 5x M12 Macro Focus Rings"]
    end

    BASE1 -->|"Clamps Wyze Cam Pan Base"| PLAT
    BASE1 -->|"M3 Heat-Set Dovetail"| RAD
    RAD -->|"M3 Heat-Set Gusset"| ARC1
    ARC1 -->|"M3 Heat-Set Splice"| ARC2
    ARC1 -->|"Cams 1-3 (10, 25, 40 deg)"| CRADLE
    ARC2 -->|"Cams 4-5 (55, 70 deg)"| CRADLE
    CRADLE -->|"Lens Thread Press-Fit"| FOCUS
```

---

## 2. Mechanical & Parametric CAD Specification

All 3D-printed components are authored in parametric Python (`build123d` / OpenSCAD) and exported as ready-to-slice `.stl` and `.step` files under `cad/`.

### 2.1 Fastener & Heat-Set Insert Standards
- **M3 Heat-Set Insert Pocket:** Stepped bore with `Ø4.0 mm` inner diameter (`depth = 6.0 mm`) and `Ø4.6 mm × 1.0 mm` entrance counterbore/chamfer for clean soldering-iron installation without surface bulging.
- **M3 Clearance Hole:** `Ø3.4 mm` through-hole with `Ø6.2 mm` counterbore where socket head flush seating is required.
- **Print Bed Constraint:** Every single part fits comfortably inside the **Prusa MK3.5S (`250 × 210 × 210 mm`)** build volume flat on the build plate without supports.

### 2.2 Component Breakdown (7 Printable Modules)

| Part ID | File Name | Dimensions (mm) | M3 Heat-Set Inserts | Description & Mechanical Interface |
| :--- | :--- | :--- | :--- | :--- |
| **Part 1** | `01_pan_dock_base.stl` | `96 × 96 × 34` | 6x M3 inserts | Clamps the stationary lower `16.5 mm` base of the Wyze Cam Pan (`60.2 × 60.2 mm` rounded-square pocket with `R12.5 mm` corner radii + M3 pinch clamp + bottom `1/4"-20` / M3 retention hole). Rear Micro-USB power slot. Front M3 dovetail receiver for Radial Arm. |
| **Part 2** | `02_turntable_platter.stl` | `Ø160 × 26` | 4x M3 inserts | Press-fit crown sleeve (`60.4 × 60.4 mm` rounded-square pocket, `20 mm` deep with 4x M3 radial lock/centering screw bosses) that slips over the top of the Wyze Cam Pan rotating head. Supports a rigid `Ø160 mm` flat scanning platter with `3 mm` raised registration pins for the printable ChArUco mat. |
| **Part 3** | `03_radial_arm.stl` | `215 × 52 × 20` | 8x M3 inserts | Rigid triangulated truss beam connecting the `Pan Dock Base` to the `Lower Arc Segment`. Provides three selectable radial working distances (`R = 200 mm`, `R = 240 mm`, `R = 280 mm` from turntable center to camera lenses) via M3 bolt patterns. |
| **Part 4** | `04_arc_lower.stl` | `196 × 48 × 36` | 10x M3 inserts | Curved twin-rail truss (`R = 240 mm` centered on platter surface `Z = +138 mm` above table). Covers elevation angles `0°` to `42°`. Includes mounting stations and degree detents at **`10°` (Cam 1)**, **`25°` (Cam 2)**, and **`40°` (Cam 3)**, plus top double-shear lap joint (`4x M3 inserts`). |
| **Part 5** | `05_arc_upper.stl` | `188 × 48 × 36` | 6x M3 inserts | Upper curved twin-rail truss covering `42°` to `75°`. Mounts **`55°` (Cam 4)** and **`70°` (Cam 5)**. Includes integrated Micro-USB cable tie-down bridges along the outer spine. |
| **Part 6** | `06_wyze_v2_cradle.stl` (x5) | `64 × 58 × 38` | 4x M3 inserts each | Precision cradle for the bare Wyze Cam v2 cube (`50.4 × 50.4 mm` inner pocket, `32 mm` deep). Includes rear cutout for Micro-USB power port, bottom cutout for MicroSD card & setup button, front `52 × 52 × 1.5 mm` filter slot for optional cross-polarizer film, and dual side M3 trunnion bosses to lock pitch angle toward the turntable center. |
| **Part 7** | `07_m12_focus_ring.stl` (x5) | `Ø28 × 7` | 1x M3 set screw (opt.) | Slip-on knurled macro focus gear ring (`Ø14.2 mm` inner grip with flex slits + M3 pinch tab) that presses onto the Wyze Cam v2 M12 lens barrel after removing the factory glue dab, enabling tool-free external macro focusing. |

---

## 3. Firmware & Provisioning Architecture (`Thingino`)

```mermaid
sequenceDiagram
    participant PC as PC Orchestrator (Python CLI)
    participant Pan as Wyze Cam Pan (Thingino Motor API)
    participant Cams as 5x Wyze Cam v2 (Thingino HTTP ISP)
    participant GPU as RTX 4070 Ti Super (CUDA Pipeline)

    Note over PC,Cams: 1. Pre-Scan ISP Lock & Calibration
    PC->>Cams: Lock Exposure, Gain=ISO100, AWB=Daylight, Denoise=OFF
    loop 30 Steps (12 deg per step = 360 deg)
        PC->>Pan: Step Horizontal +12 deg (motor API)
        Pan-->>PC: Move Complete + 0.5s Settle Delay
        par Parallel Async HTTP Burst (<80ms)
            PC->>Cams: GET /image.jpg (1080p Q=100 Still)
            Cams-->>PC: Save cam1..cam5_stepXX.jpg (150 images total)
        end
    end
    Note over PC,GPU: 2. Automated 3D Reconstruction
    PC->>GPU: Detect ChArUco Platter Markers (Scale + Masking)
    PC->>GPU: COLMAP CUDA Feature Match + PatchMatch Stereo
    GPU-->>PC: Export Calibrated Mesh (.STL / .OBJ / .PLY) + Nerfstudio Dataset
```

### 3.1 Camera & Turntable Firmware Targets
- **5x Wyze Cam v2 (`wyze-cam-1` .. `wyze-cam-5`):** Thingino `wyze_c2` profile (Ingenic T20 + JX-F22 / JX-F23 sensor).
- **1x Wyze Cam Pan v1 (`wyze-turntable`):** Thingino `wyze_cp1` profile (Ingenic T20 + GPIO stepper controller `/dev/motor` / ` ingenic-motor` daemon).
- **Single-SD-Card Provisioning Helper (`wyzescan provision-sd`):**
  - Generates the `uEnv.txt` / Thingino auto-provisioning configuration for a single FAT32 MicroSD card so each camera flashes its internal NOR flash on boot and configures Wi-Fi + static hostname + SSH public key.

### 3.2 ISP Lock & Uncompressed Snapshot Control
Photogrammetry and neural reconstruction fail if automatic exposure (AE), auto white balance (AWB), or temporal/spatial denoising alters pixel intensities between turntable steps. Before each scan, `wyzescan` sends `/sbin/imp-control` commands over SSH/HTTP CGI to all 5 cameras:
- Disable auto-exposure (`ae off`) and lock manual integration time & sensor gain (`ispgain 0`, `again 0` = base ISO 100).
- Lock white balance (`awb off`, fixed R/B gains for user LED lighting).
- Disable spatial/temporal denoising (`sinter off`, `temper off`) and edge ringing (`sharpen 128`) so raw sensor micro-texture is preserved.
- Capture full `1920×1080` highest-quality still frames via parallel `httpx.AsyncClient` requests (`GET /image.jpg` or raw frame dump) in `< 80 ms` across all 5 cameras simultaneously.

### 3.3 Wyze Cam Pan Turntable Motor Control
- Controls the Wyze Cam Pan horizontal stepper via Thingino's motor control interface (`motor -d g -x <steps>` or `/cgi-bin/mj.cgi?cmd=motor_step`).
- Characterizes full-revolution step count (`total_steps_per_360`, configurable in `config.yaml` with interactive calibration routine `wyzescan calibrate-turntable`) and executes deterministic step-and-settle intervals (`default: 30 steps × 12.0° = 360°`, `0.5s` vibration settle time before shutter trigger, plus auto-rewind at scan completion so the power cord never tangles).

---

## 4. Software Architecture (`wyzescan` Python Package)

The software stack resides in `src/wyzescan/` with a clean modular boundary per subsystem:

1. **`wyzescan/config.py`**: Pydantic configuration model loading camera IPs/hostnames, elevation angles (`10°`, `25°`, `40°`, `55°`, `70°`), ISP exposure settings, turntable step calibration, and reconstruction parameters.
2. **`wyzescan/camera.py`**: Async client for Thingino cameras (health checks, ISP lock/unlock, parallel burst snapshot capture, and Laplacian variance sharpness calculation).
3. **`wyzescan/turntable.py`**: Driver for the Wyze Cam Pan stepper motor (relative angle stepping, homing/rewind, vibration settle delay, and manual fallback mode).
4. **`wyzescan/focus_assist.py`**: Live multi-camera focus-peaking assistant that polls all 5 cameras, computes real-time center-ROI Laplacian focus scores, and renders an interactive terminal/HTML dashboard while the user turns the 3D-printed M12 focus rings.
5. **`wyzescan/charuco.py`**:
   - Generates printable 1:1 scale `160 mm` circular ChArUco + ArUco calibration target sheets (`.svg` and `.pdf` with `24.0 mm` squares and `18.0 mm` ArUco markers, `DICT_4X4_100`).
   - Detects ChArUco corners in captured scan images to solve exact camera extrinsics (`R, t`), establish **1.00 mm real-world metric scale**, and generate foreground object masks that reject the stationary room background.
6. **`wyzescan/orchestrator.py`**: Coordinates the end-to-end scan loop (ISP lock -> step turntable -> settle -> parallel 5-camera capture -> verify image integrity -> ChArUco pose/scale extraction -> home turntable).
7. **`wyzescan/reconstruct.py`**:
   - **COLMAP + OpenMVS CUDA Pipeline:** Writes COLMAP database priors (`cameras.txt`, `images.txt` with known ChArUco poses & shared per-elevation camera intrinsics), runs GPU SIFT feature extraction & exhaustive/spatial matching, runs `model_aligner` to lock metric millimeter scale, runs CUDA `patch_match_stereo`, `stereo_fusion`, and Poisson/Delaunay meshing to export watertight `.ply` / `.stl` meshes.
   - **Nerfstudio / 2D Gaussian Splatting Export:** Exports `transforms.json` with calibrated camera intrinsics, ChArUco-aligned poses, and foreground alpha masks ready for `ns-train splatfacto` or `2dgs`.

---

## 5. Error Handling & Verification Strategy

- **Camera Dropouts / Network Timeouts:** Each parallel capture retries up to 3 times with exponential backoff (`0.2s`, `0.5s`, `1.0s`) and validates JPEG header/EOF markers and non-zero file size before advancing the turntable.
- **Turntable Cord Protection:** Tracks cumulative angular displacement from `0°` and automatically unwinds `-360°` back to `0°` at the end of every scan (or on `Ctrl+C` interrupt).
- **CAD Dimensional & Mesh Verification:** Automated test suite verifies that every generated `.stl` mesh is manifold/watertight, fits strictly inside the Prusa MK3.5S `250 × 210 × 210 mm` build volume, and contains the exact specified M3 heat-set bore geometries.
- **Software Unit & Integration Tests:** Full `pytest` suite with mocked Thingino HTTP/SSH camera & motor endpoints, synthetic ChArUco board rendering & pose/scale recovery tests, and COLMAP/Nerfstudio dataset export validation.
