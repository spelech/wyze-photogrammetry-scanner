---
layout: home

hero:
  name: "WyzeScan 3D"
  text: "Multi-Camera Photogrammetry Rig"
  tagline: "Turn 5× Wyze Cam v2 units and 1× Wyze Cam Pan v1 into a metric-calibrated, computer-controlled 3D scanner with zero-support Prusa MK3.5S CAD and CUDA COLMAP / Nerfstudio reconstruction."
  image:
    src: /renders/assembly_iso.png
    alt: WyzeScan 3D Multi-Camera Photogrammetry Rig Isometric Render
  actions:
    - theme: brand
      text: Download STLs, STEPs & ChArUco
      link: /downloads
    - theme: alt
      text: Hardware & Assembly Guide
      link: /hardware
    - theme: alt
      text: Software & CUDA Pipeline
      link: /software
    - theme: alt
      text: Bill of Materials
      link: /bom

features:
  - title: "5-Camera Vertical Elevation Arc"
    details: "Captures simultaneous 1080p stills at 10°, 25°, 40°, 55°, and 70° elevations along a rigid twin-rail R = 240 mm arc with selectable 200 / 240 / 280 mm working distances."
  - title: "Repurposed Wyze Cam Pan Turntable"
    details: "Uses Thingino firmware on a stock Wyze Cam Pan v1 as a deterministic 360° stepper turntable with automatic cord-safe rewind after each scan."
  - title: "Zero-Support Prusa MK3.5S CAD"
    details: "All 7 parametric build123d modules print flat on a 250 × 210 mm bed with zero supports, using standardized M3 socket-head screws and brass heat-set inserts."
  - title: "Tool-Free M12 Macro Refocusing"
    details: "Slip-on knurled M12 focus gear rings pair with a live multi-camera Laplacian sharpness dashboard (wyzescan focus-assist) for razor-sharp 240 mm macro focus."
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
    <strong>10°–70°</strong>
    <span>5-Station Elevation Arc</span>
  </div>
  <div class="stat-pill">
    <strong>150 Frames</strong>
    <span>30 × 12° Turntable Steps</span>
  </div>
  <div class="stat-pill">
    <strong>7 Modules</strong>
    <span>Zero-Support MK3.5S STLs</span>
  </div>
  <div class="stat-pill">
    <strong>Ø160 mm</strong>
    <span>Metric ChArUco Platter</span>
  </div>
</div>

## CAD Module Showcase

<div class="showcase-grid">
  <div class="showcase-card">
    <img src="/renders/assembly_front.png" alt="Full Scanner Assembly Front View" />
    <div class="showcase-card-body">
      <h3>Full Scanner Rig (344 × 160 × 381.5 mm)</h3>
      <p>Rigid dovetail and gusset joints connect the pan dock hub, radial distance arm, and split vertical elevation arc.</p>
    </div>
  </div>
  <div class="showcase-card">
    <img src="/renders/platter_iso.png" alt="Turntable Platter Isometric Render" />
    <div class="showcase-card-body">
      <h3>Ø160 mm ChArUco Turntable Platter</h3>
      <p>Press-fit crown sleeve slips over the Wyze Cam Pan rotating head with Ø3.0 mm registration pins for the 1:1 ChArUco mat.</p>
    </div>
  </div>
  <div class="showcase-card">
    <img src="/renders/cradle_iso.png" alt="Wyze Cam v2 Cradle Isometric Render" />
    <div class="showcase-card-body">
      <h3>Wyze Cam v2 Cube Cradle + Polarizer Slot</h3>
      <p>Precision 50.4 mm pocket with rear Micro-USB clearance, bottom SD/setup cutout, and front 52 × 52 mm cross-polarizer slot.</p>
    </div>
  </div>
  <div class="showcase-card">
    <img src="/renders/dock_iso.png" alt="Pan Dock Base Isometric Render" />
    <div class="showcase-card-body">
      <h3>Pan Dock Center Hub</h3>
      <p>Clamps the stationary Wyze Cam Pan base with an M3 pinch clamp, rear USB relief, and dovetail receiver for the radial arm.</p>
    </div>
  </div>
  <div class="showcase-card">
    <img src="/renders/arc_lower_iso.png" alt="Lower Vertical Arc Isometric Render" />
    <div class="showcase-card-body">
      <h3>Split Twin-Rail Vertical Arc</h3>
      <p>Lower (10°, 25°, 40°) and upper (55°, 70°) segments join via a double-shear M3 lap joint so each prints flat under 250 mm.</p>
    </div>
  </div>
  <div class="showcase-card">
    <img src="/renders/m12_focus_ring_iso.png" alt="M12 Macro Focus Ring Isometric Render" />
    <div class="showcase-card-body">
      <h3>M12 Macro Focus Gear Ring</h3>
      <p>Presses onto the unglued Wyze Cam v2 lens barrel for repeatable 200–240 mm macro focusing.</p>
    </div>
  </div>
</div>
