<script setup>
/**
 * Item master — create and edit, following the design's master-form template.
 *
 * General and pricing on the left, live stock context on the right. Ctrl+S
 * saves, Escape returns to the list. The pharma fields (composition, schedule,
 * MRP/PTR/PTS) are Custom Fields this app adds to ERPNext's Item.
 */
import { computed, onBeforeUnmount, onMounted, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { createDoc, getDoc, getList, method, money, shortDate } from '@/api'
import LookupInput from '@/components/ui/LookupInput.vue'

const route = useRoute()
const router = useRouter()

const name = computed(() => route.params.name || '')
const isNew = computed(() => !name.value)

const doc = ref(blank())
const loading = ref(false)
const saving = ref(false)
const error = ref('')
const toast = ref('')

const batches = ref([])
const lastPurchase = ref(null)
const substitutes = ref([])

function blank() {
  return {
    item_name: '',
    item_code: '',
    item_group: '',
    stock_uom: 'Nos',
    brand: '',
    description: '',
    disabled: 0,
    is_stock_item: 1,
    has_batch_no: 1,
    create_new_batch: 1,
    standard_rate: 0,
    custom_composition: '',
    custom_schedule: 'None',
    custom_pack: '',
    custom_rack: '',
    custom_cold_chain: 0,
    custom_mrp: 0,
    custom_ptr: 0,
    custom_pts: 0,
    custom_min_sale_rate: 0,
    custom_block_short_expiry_days: 180,
  }
}

/** Margin on PTS, the figure the design shows as calculated. */
const margin = computed(() => {
  const pts = Number(doc.value.custom_pts || 0)
  const rate = Number(doc.value.standard_rate || 0)
  if (!pts || !rate) return '—'
  return `${(((rate - pts) / pts) * 100).toFixed(1)}%`
})

async function load() {
  if (isNew.value) {
    doc.value = blank()
    return
  }
  loading.value = true
  error.value = ''
  try {
    doc.value = { ...blank(), ...(await getDoc('Item', name.value)) }
    await Promise.all([loadBatches(), loadLastPurchase(), loadSubstitutes()])
  } catch (e) {
    error.value = e.status === 403 ? 'You do not have permission to open this item.' : e.message
  } finally {
    loading.value = false
  }
}

async function loadBatches() {
  batches.value = await getList('Batch', {
    fields: ['name', 'batch_qty', 'expiry_date'],
    filters: { item: name.value },
    order_by: 'expiry_date asc',
    limit: 10,
  }).catch(() => [])
}

async function loadLastPurchase() {
  const rows = await method('frappe.client.get_list', {
    doctype: 'Purchase Invoice Item',
    filters: { item_code: name.value, docstatus: 1 },
    fields: ['parent', 'qty', 'rate', 'creation'],
    order_by: 'creation desc',
    limit_page_length: 1,
    parent: 'Purchase Invoice',
  }).catch(() => null)
  lastPurchase.value = rows?.[0] || null
}

async function loadSubstitutes() {
  const salt = doc.value.custom_composition
  if (!salt) return
  substitutes.value = await getList('Item', {
    fields: ['name', 'item_name'],
    filters: { custom_composition: salt, name: ['!=', name.value], disabled: 0 },
    limit: 6,
  }).catch(() => [])
}

async function save() {
  error.value = ''
  if (!doc.value.item_name.trim()) {
    error.value = 'Item name is required.'
    return
  }
  if (!doc.value.item_group) {
    error.value = 'Choose an item group.'
    return
  }
  saving.value = true
  try {
    if (isNew.value) {
      const created = await createDoc({
        doctype: 'Item',
        ...doc.value,
        item_code: doc.value.item_code || doc.value.item_name,
      })
      toast.value = `Item “${created.item_name}” created`
      router.replace(`/masters/item/${encodeURIComponent(created.name)}`)
    } else {
      await method('frappe.client.set_value', {
        doctype: 'Item',
        name: name.value,
        fieldname: editableFields(),
      })
      toast.value = `Item “${doc.value.item_name}” saved`
    }
  } catch (e) {
    error.value = e.message
  } finally {
    saving.value = false
  }
}

/** Only the fields this form owns — never the whole doc back. */
function editableFields() {
  const f = {}
  for (const key of [
    'item_name', 'item_group', 'stock_uom', 'brand', 'description', 'disabled',
    'has_batch_no', 'standard_rate', 'custom_composition', 'custom_schedule',
    'custom_pack', 'custom_rack', 'custom_cold_chain', 'custom_mrp', 'custom_ptr',
    'custom_pts', 'custom_min_sale_rate', 'custom_block_short_expiry_days',
  ]) {
    f[key] = doc.value[key]
  }
  return f
}

function onKey(e) {
  if (e.key === 's' && (e.ctrlKey || e.metaKey)) {
    e.preventDefault()
    save()
  } else if (e.key === 'Escape') {
    router.push('/masters/item')
  }
}

onMounted(() => {
  load()
  window.addEventListener('keydown', onKey)
})
onBeforeUnmount(() => window.removeEventListener('keydown', onKey))

const expiryTone = (date) => {
  if (!date) return ''
  const days = (new Date(date) - Date.now()) / 864e5
  if (days < 0) return 'bad'
  if (days < 180) return 'warn'
  return ''
}
</script>

<template>
  <section class="screen">
    <header class="bar">
      <div class="left">
        <button type="button" class="back" aria-label="Back to item list" @click="router.push('/masters/item')">
          <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true">
            <path d="M15 18l-6-6 6-6" />
          </svg>
        </button>
        <div>
          <h1>{{ isNew ? 'New item' : `Edit item · ${doc.item_name || name}` }}</h1>
          <p class="muted sub">
            <template v-if="isNew">Saved to ERPNext as an Item</template>
            <template v-else>Code {{ name }}</template>
          </p>
        </div>
      </div>
      <div class="actions">
        <button type="button" class="btn" @click="router.push('/masters/item')">
          Cancel <span class="kbd">Esc</span>
        </button>
        <button type="button" class="btn btn-primary" :disabled="saving" @click="save">
          {{ saving ? 'Saving…' : 'Save' }} <span class="kbd dark">Ctrl+S</span>
        </button>
      </div>
    </header>

    <p v-if="error" class="formerr" role="alert">{{ error }}</p>
    <p v-if="toast" class="ok" role="status">{{ toast }}</p>
    <p v-if="loading" class="empty">Loading…</p>

    <div v-else class="cols">
      <div class="main">
        <section class="card block">
          <h2>General</h2>
          <div class="grid">
            <div class="field span2">
              <label for="item_name">Item name <span class="req">*</span></label>
              <input id="item_name" v-model="doc.item_name" class="input" type="text" />
            </div>
            <div class="field">
              <label for="item_code">Item code</label>
              <input id="item_code" v-model="doc.item_code" class="input" type="text"
                :disabled="!isNew" :placeholder="isNew ? 'Blank = use the name' : ''" />
            </div>
            <LookupInput v-model="doc.item_group" doctype="Item Group" label="Item group *"
              :filters="{ is_group: 0 }" placeholder="Choose a group…" />

            <div class="field span2">
              <label for="composition">Salt / composition</label>
              <input id="composition" v-model="doc.custom_composition" class="input" type="text"
                placeholder="e.g. Ceftriaxone sodium 1 g" />
            </div>
            <LookupInput v-model="doc.brand" doctype="Brand" label="Company / manufacturer"
              placeholder="Optional…" />
            <div class="field">
              <label for="schedule">Drug schedule</label>
              <select id="schedule" v-model="doc.custom_schedule" class="input">
                <option>None</option><option>H</option><option>H1</option><option>X</option>
              </select>
            </div>

            <div class="field">
              <label for="pack">Packing</label>
              <input id="pack" v-model="doc.custom_pack" class="input" type="text" placeholder="1 Vial" />
            </div>
            <div class="field">
              <label for="rack">Rack</label>
              <input id="rack" v-model="doc.custom_rack" class="input" type="text" />
            </div>
            <LookupInput v-model="doc.stock_uom" doctype="UOM" label="Unit *" placeholder="Nos, Vial, Box…" />
          </div>
        </section>

        <section class="card block">
          <h2>Rates <span class="muted note">Margin is calculated</span></h2>
          <div class="grid">
            <div class="field">
              <label for="pts">Purchase rate (PTS) ₹</label>
              <input id="pts" v-model.number="doc.custom_pts" class="input" type="number" step="0.01" />
            </div>
            <div class="field">
              <label for="ptr">PTR ₹</label>
              <input id="ptr" v-model.number="doc.custom_ptr" class="input" type="number" step="0.01" />
            </div>
            <div class="field">
              <label for="mrp">MRP ₹</label>
              <input id="mrp" v-model.number="doc.custom_mrp" class="input" type="number" step="0.01" />
            </div>
            <div class="field">
              <label for="rate">Sale rate ₹</label>
              <input id="rate" v-model.number="doc.standard_rate" class="input" type="number" step="0.01" />
            </div>
            <div class="field">
              <label>Margin on PTS</label>
              <input class="input ro" type="text" :value="margin" readonly />
            </div>
            <div class="field">
              <label for="minrate">Min sale rate ₹</label>
              <input id="minrate" v-model.number="doc.custom_min_sale_rate" class="input" type="number" step="0.01" />
            </div>
          </div>
        </section>

        <section class="card block">
          <h2>Stock control</h2>
          <div class="toggles">
            <label class="toggle">
              <span>
                <strong>Batch-wise stock</strong>
                <span class="muted hint">Ask for a batch on every sale and purchase</span>
              </span>
              <input v-model="doc.has_batch_no" type="checkbox" :true-value="1" :false-value="0" />
            </label>
            <label class="toggle">
              <span>
                <strong>Cold chain item</strong>
                <span class="muted hint">Store at 2–8 °C, printed on the invoice</span>
              </span>
              <input v-model="doc.custom_cold_chain" type="checkbox" :true-value="1" :false-value="0" />
            </label>
            <label class="toggle">
              <span>
                <strong>Block short expiry</strong>
                <span class="muted hint">Refuse batches expiring within this many days</span>
              </span>
              <input v-model.number="doc.custom_block_short_expiry_days" class="input days" type="number" min="0" />
            </label>
            <label class="toggle">
              <span>
                <strong>Disabled</strong>
                <span class="muted hint">Hidden from billing and lists</span>
              </span>
              <input v-model="doc.disabled" type="checkbox" :true-value="1" :false-value="0" />
            </label>
          </div>
        </section>
      </div>

      <aside class="aside">
        <section class="card block">
          <h2>Stock by batch</h2>
          <p v-if="isNew" class="muted small">Available once the item is saved.</p>
          <p v-else-if="!batches.length" class="muted small">No batches yet.</p>
          <template v-else>
            <div v-for="b in batches" :key="b.name" class="brow">
              <span>{{ b.name }}</span>
              <span :class="expiryTone(b.expiry_date)">{{ shortDate(b.expiry_date) }}</span>
              <span class="num">{{ money(b.batch_qty) }}</span>
            </div>
          </template>
        </section>

        <section class="card block">
          <h2>Last purchase</h2>
          <p v-if="!lastPurchase" class="muted small">No purchase recorded.</p>
          <template v-else>
            <p class="small">{{ lastPurchase.parent }}</p>
            <p class="muted small">
              {{ money(lastPurchase.qty) }} @ ₹{{ money(lastPurchase.rate) }}
            </p>
          </template>
        </section>

        <section class="card block">
          <h2>Substitutes</h2>
          <p v-if="!doc.custom_composition" class="muted small">Set a composition to find substitutes.</p>
          <p v-else-if="!substitutes.length" class="muted small">
            No other item with this composition.
          </p>
          <template v-else>
            <p class="muted small">Same salt: {{ doc.custom_composition }}</p>
            <div v-for="s in substitutes" :key="s.name" class="brow two">
              <span>{{ s.item_name }}</span>
              <span class="muted">{{ s.name }}</span>
            </div>
          </template>
        </section>
      </aside>
    </div>

    <footer class="hints muted">
      <span><span class="kbd">Ctrl+S</span> save</span>
      <span><span class="kbd">Esc</span> cancel</span>
    </footer>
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
.kbd.dark {
  background: rgba(255, 255, 255, 0.22);
  border-color: transparent;
  color: inherit;
}
.cols {
  display: grid;
  grid-template-columns: minmax(0, 1fr) 320px;
  gap: 14px;
  align-items: start;
}
.main,
.aside {
  display: flex;
  flex-direction: column;
  gap: 14px;
  min-width: 0;
}
.block {
  padding: 16px 18px;
  display: flex;
  flex-direction: column;
  gap: 12px;
}
.block h2 {
  font-size: 14px;
  font-weight: 600;
  display: flex;
  justify-content: space-between;
  align-items: baseline;
  gap: 8px;
}
.note {
  font-size: 12px;
  font-weight: 400;
}
.grid {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 12px;
}
.span2 {
  grid-column: span 2;
}
.input.ro {
  border-style: dashed;
  background: var(--surf2);
}
.toggles {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 4px 24px;
}
.toggle {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  min-height: 48px;
  cursor: pointer;
}
.toggle > span {
  display: flex;
  flex-direction: column;
  gap: 2px;
  font-size: 13px;
}
.hint {
  font-size: 11px;
}
.toggle input[type='checkbox'] {
  width: 18px;
  height: 18px;
  flex: none;
  accent-color: var(--acc);
}
.days {
  width: 86px;
  height: 34px;
  text-align: right;
  flex: none;
}
.brow {
  display: grid;
  grid-template-columns: 1fr 0.9fr 0.7fr;
  gap: 6px;
  font-size: 13px;
  padding: 6px 0;
  border-bottom: 1px solid var(--line);
  font-variant-numeric: tabular-nums;
}
.brow.two {
  grid-template-columns: 1fr auto;
}
.brow .warn {
  color: var(--amber);
  font-weight: 600;
}
.brow .bad {
  color: var(--red);
  font-weight: 600;
}
.num {
  text-align: right;
}
.small {
  font-size: 13px;
  margin: 0;
}
.ok {
  margin: 0;
  padding: 10px 12px;
  border-radius: 8px;
  background: var(--green-soft);
  color: var(--green);
  font-size: 13px;
}
.hints {
  display: flex;
  gap: 16px;
  font-size: 12px;
}
.hints .kbd {
  margin-right: 3px;
}
@media (max-width: 1180px) {
  .cols {
    grid-template-columns: 1fr;
  }
  .grid {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }
}
</style>
