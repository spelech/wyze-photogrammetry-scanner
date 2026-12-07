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

const printedParts: PartItem[] = [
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
    title: '7. M12 Macro Focus Gear Ring (240 mm Working Distance)',
    qty: '5×',
    bbox: '34.4 × 28.0 × 7.0 mm',
    inserts: '1× M3 insert each (5 total)',
    orientation: 'Flat on bed (0 supports)',
    stlHref: '/downloads/stl/m12_focus_ring.stl',
    stepHref: '/downloads/step/m12_focus_ring.step'
  }
]

const assemblyAndCalibration = [
  {
    file: 'wyze_scanner_assembly.step',
    badge: 'Full Rig STEP · 344 × 160 × 381.5 mm',
    title: 'Full Scanner Assembly (STEP)',
    desc: 'Complete parametric build123d STEP assembly of all 7 printed modules with reference Wyze Cam v2 and Cam Pan envelopes.',
    href: '/downloads/step/wyze_scanner_assembly.step',
    primary: true
  },
  {
    file: 'wyze_scanner_assembly.glb',
    badge: '3D glTF 2.0 Assembly',
    title: 'Full Scanner Assembly (GLB)',
    desc: 'Lightweight 3D glTF 2.0 binary scene for instant inspection in desktop or browser 3D viewers.',
    href: '/downloads/glb/wyze_scanner_assembly.glb',
    primary: false
  },
  {
    file: 'charuco_platter_160mm.svg',
    badge: '1:1 Metric Calibration Target',
    title: '160 mm ChArUco Platter Mat (SVG)',
    desc: 'Print at 100% scale on matte paper or sticker stock, verify the 50.0 mm calibration bar with calipers, and mount on turntable_platter.stl.',
    href: '/downloads/calibration/charuco_platter_160mm.svg',
    primary: true
  }
]
</script>

<template>
  <div>
    <h2>1. Printable Parts (7 Zero-Support STLs &amp; Parametric STEPs)</h2>
    <p class="dl-lead">
      All 7 modules fit on a <strong>Prusa MK3.5S (250 × 210 × 210 mm)</strong> build sheet using <strong>0.20 mm layer height</strong>, <strong>4 perimeters</strong>, and <strong>25% gyroid infill</strong> in matte dark grey/black PETG or PLA.
    </p>
    <div class="dl-grid">
      <div v-for="p in printedParts" :key="p.stlFile" class="dl-card">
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

    <h2>2. Full Assembly &amp; 1:1 ChArUco Calibration Target</h2>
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
