<script setup lang="ts">
import { computed, ref } from 'vue'

type Mode = 'exact' | 'bulk'

const mode = ref<Mode>('exact')
const copied = ref(false)

const exactLines = [
  '6031K16 1',
  '6627T91 1',
  '9506T2 1',
  '5537T228 2',
  '5537T011 4',
  '5537T851 3',
  '5537T282 1',
  '5537T498 3',
  '5537T14 6',
  '5278N44 16',
  '91292A125 16',
  '93475A240 16',
  '5278N42 5',
  '91292A112 12',
  '93475A210 4',
  '91292A114 15',
  '91828A211 1'
]

const bulkLines = [
  '6031K16 1',
  '6627T91 1',
  '9506T2 1',
  '5537T228 2',
  '5537T011 4',
  '5537T851 3',
  '5537T282 1',
  '5537T498 3',
  '5537T14 6',
  '5278N44 16',
  '91292A125 1',
  '93475A240 1',
  '5278N42 5',
  '91292A112 1',
  '93475A210 1',
  '91292A114 1',
  '91828A211 1'
]

const textBlock = computed(() =>
  (mode.value === 'exact' ? exactLines : bulkLines).join('\n')
)

async function copyList() {
  try {
    await navigator.clipboard.writeText(textBlock.value)
    copied.value = true
    setTimeout(() => {
      copied.value = false
    }, 2000)
  } catch {
    copied.value = false
  }
}
</script>

<template>
  <div class="qo-card">
    <div class="qo-header">
      <div>
        <h3>McMaster-Carr Quick-Order Paste List (2020 Extrusion Variation)</h3>
        <p class="qo-sub">
          Copy and paste directly into <strong>mcmaster.com/orders</strong> → <em>Paste part numbers and quantities</em>.
        </p>
      </div>
      <div class="qo-tabs">
        <button
          type="button"
          :class="['qo-tab', { active: mode === 'exact' }]"
          @click="mode = 'exact'"
        >
          Exact Rig Quantities
        </button>
        <button
          type="button"
          :class="['qo-tab', { active: mode === 'bulk' }]"
          @click="mode = 'bulk'"
        >
          1-Pack Fastener Mode
        </button>
      </div>
    </div>

    <pre class="qo-pre"><code>{{ textBlock }}</code></pre>

    <div class="qo-footer">
      <span class="qo-note">
        {{
          mode === 'exact'
            ? 'Option C (turntable_v2): 2020 framing, 6031K16 bearing, NEMA 17 stepper, shaft collar, T-nuts &amp; exact fastener counts.'
            : '1-pack mode orders 1 standard pack per M3/M5 screw, washer &amp; nut SKU (with spares left over).'
        }}
      </span>
      <button type="button" class="qo-copy" @click="copyList">
        {{ copied ? 'Copied ✓' : 'Copy Paste List' }}
      </button>
    </div>
  </div>
</template>

<style scoped>
.qo-card {
  background: var(--vp-c-bg-soft);
  border: 1px solid var(--vp-c-divider);
  border-radius: 12px;
  padding: 18px;
  margin: 20px 0 28px;
}

.qo-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  gap: 12px;
  flex-wrap: wrap;
  margin-bottom: 12px;
}

.qo-header h3 {
  margin: 0 0 4px;
  font-size: 1.02rem;
}

.qo-sub {
  margin: 0;
  font-size: 0.86rem;
  color: var(--vp-c-text-2);
}

.qo-tabs {
  display: flex;
  gap: 6px;
  flex-wrap: wrap;
}

.qo-tab {
  padding: 6px 12px;
  border-radius: 8px;
  border: 1px solid var(--vp-c-divider);
  background: var(--vp-c-bg);
  color: var(--vp-c-text-2);
  font-size: 0.82rem;
  font-weight: 600;
  cursor: pointer;
}

.qo-tab.active {
  background: rgba(59, 130, 246, 0.16);
  border-color: var(--vp-c-brand-1);
  color: #93c5fd;
}

.qo-pre {
  background: #0b1120;
  border: 1px solid var(--vp-c-divider);
  border-radius: 8px;
  padding: 12px 14px;
  margin: 0 0 12px;
  font-size: 0.84rem;
  line-height: 1.45;
  overflow-x: auto;
}

.qo-footer {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 12px;
  flex-wrap: wrap;
}

.qo-note {
  font-size: 0.82rem;
  color: var(--vp-c-text-2);
}

.qo-copy {
  padding: 7px 14px;
  border-radius: 8px;
  border: none;
  background: #2563eb;
  color: #ffffff;
  font-size: 0.84rem;
  font-weight: 600;
  cursor: pointer;
}

.qo-copy:hover {
  background: #1d4ed8;
}
</style>
