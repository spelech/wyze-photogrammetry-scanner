# WyzeScan 3D Parametric CAD Catalog

All models are authored in `build123d` (`cadgen==0.7.21`) and sized specifically for the **Prusa MK3.5S (`250 × 210 × 210 mm`)** build plate using standard **M3 screws and 5.0 mm-OD brass knurled heat-set inserts** (`Ø4.6 mm` bore with `Ø5.2 mm × 0.8 mm` lead-in).

The target insert is the **HANGLIFE M3 x D5 x L4** brass knurled insert (Amazon `B0CS6VZYL8`): 5.0 mm OD, 4.0 mm installed length, M3 internal thread. The McMaster **94180A331** is a *different, tapered* flanged insert (≈4.7 mm body, 5.56 mm flange, 3.8 mm installed length; 5.05 mm max hole / 8° hole taper). It is **not interchangeable** with the straight 5.0 mm insert on the same printed holes — switching to it requires a tapered hole and a flange counterbore. See `cad/vendor/vendor_manifest.yaml`.

| Script | STEP Output | STL / Mesh Output | Print Count | Purpose |
| :--- | :--- | :--- | :---: | :--- |
| `pan_dock_base.py` | `STEP/pan_dock_base.step` | `STL/pan_dock_base.stl` | 1 | Clamps stationary base of Wyze Cam Pan v1 + radial arm M3 socket |
| `turntable_platter.py` | `STEP/turntable_platter.step` | `STL/turntable_platter.stl` | 1 | Slip-on crown for rotating Wyze Cam Pan head + Ø160mm ChArUco platter |
| `radial_arm.py` | `STEP/radial_arm.step` | `STL/radial_arm.stl` | 1 | Truss beam linking Pan Dock Base to Vertical Arc (`R=200/240mm`) |
| `arc_lower.py` | `STEP/arc_lower.step` | `STL/arc_lower.stl` | 1 | Lower vertical arc segment (`0°–42°`) for Cams 1–3 (`10°`, `25°`, `40°`) |
| `arc_upper.py` | `STEP/arc_upper.step` | `STL/arc_upper.stl` | 1 | Upper vertical arc segment (`40°–75°`) for Cams 4–5 (`55°`, `70°`) |
| `wyze_v2_cradle.py` | `STEP/wyze_v2_cradle.step` | `STL/wyze_v2_cradle.stl` | 5 | Precision cradle for bare `50×50×56mm` Wyze Cam v2 cube |
| `m12_focus_ring.py` | `STEP/m12_focus_ring.step` | `STL/m12_focus_ring.stl` | 5 | Knurled external M12 macro focus ring (`Ø14.2mm` split clamp) |
| `wyze_scanner_assembly.py` | `STEP/wyze_scanner_assembly.step` | `GLB/wyze_scanner_assembly.glb` | — | Full assembled scanner rig with reference cameras & turntable |

## Build & Check

```bash
PYTHONPATH=src uvx --no-config --managed-python --python 3.13 --from cadgen==0.7.21 python src/wyze_scanner_assembly.py
PYTHONPATH=src uvx --no-config --managed-python --python 3.13 --from cadgen==0.7.21 python checks/check_all_cad.py
```
