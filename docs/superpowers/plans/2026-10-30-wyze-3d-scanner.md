# WyzeScan 3D Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build the complete `WyzeScan 3D` multi-camera 3D scanner project in `.`, including all 7 parametric `build123d`/`cadgen` 3D-printable modules (`.step` + `.stl` + full rig `.step` assembly) tailored for the Prusa MK3.5S (`250 × 210 × 210 mm`) with M3 heat-set inserts, plus the `wyzescan` Python software suite (Thingino SD card provisioner, ISP lock & parallel snapshot client, Wyze Cam Pan turntable controller, live focus-peaking assistant, `160 mm` ChArUco target generator & metric scale/mask solver, and RTX 4070 Ti Super CUDA `COLMAP` / `Nerfstudio` reconstruction runner).

**Architecture:**
- **CAD Subsystem (`cad/`):** Structured according to the `$cad` (`cadgen==0.7.21`) multi-model convention with `cad/src/lib/hardware.py` (shared M3 heat-set insert pockets, M3 clearance bores, dovetail & lap-joint factories, and reference Wyze Cam v2 / Cam Pan envelopes), 7 individual entrypoint scripts (`pan_dock_base.py`, `turntable_platter.py`, `radial_arm.py`, `arc_lower.py`, `arc_upper.py`, `wyze_v2_cradle.py`, `m12_focus_ring.py`), and `wyze_scanner_assembly.py` declaring `@step` and `@stl` outputs into `cad/STEP/` and `cad/STL/`.
- **Software Subsystem (`src/wyzescan/`):** Modular Python 3.11+ package with CLI (`wyzescan`), async HTTP/SSH camera & motor drivers, OpenCV ChArUco board generator & metric scale/mask solver, and CUDA photogrammetry/neural export pipelines.

**Tech Stack:**
- CAD: `uvx --no-config --managed-python --python 3.13 --from cadgen==0.7.21` (`build123d`, `@step`, `@stl`, `read_scene`, `cadgen step snapshot`, `cad-share`)
- Software: Python 3.11+, `pydantic`, `httpx`, `opencv-python-headless`, `numpy`, `typer`/`argparse`, `pytest`, `pytest-asyncio`

## Global Constraints

- Workspace root: `.`
- Print bed envelope constraint for every printable part: `X <= 250.0 mm`, `Y <= 210.0 mm`, `Z <= 210.0 mm` (Prusa MK3.5S)
- Fastener standard: M3 socket head cap screws (`Ø3.4 mm` clearance, `Ø6.2 mm` head counterbore) and CNC-Kitchen / Voron standard M3 brass heat-set inserts (`Ø4.0 mm` bore × `6.0 mm` deep with `Ø4.6 mm × 1.0 mm` lead-in counterbore)
- Wyze Cam v2 bare cube envelope (grey base removed): `50.0 × 50.0 × 56.0 mm` (`50.4 × 50.4 mm` cradle pocket with `0.2 mm` per-side clearance)
- Wyze Cam Pan v1 stationary base lower clamp zone: `60.2 × 60.2 mm` rounded square (`R12.5 mm` corners, `16.5 mm` height) and rotating head upper crown zone (`60.4 × 60.4 mm` rounded square, `20.0 mm` engagement depth)
- Optical working radius: `R = 240.0 mm` nominal (`200.0 mm` and `280.0 mm` index positions on radial arm) centered on platter top surface (`Z = 138.0 mm` above table datum)
- Elevation angles on vertical arc: `10°`, `25°`, `40°` (Lower Arc) and `55°`, `70°` (Upper Arc)

---

### Task 1: Parametric CAD Library & Turntable Subassembly (`pan_dock_base`, `turntable_platter`, `radial_arm`)

**Files:**
- Create: `cad/src/lib/__init__.py`
- Create: `cad/src/lib/hardware.py`
- Create: `cad/src/pan_dock_base.py`
- Create: `cad/src/turntable_platter.py`
- Create: `cad/src/radial_arm.py`
- Test: `cad/checks/check_turntable_parts.py`

**Interfaces:**
- Produces:
  - `cad/src/lib/hardware.py`: constants (`M3_CLEARANCE_D = 3.4`, `M3_INSERT_D = 4.0`, `M3_INSERT_LEAD_D = 4.6`, `ARC_RADIUS = 240.0`, `PLATTER_TOP_Z = 138.0`, `CAMERA_ANGLES_LOWER = (10.0, 25.0, 40.0)`, `CAMERA_ANGLES_UPPER = (55.0, 70.0)`) and helper functions `m3_heatset_cutter(depth: float = 6.0) -> bd.Shape`, `m3_clearance_cutter(length: float, counterbore_depth: float = 0.0) -> bd.Shape`, `rounded_rect_prism(w: float, d: float, h: float, r: float) -> bd.Shape`
  - `cad/STEP/pan_dock_base.step` & `cad/STL/pan_dock_base.stl`
  - `cad/STEP/turntable_platter.step` & `cad/STL/turntable_platter.stl`
  - `cad/STEP/radial_arm.step` & `cad/STL/radial_arm.stl`

- [ ] **Step 1: Create `cad/src/lib/hardware.py` and the 3 turntable/base CAD models**
- [ ] **Step 2: Run `cadgen` Python to build `pan_dock_base.py`, `turntable_platter.py`, and `radial_arm.py`**
- [ ] **Step 3: Write and run `cad/checks/check_turntable_parts.py` to verify positive volumes, exact bounding boxes (`<= 250×210×210 mm`), and STEP scene validity**
- [ ] **Step 4: Render snapshot packet for the 3 parts and commit**

---

### Task 2: Vertical Arc Segments, Bare-Cube Camera Cradle, M12 Focus Ring & Full Scanner Assembly

**Files:**
- Create: `cad/src/arc_lower.py`
- Create: `cad/src/arc_upper.py`
- Create: `cad/src/wyze_v2_cradle.py`
- Create: `cad/src/m12_focus_ring.py`
- Create: `cad/src/wyze_scanner_assembly.py`
- Create: `cad/src/README.md`
- Test: `cad/checks/check_all_cad.py`

**Interfaces:**
- Consumes: `cad/src/lib/hardware.py`, `pan_dock_base`, `turntable_platter`, `radial_arm`
- Produces:
  - `cad/STEP/arc_lower.step` & `cad/STL/arc_lower.stl`
  - `cad/STEP/arc_upper.step` & `cad/STL/arc_upper.stl`
  - `cad/STEP/wyze_v2_cradle.step` & `cad/STL/wyze_v2_cradle.stl`
  - `cad/STEP/m12_focus_ring.step` & `cad/STL/m12_focus_ring.stl`
  - `cad/STEP/wyze_scanner_assembly.step` & `cad/GLB/wyze_scanner_assembly.glb`

- [ ] **Step 1: Author `arc_lower.py`, `arc_upper.py`, `wyze_v2_cradle.py`, `m12_focus_ring.py`, and `wyze_scanner_assembly.py`**
- [ ] **Step 2: Build all models and the full assembly via `cadgen` Python**
- [ ] **Step 3: Run `cad/checks/check_all_cad.py` to verify Prusa MK3.5S print envelope compliance (`<= 250×210×210 mm`) and assembly occurrence placements**
- [ ] **Step 4: Generate and review `cadgen step snapshot` views of the parts and full assembly, register with `cad_show` / `cad-share`, and commit**

---

### Task 3: Python Package Foundation, Configuration, Thingino SD Provisioner & Camera/Turntable Drivers

**Files:**
- Create: `pyproject.toml`
- Create: `src/wyzescan/__init__.py`
- Create: `src/wyzescan/config.py`
- Create: `src/wyzescan/provision.py`
- Create: `src/wyzescan/camera.py`
- Create: `src/wyzescan/turntable.py`
- Create: `src/wyzescan/focus_assist.py`
- Test: `tests/test_hardware_drivers.py`

**Interfaces:**
- Produces:
  - `ScannerConfig`, `CameraNodeConfig`, `TurntableConfig`, `IspSettings` in `wyzescan.config`
  - `generate_thingino_sd_bundle(output_dir: Path, wifi_ssid: str, wifi_password: str, nodes: list[dict]) -> list[Path]` in `wyzescan.provision`
  - `ThinginoCameraClient` (ISP lock, async snapshot burst with retry, Laplacian sharpness score) in `wyzescan.camera`
  - `WyzePanTurntable` (angle step conversion, cumulative tracking, auto-rewind on completion/abort) in `wyzescan.turntable`

- [ ] **Step 1: Write unit tests in `tests/test_hardware_drivers.py` covering config, SD provisioning, ISP lock commands, parallel frame capture, focus score calculation, and turntable cord-unwind logic**
- [ ] **Step 2: Implement `config.py`, `provision.py`, `camera.py`, `turntable.py`, and `focus_assist.py`**
- [ ] **Step 3: Run `pytest tests/test_hardware_drivers.py -v` and verify all pass**
- [ ] **Step 4: Commit hardware driver and provisioning modules**

---

### Task 4: Printable 160mm ChArUco Calibration Target Generator, Metric Scale/Pose Solver, Orchestrator & CUDA Reconstruction Pipeline

**Files:**
- Create: `src/wyzescan/charuco.py`
- Create: `src/wyzescan/orchestrator.py`
- Create: `src/wyzescan/reconstruct.py`
- Create: `src/wyzescan/cli.py`
- Create: `README.md`
- Test: `tests/test_pipeline_and_charuco.py`

**Interfaces:**
- Consumes: `wyzescan.config`, `wyzescan.camera`, `wyzescan.turntable`, `wyzescan.provision`, `wyzescan.focus_assist`
- Produces:
  - `generate_charuco_platter_svg(out_svg: Path, diameter_mm: float = 160.0) -> Path` and `detect_charuco_pose_and_mask(image_bgr: np.ndarray, camera_matrix: np.ndarray, dist_coeffs: np.ndarray) -> dict` in `wyzescan.charuco`
  - `ScanOrchestrator.run_scan(scan_dir: Path, num_steps: int = 30)` in `wyzescan.orchestrator`
  - `export_nerfstudio_transforms(scan_dir: Path, poses: list[dict], out_json: Path) -> Path` and `build_colmap_cuda_commands(scan_dir: Path, workspace_dir: Path) -> list[list[str]]` in `wyzescan.reconstruct`
  - `wyzescan` CLI entrypoint + pre-generated `calibration/charuco_platter_160mm.svg`

- [ ] **Step 1: Write tests in `tests/test_pipeline_and_charuco.py` testing SVG target generation, synthetic ChArUco detection & metric pose recovery, scan orchestration with automatic turntable rewind, and Nerfstudio/COLMAP export generation**
- [ ] **Step 2: Implement `charuco.py`, `orchestrator.py`, `reconstruct.py`, `cli.py`, and generate `calibration/charuco_platter_160mm.svg`**
- [ ] **Step 3: Run full `pytest` suite and CAD check suite across the repository**
- [ ] **Step 4: Write comprehensive hardware assembly, lens mod, Thingino flashing, and scanning guide in `README.md` and commit**
