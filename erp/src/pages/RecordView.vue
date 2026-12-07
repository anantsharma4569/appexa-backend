<script setup>
/**
 * Opens any record inside the ERP — the replacement for sending people to the
 * Frappe desk. Header fields, child rows, and the submit/cancel actions a
 * submittable document needs.
 *
 * Field metadata is not readable by the accountant role, so what to show comes
 * from details.js rather than Frappe's meta API.
 */
import { computed, onBeforeUnmount, onMounted, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { getDoc, method, money, shortDate } from '@/api'
import { detailFor } from '@/details'
import StatusPill from '@/components/ui/StatusPill.vue'

const route = useRoute()
const router = useRouter()

const doctype = computed(() => String(route.params.doctype || ''))
const name = computed(() => String(route.params.name || ''))
const spec = computed(() => detailFor(doctype.value))

const doc = ref(null)
const loading = ref(true)
const error = ref('')
const busy = ref('')
const toast = ref('')

const DOCSTATUS = ['Draft', 'Submitted', 'Cancelled']

async function load() {
  loading.value = true
  error.value = ''
  try {
    doc.value = await getDoc(doctype.value, name.value)
  } catch (e) {
    error.value =
      e.status === 403
        ? `You do not have permission to open this ${doctype.value}.`
        : e.message
  } finally {
    loading.value = false
  }
}

/** Fall back to whatever the document has, so nothing is a dead end. */
const headerFields = computed(() => {
  if (!doc.value) return []
  if (spec.value?.fields) return spec.value.fields
  const skip = new Set(['name', 'owner', 'idx', 'doctype'])
  return Object.keys(doc.value)
    .filter((k) => !skip.has(k) && !k.startsWith('_') && typeof doc.value[k] !== 'object')
    .slice(0, 12)
    .map((k) => ({ field: k, label: k.replace(/_/g, ' '), kind: 'text' }))
})

const childRows = computed(() => {
  const t = spec.value?.table
  return t && Array.isArray(doc.value?.[t.field]) ? doc.value[t.field] : []
})

function show(row, col) {
  const v = row[col.field]
  if (col.kind === 'money') return money(v)
  if (col.kind === 'number') return Number(v || 0).toLocaleString('en-IN')
  if (col.kind === 'date') return shortDate(v)
  if (col.kind === 'bool') return v ? 'Yes' : 'No'
  if (col.kind === 'docstatus') return DOCSTATUS[v] ?? '—'
  return v === null || v === undefined || v === '' ? '—' : String(v)
}

const canSubmit = computed(() => spec.value?.submittable && doc.value?.docstatus === 0)
const canCancel = computed(() => spec.value?.submittable && doc.value?.docstatus === 1)

async function run(action) {
  busy.value = action
  error.value = ''
  try {
    await method(`frappe.client.${action}`, { doc: { ...doc.value } })
    toast.value = action === 'submit' ? 'Document submitted' : 'Document cancelled'
    await load()
  } catch (e) {
    error.value = e.message
  } finally {
    busy.value = ''
  }
}

const back = () => router.back()

function onKey(e) {
  if (e.key === 'Escape') back()
}

onMounted(() => {
  load()
  window.addEventListener('keydown', onKey)
})
onBeforeUnmount(() => window.removeEventListener('keydown', onKey))
</script>

<template>
  <section class="screen">
    <header class="bar">
      <div class="left">
        <button type="button" class="back" aria-label="Back" @click="back">
          <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true">
            <path d="M15 18l-6-6 6-6" />
          </svg>
        </button>
        <div>
          <h1>{{ doc && spec?.title ? spec.title(doc) : name }}</h1>
          <p class="muted sub">
            {{ doctype }}<template v-if="doc && spec?.subtitle"> · {{ spec.subtitle(doc) }}</template>
          </p>
        </div>
      </div>
      <div class="actions">
        <button v-if="canSubmit" type="button" class="btn btn-primary" :disabled="busy" @click="run('submit')">
          {{ busy === 'submit' ? 'Submitting…' : 'Submit' }}
        </button>
        <button v-if="canCancel" type="button" class="btn" :disabled="busy" @click="run('cancel')">
          {{ busy === 'cancel' ? 'Cancelling…' : 'Cancel document' }}
        </button>
        <button type="button" class="btn" @click="back">Close <span class="kbd">Esc</span></button>
      </div>
    </header>

    <p v-if="error" class="formerr" role="alert">{{ error }}</p>
    <p v-if="toast" class="ok" role="status">{{ toast }}</p>
    <p v-if="loading" class="empty">Loading…</p>

    <template v-else-if="doc">
      <section class="card block">
        <dl class="fields">
          <div v-for="fld in headerFields" :key="fld.field">
            <dt class="muted">{{ fld.label }}</dt>
            <dd>
              <StatusPill v-if="fld.kind === 'status'" :value="doc[fld.field]" />
              <template v-else>{{ show(doc, fld) }}</template>
            </dd>
          </div>
        </dl>
      </section>

      <section v-if="childRows.length" class="card block">
        <h2>{{ spec.table.field === 'items' ? 'Items' : spec.table.field }}</h2>
        <div class="scroll">
          <table class="table">
            <thead>
              <tr>
                <th v-for="c in spec.table.columns" :key="c.field" :class="{ num: c.kind === 'money' || c.kind === 'number' }">
                  {{ c.label }}
                </th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="(row, i) in childRows" :key="i">
                <td v-for="c in spec.table.columns" :key="c.field" :class="{ num: c.kind === 'money' || c.kind === 'number' }">
                  {{ show(row, c) }}
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </section>

      <p v-if="!spec" class="muted foot">
        This record type has no tailored layout yet, so its main fields are shown as stored.
      </p>
    </template>
  </section>
</template>

<style scoped>
.screen {
  display: flex;
  flex-direction: column;
  gap: 14px;
  padding: 16px 24px 20px;
  flex: 1;
  min-height: 0;
}
.bar {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
}
.left {
  display: flex;
  align-items: center;
  gap: 12px;
}
.back {
  width: 40px;
  height: 40px;
  flex: none;
  border: 1px solid var(--line2);
  border-radius: 8px;
  background: var(--surf);
  color: var(--text);
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
}
.back:hover {
  background: var(--hover);
}
h1 {
  font-size: 20px;
  font-weight: 700;
}
.sub {
  margin: 2px 0 0;
  font-size: 12px;
}
.actions {
  display: flex;
  gap: 8px;
}
.block {
  padding: 16px 18px;
  display: flex;
  flex-direction: column;
  gap: 12px;
  overflow: hidden;
}
.block h2 {
  font-size: 14px;
  font-weight: 600;
}
.fields {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(190px, 1fr));
  gap: 14px 20px;
  margin: 0;
}
.fields dt {
  font-size: 12px;
  margin-bottom: 3px;
}
.fields dd {
  margin: 0;
  font-size: 14px;
  font-variant-numeric: tabular-nums;
  overflow-wrap: anywhere;
}
.scroll {
  overflow: auto;
}
.ok {
  margin: 0;
  padding: 10px 12px;
  border-radius: 8px;
  background: var(--green-soft);
  color: var(--green);
  font-size: 13px;
}
.foot {
  font-size: 12px;
  margin: 0;
}
</style>
