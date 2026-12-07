# System Architecture

## 1. Mechanical Rig Topology

All 7 printed modules fit flat on a Prusa MK3.5S (`250 × 210 × 210 mm`) build sheet and assemble with M3 heat-set inserts and socket-head cap screws:

```mermaid
flowchart LR
    subgraph Bed["Prusa MK3.5S (250x210mm) Printed Modules"]
        BASE1["1. Pan-Dock Center Hub"]
        PLAT["2. ChArUco Platter Crown (160mm Dia)"]
        RAD["3. Radial Lock-Arm (200/240/280mm)"]
        ARC1["4. Lower Arc (10, 25, 40 deg)"]
        ARC2["5. Upper Arc (55, 70 deg)"]
        CRADLE["6. 5x Wyze Cube Cradles"]
        FOCUS["7. 5x M12 Macro Focus Rings"]
    end

    BASE1 -->|"Clamps Wyze Cam Pan Base"| PLAT
    BASE1 -->|"M3 Heat-Set Dovetail"| RAD
    RAD -->|"M3 Heat-Set Gusset"| ARC1
    ARC1 -->|"M3 Double-Shear Lap Joint"| ARC2
    ARC1 -->|"Cams 1-3"| CRADLE
    ARC2 -->|"Cams 4-5"| CRADLE
    CRADLE -->|"Lens Barrel Press-Fit"| FOCUS
```

---

## 2. Capture & Reconstruction Pipeline

```mermaid
sequenceDiagram
    participant PC as PC Orchestrator (wyzescan CLI)
    participant Pan as Wyze Cam Pan (Thingino Motor API)
    participant Cams as 5x Wyze Cam v2 (Thingino HTTP ISP)
    participant GPU as CUDA Workstation (COLMAP / Nerfstudio)

    Note over PC,Cams: 1. Pre-Scan ISP Lock & Calibration
    PC->>Cams: Lock Exposure, Gain=ISO100, AWB=Daylight, Denoise=OFF
    loop 30 Steps (12 deg per step = 360 deg)
        PC->>Pan: Step Horizontal +12 deg (motor API)
        Pan-->>PC: Move Complete + 0.5s Settle Delay
        par Parallel Async HTTP Burst
            PC->>Cams: GET /image.jpg (1080p Still)
            Cams-->>PC: Save cam1..cam5_stepXX.jpg (150 images)
        end
    end
    PC->>Pan: Auto-Rewind -360 deg (Cord-Safe Home)
    Note over PC,GPU: 2. Automated 3D Reconstruction
    PC->>GPU: Detect ChArUco Platter Markers (Scale + Masking)
    PC->>GPU: COLMAP CUDA Feature Match + PatchMatch Stereo
    GPU-->>PC: Export Calibrated Mesh (.PLY / .OBJ) + Nerfstudio transforms.json
```

---

## 3. Repository Layout

- `cad/src/` — Parametric `build123d` scripts for all 7 parts + `wyze_scanner_assembly.py`
- `cad/STL/` & `cad/STEP/` & `cad/GLB/` — Pre-exported printable & inspectable CAD artifacts
- `cad/checks/check_all_cad.py` — Automated bounding-box and manifold geometry checks
- `calibration/charuco_platter_160mm.svg` — 1:1 printable metric ChArUco calibration target
- `src/wyzescan/` — Python 3.11+ CLI, Thingino HTTP/motor drivers, ChArUco solver, and COLMAP/Nerfstudio runner
- `tests/` — Pytest unit & pipeline test suite
