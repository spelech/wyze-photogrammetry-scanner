# Thingino Provisioning, CLI & CUDA Pipeline

The `wyzescan` Python package orchestrates camera provisioning, live macro focus peaking, deterministic turntable stepping, ChArUco metric calibration, and CUDA-accelerated 3D reconstruction.

---

## 1. Install `wyzescan`

```bash
git clone https://github.com/spelech/wyze-photogrammetry-scanner.git
cd wyze-photogrammetry-scanner
uv sync
```

---

## 2. Single-MicroSD Thingino Flashing & Provisioning

Generate your Wi-Fi auto-provisioning bundle for all 5 cameras and the Wyze Cam Pan turntable:

```bash
uv run wyzescan provision-sd --ssid "Your24GHzWiFi" --password "YourPassword" --out-dir provision/sd_card
```

1. Download the **Thingino** autoinstall images for `wyze_c2` (Wyze Cam v2) and `wyze_cp1` (Wyze Cam Pan v1).
2. Using a single FAT32 MicroSD card, copy `demo.bin` and the corresponding `thingino-camX.env` (renamed to `uEnv.txt`) onto the card.
3. Hold the `SETUP` button while plugging in Micro-USB power for 6 seconds; wait ~90 seconds for internal NOR flash programming to complete, then move the same SD card to the next camera.

---

## 3. Live Macro Focus Peaking

Dial in razor-sharp M12 focus across all 5 cameras at your `240 mm` working distance:

```bash
uv run wyzescan focus-assist --config config/scanner.yaml
```

Twist each camera's 3D-printed `m12_focus_ring.stl` until all 5 rows show **`LOCKED / SHARP`**.

---

## 4. Automated 30-Step (150-Photo) Capture

```bash
uv run wyzescan scan --scan-dir scans/object_01 --steps 30 --config config/scanner.yaml
```

What `wyzescan scan` performs automatically:
- Locks exposure, `ISO 100` gain, white balance, and disables `sinter/temper` denoising on all 5 cameras via `/sbin/imp-control`.
- Steps the Wyze Cam Pan by `12.0°` × 30 steps (`360°` total), pausing for vibration settle before each burst.
- Captures 5 parallel `1920×1080` stills per step (`150` images total) via async HTTP requests.
- Solves exact metric millimeter camera poses and foreground masks from the `160 mm` ChArUco platter.
- Automatically rewinds the turntable `-360°` back to home so the USB power cord never tangles.

---

## 5. CUDA COLMAP & Nerfstudio Reconstruction

Generate the CUDA-accelerated COLMAP reconstruction script and `transforms.json` for Nerfstudio (add `--execute-colmap` to run immediately):

```bash
uv run wyzescan reconstruct --scan-dir scans/object_01 --execute-colmap
```
