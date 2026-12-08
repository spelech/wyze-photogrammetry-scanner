---
layout: home

hero:
  name: "WyzeScan 3D"
  text: "Multi-Camera Photogrammetry Rig"
  tagline: "Two open-source hardware variations — a compact 100% printed Wyze Cam Pan rig and a rigid 2020 aluminum extrusion + NEMA 17 + McMaster bearing rig — paired with Thingino firmware, ChArUco metric calibration, and CUDA COLMAP / Nerfstudio."
  image:
    src: /renders/turntable_v2_iso.png
    alt: WyzeScan 3D 2020 Extrusion Hardware Rig Isometric Render
  actions:
    - theme: brand
      text: Download STLs, STEPs & ChArUco
      link: /downloads
    - theme: alt
      text: McMaster BOM & Quick-Order
      link: /bom
    - theme: alt
      text: Hardware & Assembly Guide
      link: /hardware
    - theme: alt
      text: Software & CUDA Pipeline
      link: /software

features:
  - title: "Two Rig Variations (Printed vs. 2020 Extrusion)"
    details: "Start with the compact 7-part zero-support printed Wyze Cam Pan rig, or build the rigid 20×20 mm T-slot aluminum + NEMA 17 + 6031K16 bearing variation (turntable_v2)."
  - title: "McMaster-Carr Off-the-Shelf Hardware"
    details: "The 2020 hardware variation uses exact McMaster-Carr CAD-verified rails, 6031K16 200 lb slew bearing, 6627T91 NEMA 17 stepper, 9506T2 shaft collar, and drop-in T-nuts with a 1-click Quick-Order paste list."
  - title: "5-Camera Vertical Elevation Arc"
    details: "Captures simultaneous 1080p stills across 5 elevation angles with verified FOV overlap and zero mechanical interference."
  - title: "Tool-Free M12 Macro Refocusing"
    details: "Slip-on knurled M12 focus gear rings pair with a live multi-camera Laplacian sharpness dashboard (wyzescan focus-assist) for razor-sharp 200–240 mm macro focus."
  - title: "1:1 ChArUco Metric Scale & Masking"
    details: "A 160 mm printable ChArUco platter mat locks exact millimeter camera extrinsics and generates clean foreground masks before reconstruction."
  - title: "CUDA COLMAP & Nerfstudio Export"
    details: "Locks ISP exposure, ISO 100 gain, white balance, and disables denoising across all 5 cameras, then exports GPU-accelerated COLMAP and Nerfstudio datasets."
---

## Key System Specifications

<div class="stat-strip">
  <div class="stat-pill">
    <strong>5× 1080p</strong>
    <span>Simultaneous Wyze Cam v2</span>
  </div>
  <div class="stat-pill">
    <strong>2 Variations</strong>
    <span>Printed Pan &amp; 2020 NEMA 17</span>
  </div>
  <div class="stat-pill">
    <strong>150 Frames</strong>
    <span>30 × 12° Turntable Steps</span>
  </div>
  <div class="stat-pill">
    <strong>$221.37</strong>
    <span>Option C 2020 Hardware BOM</span>
  </div>
  <div class="stat-pill">
    <strong>Ø160 mm</strong>
    <span>Metric ChArUco Platter</span>
  </div>
</div>

## Rig Variations &amp; CAD Showcase

<div class="showcase-grid">
  <div class="showcase-card">
    <img src="/renders/turntable_v2_iso.png" alt="2020 Extrusion Hardware Rig Isometric" />
    <div class="showcase-card-body">
      <h3>2020 Extrusion Variation (Option C)</h3>
      <p>3× 6" 2020 rails joined by printed arch knuckles, 6031K16 slew bearing, NEMA 17 direct drive, and Mean Well RD-50B dual-rail PSU.</p>
    </div>
  </div>
  <div class="showcase-card">
    <img src="/renders/turntable_v2_fov_cones.png" alt="2020 Extrusion FOV Overlap Cones" />
    <div class="showcase-card-body">
      <h3>Verified 5-Camera FOV Overlap</h3>
      <p>Automated CAD interference and camera frustum checks verify constant ~202–210 mm lens working distance across all 5 cameras.</p>
    </div>
  </div>
  <div class="showcase-card">
    <img src="/renders/turntable_v2_printed_arc_iso.png" alt="2020 Base + Printed Circular Arc" />
    <div class="showcase-card-body">
      <h3>Hybrid 2020 Base + Printed Arc (Option B)</h3>
      <p>Pairs the rigid 2020 NEMA 17 turntable base with the continuous printed circular arc for $183.14 total BOM cost.</p>
    </div>
  </div>
  <div class="showcase-card">
    <img src="/renders/assembly_iso.png" alt="Compact Printed Wyze Cam Pan Rig" />
    <div class="showcase-card-body">
      <h3>Compact Printed Rig (Wyze Cam Pan)</h3>
      <p>Minimal 7-part zero-support MK3.5S build using a stock Wyze Cam Pan v1 as the motorized turntable.</p>
    </div>
  </div>
  <div class="showcase-card">
    <img src="/renders/platter_iso.png" alt="Turntable Platter Isometric Render" />
    <div class="showcase-card-body">
      <h3>Ø160 mm ChArUco Turntable Platter</h3>
      <p>Includes Ø3.0 mm registration pins for the 1:1 ChArUco mat in both Cam Pan crown and 9506T2 shaft-collar-keyed v2 variants.</p>
    </div>
  </div>
  <div class="showcase-card">
    <img src="/renders/cradle_iso.png" alt="Wyze Cam v2 Cradle Isometric Render" />
    <div class="showcase-card-body">
      <h3>Wyze Cam v2 Cradle + Polarizer Slot</h3>
      <p>Shared across both variations: 50.4 mm pocket, rear Micro-USB clearance, and 52 × 52 mm cross-polarizer filter slot.</p>
    </div>
  </div>
</div>
