<script setup>
/** A document status as a coloured pill. Tone is read from the word itself,
 *  so any ERPNext status renders sensibly without a per-screen mapping. */
import { computed } from 'vue'

const props = defineProps({ value: { type: [String, Number], default: '' } })

const GREEN = ['paid', 'completed', 'submitted', 'active', 'closed', 'received']
const RED = ['overdue', 'cancelled', 'expired', 'failed', 'stopped']
const AMBER = ['unpaid', 'draft', 'to bill', 'to deliver', 'pending', 'partly paid']

const tone = computed(() => {
  const v = String(props.value ?? '').toLowerCase()
  if (GREEN.includes(v)) return 'green'
  if (RED.includes(v)) return 'red'
  if (AMBER.includes(v)) return 'amber'
  return 'gray'
})
</script>

<template>
  <span class="pill" :class="`pill-${tone}`">{{ value || '—' }}</span>
</template>
