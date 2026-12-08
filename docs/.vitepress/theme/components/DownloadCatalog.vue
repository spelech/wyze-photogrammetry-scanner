<script setup lang="ts">
import { withBase } from 'vitepress'

interface PartItem {
  stlFile: string
  stepFile: string
  title: string
  qty: string
  bbox: string
  inserts: string
  orientation: string
  stlHref: string
  stepHref: string
}

const compactParts: PartItem[] = [
  {
    stlFile: 'pan_dock_base.stl',
    stepFile: 'pan_dock_base.step',
    title: '1. Pan Dock Base (Wyze Cam Pan Clamp & Dovetail Hub)',
    qty: '1×',
    bbox: '118.0 × 92.0 × 24.0 mm',
    inserts: '6× M3 heat-set inserts',
    orientation: 'Flat on bed (0 supports)',
    stlHref: '/downloads/stl/pan_dock_base.stl',
    stepHref: '/downloads/step/pan_dock_base.step'
  },
  {
    stlFile: 'turntable_platter.stl',
    stepFile: 'turntable_platter.step',
    title: '2. Turntable Platter (Ø160 mm Crown + Ø3 mm ChArUco Pins)',
    qty: '1×',
    bbox: '160.0 × 160.0 × 27.0 mm',
    inserts: '4× M3 heat-set inserts',
    orientation: 'Upside-down on Ø160 mm flat face (0 supports)',
    stlHref: '/downloads/stl/turntable_platter.stl',
    stepHref: '/downloads/step/turntable_platter.step'
  },
  {
    stlFile: 'radial_arm.stl',
    stepFile: 'radial_arm.step',
    title: '3. Radial Distance Arm (200 / 240 / 280 mm Positions)',
    qty: '1×',
    bbox: '224.0 × 44.0 × 54.0 mm',
    inserts: '8× M3 heat-set inserts',
    orientation: 'Flat on bed (0 supports)',
    stlHref: '/downloads/stl/radial_arm.stl',
    stepHref: '/downloads/step/radial_arm.step'
  },
  {
    stlFile: 'arc_lower.stl',
    stepFile: 'arc_lower.step',
    title: '4. Lower Vertical Arc (10°, 25°, 40° Camera Stations)',
    qty: '1×',
    bbox: '246.2 × 75.6 × 24.0 mm',
    inserts: '8× M3 heat-set inserts',
    orientation: 'Flat on bed (0 supports)',
    stlHref: '/downloads/stl/arc_lower.stl',
    stepHref: '/downloads/step/arc_lower.step'
  },
  {
    stlFile: 'arc_upper.stl',
    stepFile: 'arc_upper.step',
    title: '5. Upper Vertical Arc (55°, 70° Camera Stations)',
    qty: '1×',
    bbox: '93.3 × 189.3 × 24.0 mm',
    inserts: '6× M3 heat-set inserts',
    orientation: 'Flat on bed (0 supports)',
    stlHref: '/downloads/stl/arc_upper.stl',
    stepHref: '/downloads/step/arc_upper.step'
  },
  {
    stlFile: 'wyze_v2_cradle.stl',
    stepFile: 'wyze_v2_cradle.step',
    title: '6. Wyze Cam v2 Cradle (50.4 mm Cube + Polarizer Slot)',
    qty: '5×',
    bbox: '69.0 × 58.0 × 36.0 mm',
    inserts: '3× M3 inserts each (15 total)',
    orientation: 'Flat on bed (0 supports)',
    stlHref: '/downloads/stl/wyze_v2_cradle.stl',
    stepHref: '/downloads/step/wyze_v2_cradle.step'
  },
  {
    stlFile: 'm12_focus_ring.stl',
    stepFile: 'm12_focus_ring.step',
    title: '7. M12 Macro Focus Gear Ring (200–240 mm Working Distance)',
    qty: '5×',
    bbox: '34.4 × 28.0 × 7.0 mm',
    inserts: '1× M3 insert each (5 total)',
    orientation: 'Flat on bed (0 supports)',
    stlHref: '/downloads/stl/m12_focus_ring.stl',
    stepHref: '/downloads/step/m12_focus_ring.step'
  }
]

const extrusionParts: PartItem[] = [
  {
    stlFile: 'turntable_base.stl',
    stepFile: 'turntable_base.step',
    title: 'Turntable Base (NEMA 17 + 6031K16 Bearing Saddle)',
    qty: '1×',
    bbox: '140.0 × 140.0 × 71.2 mm',
    inserts: '4× M3 heat-set inserts',
    orientation: 'Flat on bed (0 supports)',
    stlHref: '/downloads/stl/turntable_base.stl',
    stepHref: '/downloads/step/turntable_base.step'
  },
  {
    stlFile: 'platter_v2.stl',
    stepFile: 'platter_v2.step',
    title: 'Direct-Drive Platter v2 (9506T2 Collar-Keyed Hub)',
    qty: '1×',
    bbox: '160.0 × 160.0 × 15.0 mm',
    inserts: '1× M3 heat-set insert',
    orientation: 'Upside-down on Ø160 mm flat face (0 supports)',
    stlHref: '/downloads/stl/platter_v2.stl',
    stepHref: '/downloads/step/platter_v2.step'
  },
  {
    stlFile: 'electronics_bay.stl',
    stepFile: 'electronics_bay.step',
    title: 'Dual-Rail Electronics Bay (Mean Well RD-50B + MCU + Stepper)',
    qty: '1×',
    bbox: '112.0 × 104.0 × 23.2 mm',
    inserts: '6× M3 heat-set inserts',
    orientation: 'Flat on bed (0 supports)',
    stlHref: '/downloads/stl/electronics_bay.stl',
    stepHref: '/downloads/step/electronics_bay.step'
  },
  {
    stlFile: 'arch_knuckle.stl',
    stepFile: 'arch_knuckle.step',
    title: '2020 Arch Knuckle Gusset Plate (Option C Direct-Bolted)',
    qty: '3×',
    bbox: '0° / 40° / 78° gussets',
    inserts: '0 inserts (uses M5 T-nuts)',
    orientation: 'Flat on bed (0 supports)',
    stlHref: '/downloads/stl/arch_knuckle.stl',
    stepHref: '/downloads/step/arch_knuckle.step'
  },
  {
    stlFile: 'camera_boom_bracket.stl',
    stepFile: 'camera_boom_bracket.step',
    title: '2020 Camera Boom Bracket (Option A / B Variant)',
    qty: '1×',
    bbox: '2020 T-slot mount',
    inserts: 'M5 T-nut mount',
    orientation: 'Flat on bed (0 supports)',
    stlHref: '/downloads/stl/camera_boom_bracket.stl',
    stepHref: '/downloads/step/camera_boom_bracket.step'
  }
]

const assemblyAndCalibration = [
  {
    file: 'wyze_scanner_assembly.step',
    badge: 'Compact Printed Rig · STEP',
    title: 'Compact Printed Rig Assembly (STEP)',
    desc: 'Full parametric build123d STEP assembly of the 7-part Wyze Cam Pan turntable rig.',
    href: '/downloads/step/wyze_scanner_assembly.step',
    primary: true
  },
  {
    file: 'turntable_v2.step',
    badge: 'Option C · 2020 Direct-Bolted Arch',
    title: '2020 Extrusion Rig — Option C (STEP)',
    desc: 'Master 2020 aluminum T-slot assembly with 6031K16 bearing, NEMA 17, Mean Well RD-50B, and 3-segment bolted arch.',
    href: '/downloads/step/turntable_v2.step',
    primary: true
  },
  {
    file: 'turntable_v2_printed_arc.step',
    badge: 'Option B · 2020 Base + Printed Arc',
    title: '2020 Base + Printed Arc (STEP)',
    desc: 'Hybrid variation combining the 2020 NEMA 17 base with the 3D-printed circular camera arc.',
    href: '/downloads/step/turntable_v2_printed_arc.step',
    primary: false
  },
  {
    file: 'turntable_v2_3seg.step',
    badge: 'Option A · Full McMaster Pivot Arch',
    title: '2020 Pivot Arch — Option A (STEP)',
    desc: 'Full McMaster 5537T82 locking pivot + 3136N53 camera rotation mount assembly.',
    href: '/downloads/step/turntable_v2_3seg.step',
    primary: false
  },
  {
    file: 'wyze_scanner_assembly.glb',
    badge: '3D glTF 2.0 Assembly',
    title: 'Compact Rig 3D Viewer Bundle (GLB)',
    desc: 'Lightweight 3D glTF 2.0 binary scene for instant inspection in desktop or browser 3D viewers.',
    href: '/downloads/glb/wyze_scanner_assembly.glb',
    primary: false
  },
  {
    file: 'charuco_platter_160mm.svg',
    badge: '1:1 Metric Calibration Target',
    title: '160 mm ChArUco Platter Mat (SVG)',
    desc: 'Print at 100% scale on matte paper or sticker stock, verify the 50.0 mm calibration bar with calipers, and mount on either platter.',
    href: '/downloads/calibration/charuco_platter_160mm.svg',
    primary: true
  }
]
</script>

<template>
  <div>
    <h2>1. Compact Printed Rig (7 Zero-Support STLs &amp; STEPs)</h2>
    <p class="dl-lead">
      Minimal-hardware build using a stock Wyze Cam Pan v1 as the motorized turntable. All parts print flat on a <strong>Prusa MK3.5S (250 × 210 × 210 mm)</strong> with <strong>0.20 mm layer height</strong>, <strong>4 perimeters</strong>, and <strong>25% gyroid infill</strong>.
    </p>
    <div class="dl-grid">
      <div v-for="p in compactParts" :key="p.stlFile" class="dl-card">
        <div>
          <div class="dl-top">
            <code>{{ p.stlFile }}</code>
            <span class="dl-badge">Qty {{ p.qty }}</span>
          </div>
          <h3>{{ p.title }}</h3>
          <ul class="dl-specs">
            <li><strong>Bounding Box:</strong> {{ p.bbox }}</li>
            <li><strong>Hardware:</strong> {{ p.inserts }}</li>
            <li><strong>Orientation:</strong> {{ p.orientation }}</li>
          </ul>
        </div>
        <div class="dl-actions">
          <a :href="withBase(p.stlHref)" :download="p.stlFile" class="dl-btn">
            Download STL
          </a>
          <a :href="withBase(p.stepHref)" :download="p.stepFile" class="dl-btn dl-btn-alt">
            Download STEP
          </a>
        </div>
      </div>
    </div>

    <h2>2. 2020 Extrusion Hardware Variation (<code>turntable_v2</code> Printed Parts)</h2>
    <p class="dl-lead">
      Rigid 20×20 mm T-slot aluminum framing + <code>6031K16</code> slew bearing + <code>6627T91</code> NEMA 17 direct-drive variation. Also reuses 5× <code>wyze_v2_cradle.stl</code> and 5× <code>m12_focus_ring.stl</code> from Section 1.
    </p>
    <div class="dl-grid">
      <div v-for="p in extrusionParts" :key="p.stlFile" class="dl-card dl-card-hw">
        <div>
          <div class="dl-top">
            <code>{{ p.stlFile }}</code>
            <span class="dl-badge">Qty {{ p.qty }}</span>
          </div>
          <h3>{{ p.title }}</h3>
          <ul class="dl-specs">
            <li><strong>Bounding Box:</strong> {{ p.bbox }}</li>
            <li><strong>Hardware:</strong> {{ p.inserts }}</li>
            <li><strong>Orientation:</strong> {{ p.orientation }}</li>
          </ul>
        </div>
        <div class="dl-actions">
          <a :href="withBase(p.stlHref)" :download="p.stlFile" class="dl-btn">
            Download STL
          </a>
          <a :href="withBase(p.stepHref)" :download="p.stepFile" class="dl-btn dl-btn-alt">
            Download STEP
          </a>
        </div>
      </div>
    </div>

    <h2>3. Full Assemblies &amp; 1:1 ChArUco Calibration Target</h2>
    <div class="dl-grid">
      <div v-for="item in assemblyAndCalibration" :key="item.file" class="dl-card">
        <div>
          <div class="dl-top">
            <code>{{ item.file }}</code>
            <span class="dl-badge">{{ item.badge }}</span>
          </div>
          <h3>{{ item.title }}</h3>
          <p class="dl-desc">{{ item.desc }}</p>
        </div>
        <a
          :href="withBase(item.href)"
          :download="item.file"
          :class="item.primary ? 'dl-btn' : 'dl-btn dl-btn-alt'"
        >
          Download {{ item.file }}
        </a>
      </div>
    </div>
  </div>
</template>

<style scoped>
.dl-lead {
  color: var(--vp-c-text-2);
  margin-bottom: 16px;
}

.dl-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(290px, 1fr));
  gap: 16px;
  margin: 16px 0 28px;
}

.dl-card {
  background: var(--vp-c-bg-soft);
  border: 1px solid var(--vp-c-divider);
  border-radius: 12px;
  padding: 16px;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
}

.dl-card-hw {
  border-color: rgba(249, 115, 22, 0.35);
}

.dl-top {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 8px;
  flex-wrap: wrap;
  margin-bottom: 8px;
}

.dl-badge {
  font-size: 0.74rem;
  padding: 2px 8px;
  border-radius: 999px;
  background: rgba(34, 197, 94, 0.15);
  color: #4ade80;
  font-weight: 600;
}

.dl-card h3 {
  margin: 4px 0 8px;
  font-size: 1rem;
}

.dl-specs {
  margin: 0 0 14px;
  padding-left: 18px;
  font-size: 0.85rem;
  color: var(--vp-c-text-2);
}

.dl-desc {
  font-size: 0.86rem;
  color: var(--vp-c-text-2);
  margin: 8px 0 14px;
}

.dl-actions {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 8px;
}

.dl-btn {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  min-height: 36px;
  padding: 7px 12px;
  border-radius: 8px;
  background: #2563eb;
  color: #ffffff !important;
  font-size: 0.84rem;
  font-weight: 600;
  text-decoration: none !important;
}

.dl-btn:hover {
  background: #1d4ed8;
}

.dl-btn-alt {
  background: rgba(59, 130, 246, 0.16);
  border: 1px solid rgba(59, 130, 246, 0.45);
  color: #93c5fd !important;
}
</style>
