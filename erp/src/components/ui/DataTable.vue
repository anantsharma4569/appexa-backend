<script setup>
/**
 * The table every list screen is built from.
 *
 * Owns the keyboard model the design specifies — arrows move the selection,
 * Enter opens, Home/End jump — so each screen does not reimplement it. The
 * selected row is kept in view as it moves.
 */
import { nextTick, onBeforeUnmount, onMounted, ref, watch } from 'vue'
import { money, shortDate } from '@/api'
import StatusPill from './StatusPill.vue'

const props = defineProps({
  // [{ field, label, kind }] — kind: text | money | date | bool | docstatus | status
  columns: { type: Array, required: true },
  rows: { type: Array, default: () => [] },
  loading: { type: Boolean, default: false },
  error: { type: String, default: '' },
  emptyText: { type: String, default: 'No records yet.' },
  rowKey: { type: String, default: 'name' },
  // Off when the screen has another focus target, e.g. a form alongside.
  keyboard: { type: Boolean, default: true },
})
const emit = defineEmits(['open', 'select'])

const selected = ref(0)
const body = ref(null)

watch(
  () => props.rows,
  () => {
    selected.value = 0
  },
)

watch(selected, (i) => {
  emit('select', props.rows[i])
  nextTick(() => {
    body.value?.querySelector(`tr[data-i="${i}"]`)?.scrollIntoView({ block: 'nearest' })
  })
})

const DOCSTATUS = ['Draft', 'Submitted', 'Cancelled']

function cell(row, col) {
  const v = row[col.field]
  if (col.kind === 'money') return money(v)
  if (col.kind === 'date') return shortDate(v)
  if (col.kind === 'bool') return v ? 'Yes' : 'No'
  if (col.kind === 'docstatus') return DOCSTATUS[v] ?? '—'
  return v === null || v === undefined || v === '' ? '—' : String(v)
}

function onKey(e) {
  if (!props.keyboard || !props.rows.length) return
  // Leave typing alone; only Enter means "open" while in a field.
  const typing = ['INPUT', 'TEXTAREA', 'SELECT'].includes(document.activeElement?.tagName)

  if (e.key === 'ArrowDown') {
    e.preventDefault()
    selected.value = Math.min(selected.value + 1, props.rows.length - 1)
  } else if (e.key === 'ArrowUp') {
    e.preventDefault()
    selected.value = Math.max(selected.value - 1, 0)
  } else if (e.key === 'Home' && !typing) {
    e.preventDefault()
    selected.value = 0
  } else if (e.key === 'End' && !typing) {
    e.preventDefault()
    selected.value = props.rows.length - 1
  } else if (e.key === 'Enter' && !typing) {
    e.preventDefault()
    emit('open', props.rows[selected.value])
  }
}

onMounted(() => window.addEventListener('keydown', onKey))
onBeforeUnmount(() => window.removeEventListener('keydown', onKey))

defineExpose({ selectedRow: () => props.rows[selected.value] })
</script>

<template>
  <div class="wrap">
    <p v-if="error" class="error" role="alert">{{ error }}</p>
    <p v-else-if="loading" class="empty">Loading…</p>
    <p v-else-if="!rows.length" class="empty">{{ emptyText }}</p>

    <div v-else ref="body" class="scroll">
      <table class="table">
        <thead>
          <tr>
            <th v-for="c in columns" :key="c.field" :class="{ num: c.kind === 'money' }">
              {{ c.label }}
            </th>
          </tr>
        </thead>
        <tbody>
          <tr
            v-for="(row, i) in rows"
            :key="row[rowKey] || i"
            :data-i="i"
            :aria-selected="i === selected"
            @click="selected = i"
            @dblclick="emit('open', row)"
          >
            <td v-for="c in columns" :key="c.field" :class="{ num: c.kind === 'money' }">
              <StatusPill v-if="c.kind === 'status'" :value="row[c.field]" />
              <template v-else>{{ cell(row, c) }}</template>
            </td>
          </tr>
        </tbody>
      </table>
    </div>
  </div>
</template>

<style scoped>
.wrap {
  flex: 1;
  min-height: 0;
  display: flex;
  flex-direction: column;
}
.scroll {
  flex: 1;
  min-height: 0;
  overflow: auto;
}
.error {
  margin: 0;
  padding: 16px;
  color: var(--red);
  font-size: 13px;
}
</style>
