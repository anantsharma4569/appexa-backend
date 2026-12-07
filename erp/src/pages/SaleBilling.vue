<script setup>
/**
 * New sale bill — the screen the accountant lives in.
 *
 * Line entry is keyboard-driven: pick an item, choose a batch from the pop-up,
 * type quantity, Enter adds the line and returns to the item box. Totals shown
 * while typing are a preview; ERPNext recalculates taxes on save and the saved
 * document is what the figures are read back from.
 */
import { computed, nextTick, ref } from 'vue'
import { useRouter } from 'vue-router'
import { createDoc, getList, money } from '@/api'
import LookupInput from '@/components/ui/LookupInput.vue'
import ModalDialog from '@/components/ui/ModalDialog.vue'

const router = useRouter()

const customer = ref('')
const postingDate = ref(new Date().toISOString().slice(0, 10))
const creditDays = ref(30)
const lines = ref([])

const saving = ref(false)
const error = ref('')
const saved = ref(null)

// The line being typed, before Enter commits it.
const draft = ref(blankLine())
const batchOpen = ref(false)
const batches = ref([])
const batchLoading = ref(false)

function blankLine() {
  return {
    item_code: '',
    item_name: '',
    batch_no: '',
    expiry_date: '',
    qty: 1,
    free_qty: 0,
    rate: 0,
    discount_percentage: 0,
    gst_rate: 12,
  }
}

const lineTaxable = (l) => {
  const gross = Number(l.qty || 0) * Number(l.rate || 0)
  return gross - (gross * Number(l.discount_percentage || 0)) / 100
}
const lineGst = (l) => (lineTaxable(l) * Number(l.gst_rate || 0)) / 100

const totals = computed(() => {
  const taxable = lines.value.reduce((s, l) => s + lineTaxable(l), 0)
  const gst = lines.value.reduce((s, l) => s + lineGst(l), 0)
  const gross = lines.value.reduce((s, l) => s + Number(l.qty || 0) * Number(l.rate || 0), 0)
  const net = taxable + gst
  const rounded = Math.round(net)
  return {
    gross,
    discount: gross - taxable,
    taxable,
    cgst: gst / 2,
    sgst: gst / 2,
    net,
    roundOff: rounded - net,
    payable: rounded,
  }
})

/** Picking an item pulls its price, then offers its batches. */
async function onItemPicked(row) {
  draft.value.item_code = row.name
  draft.value.item_name = row.item_name || ''

  const price = await getList('Item Price', {
    fields: ['price_list_rate'],
    filters: { item_code: row.name, selling: 1 },
    limit: 1,
  }).catch(() => [])
  if (price.length) draft.value.rate = price[0].price_list_rate

  await openBatches()
}

async function openBatches() {
  if (!draft.value.item_code) return
  batchLoading.value = true
  batchOpen.value = true
  try {
    batches.value = await getList('Batch', {
      fields: ['name', 'batch_qty', 'expiry_date'],
      filters: { item: draft.value.item_code, disabled: 0 },
      order_by: 'expiry_date asc',
      limit: 20,
    })
  } catch {
    batches.value = []
  } finally {
    batchLoading.value = false
  }
}

/** Expired stock must never reach an invoice. */
const isExpired = (b) => b.expiry_date && new Date(b.expiry_date) < new Date()

function chooseBatch(b) {
  if (isExpired(b)) return
  draft.value.batch_no = b.name
  draft.value.expiry_date = b.expiry_date
  batchOpen.value = false
  nextTick(() => document.getElementById('draft-qty')?.focus())
}

function addLine() {
  const l = draft.value
  if (!l.item_code || !Number(l.qty)) return
  lines.value.push({ ...l })
  draft.value = blankLine()
  nextTick(() => document.querySelector('#item-lookup input')?.focus())
}

const removeLine = (i) => lines.value.splice(i, 1)

async function save() {
  error.value = ''
  if (!customer.value) {
    error.value = 'Choose a party first.'
    return
  }
  if (!lines.value.length) {
    error.value = 'Add at least one line.'
    return
  }

  saving.value = true
  try {
    const doc = await createDoc({
      doctype: 'Sales Invoice',
      customer: customer.value,
      posting_date: postingDate.value,
      due_date: new Date(Date.now() + creditDays.value * 864e5).toISOString().slice(0, 10),
      items: lines.value.map((l) => ({
        item_code: l.item_code,
        qty: Number(l.qty),
        rate: Number(l.rate),
        discount_percentage: Number(l.discount_percentage) || 0,
        ...(l.batch_no ? { batch_no: l.batch_no } : {}),
      })),
    })
    saved.value = doc
    lines.value = []
  } catch (e) {
    error.value = e.message
  } finally {
    saving.value = false
  }
}

function startAnother() {
  saved.value = null
  customer.value = ''
  draft.value = blankLine()
}
</script>

<template>
  <section class="screen">
    <header class="bar">
      <div>
        <h1>New sale bill</h1>
        <p class="muted sub">Sales Invoice · saved as draft</p>
      </div>
      <div class="actions">
        <button type="button" class="btn" @click="router.push('/sale/bill')">
          Go to invoice list
        </button>
        <button class="btn btn-primary" :disabled="saving" @click="save">
          {{ saving ? 'Saving…' : 'Save as draft' }}
        </button>
      </div>
    </header>

    <div v-if="saved" class="card done">
      <h2>Bill saved</h2>
      <p class="muted">
        <strong>{{ saved.name }}</strong> for {{ saved.customer }} —
        ₹{{ money(saved.grand_total) }} (ERPNext computed the tax).
      </p>
      <div class="done-actions">
        <button class="btn btn-primary" @click="startAnother">New bill</button>
        <button
          class="btn"
          type="button"
          @click="router.push(`/view/Sales Invoice/${encodeURIComponent(saved.name)}`)"
        >
          Open the bill
        </button>
      </div>
    </div>

    <template v-else>
      <p v-if="error" class="formerr" role="alert">{{ error }}</p>

      <div class="card head">
        <LookupInput
          id="party-lookup"
          v-model="customer"
          doctype="Customer"
          label="Party"
          placeholder="Hospital or distributor…"
        />
        <div class="field">
          <label for="pdate">Date</label>
          <input id="pdate" v-model="postingDate" class="input" type="date" />
        </div>
        <div class="field">
          <label for="cdays">Credit days</label>
          <input id="cdays" v-model.number="creditDays" class="input" type="number" min="0" />
        </div>
      </div>

      <div class="card grid">
        <table class="table" aria-label="Bill items">
          <thead>
            <tr>
              <th>Item</th><th>Batch</th><th>Expiry</th>
              <th class="num">Qty</th><th class="num">Free</th><th class="num">Rate</th>
              <th class="num">Disc%</th><th class="num">GST%</th>
              <th class="num">Taxable</th><th></th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="(l, i) in lines" :key="i">
              <td>{{ l.item_code }}</td>
              <td>{{ l.batch_no || '—' }}</td>
              <td>{{ l.expiry_date || '—' }}</td>
              <td class="num">{{ l.qty }}</td>
              <td class="num">{{ l.free_qty }}</td>
              <td class="num">{{ money(l.rate) }}</td>
              <td class="num">{{ l.discount_percentage }}</td>
              <td class="num">{{ l.gst_rate }}</td>
              <td class="num">{{ money(lineTaxable(l)) }}</td>
              <td>
                <button type="button" class="link" aria-label="Remove line" @click="removeLine(i)">
                  Remove
                </button>
              </td>
            </tr>

            <tr class="draft-row">
              <td>
                <LookupInput
                  id="item-lookup"
                  v-model="draft.item_code"
                  doctype="Item"
                  description-field="item_name"
                  placeholder="Scan barcode or type item…"
                  :filters="{ disabled: 0 }"
                  @picked="onItemPicked"
                />
              </td>
              <td>
                <button type="button" class="btn btn-sm" :disabled="!draft.item_code" @click="openBatches">
                  {{ draft.batch_no || 'Select batch' }}
                </button>
              </td>
              <td>{{ draft.expiry_date || '—' }}</td>
              <td class="num">
                <input id="draft-qty" v-model.number="draft.qty" class="cell" type="number" min="0"
                  aria-label="Quantity" @keydown.enter.prevent="addLine" />
              </td>
              <td class="num">
                <input v-model.number="draft.free_qty" class="cell" type="number" min="0"
                  aria-label="Free quantity" @keydown.enter.prevent="addLine" />
              </td>
              <td class="num">
                <input v-model.number="draft.rate" class="cell" type="number" min="0" step="0.01"
                  aria-label="Rate" @keydown.enter.prevent="addLine" />
              </td>
              <td class="num">
                <input v-model.number="draft.discount_percentage" class="cell" type="number" min="0" max="100"
                  aria-label="Discount percent" @keydown.enter.prevent="addLine" />
              </td>
              <td class="num">
                <input v-model.number="draft.gst_rate" class="cell" type="number" min="0" max="28"
                  aria-label="GST percent" @keydown.enter.prevent="addLine" />
              </td>
              <td class="num">{{ money(lineTaxable(draft)) }}</td>
              <td>
                <button type="button" class="link" aria-label="Add line" @click="addLine">Add</button>
              </td>
            </tr>
          </tbody>
        </table>
      </div>

      <div class="card totals" aria-label="Totals and payment">
        <div><span class="muted">Gross</span><strong>{{ money(totals.gross) }}</strong></div>
        <div><span class="muted">Discount</span><strong>{{ money(totals.discount) }}</strong></div>
        <div><span class="muted">Taxable</span><strong>{{ money(totals.taxable) }}</strong></div>
        <div><span class="muted">CGST</span><strong>{{ money(totals.cgst) }}</strong></div>
        <div><span class="muted">SGST</span><strong>{{ money(totals.sgst) }}</strong></div>
        <div><span class="muted">Round off</span><strong>{{ money(totals.roundOff) }}</strong></div>
        <div class="payable"><span>Net payable</span><strong>₹{{ money(totals.payable) }}</strong></div>
      </div>

      <p class="muted preview-note">
        These figures are a preview. ERPNext applies your tax templates and recalculates on save.
      </p>
    </template>

    <ModalDialog
      v-model="batchOpen"
      title="Select batch"
      :subtitle="draft.item_code"
      width="520px"
    >
      <p v-if="batchLoading" class="empty">Loading…</p>
      <p v-else-if="!batches.length" class="empty">No batches for this item.</p>
      <table v-else class="table">
        <thead>
          <tr><th>Batch</th><th class="num">Stock</th><th>Expiry</th><th></th></tr>
        </thead>
        <tbody>
          <tr v-for="b in batches" :key="b.name" :class="{ expired: isExpired(b) }">
            <td>{{ b.name }}</td>
            <td class="num">{{ money(b.batch_qty) }}</td>
            <td>{{ b.expiry_date || '—' }}</td>
            <td>
              <button
                type="button" class="btn btn-sm"
                :disabled="isExpired(b)"
                :title="isExpired(b) ? 'Expired — cannot be billed' : ''"
                aria-label="Select batch"
                @click="chooseBatch(b)"
              >
                {{ isExpired(b) ? 'Expired' : 'Choose' }}
              </button>
            </td>
          </tr>
        </tbody>
      </table>
    </ModalDialog>

    <footer class="hints muted">
      <span><span class="kbd">Enter</span> add line</span>
      <span><span class="kbd">Esc</span> close pop-up</span>
    </footer>
  </section>
</template>

<style scoped>
.screen {
  display: flex;
  flex-direction: column;
  gap: 14px;
  padding: 18px 24px 20px;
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
.bar h1 {
  font-size: 20px;
  font-weight: 700;
}
.sub {
  margin: 4px 0 0;
  font-size: 13px;
}
.actions {
  display: flex;
  gap: 8px;
}
.head {
  display: grid;
  grid-template-columns: minmax(240px, 2fr) 1fr 1fr;
  gap: 14px;
  padding: 16px;
}
.grid {
  overflow: auto;
}
.cell {
  width: 78px;
  height: 30px;
  padding: 0 6px;
  border: 1px solid var(--line2);
  border-radius: 6px;
  background: var(--surf);
  color: var(--text);
  font: inherit;
  font-size: 13px;
  text-align: right;
}
.draft-row td {
  background: var(--surf2);
  vertical-align: middle;
}
.draft-row :deep(.field) {
  min-width: 230px;
}
.link {
  border: 0;
  background: none;
  color: var(--acc-ink);
  font: inherit;
  font-size: 12px;
  font-weight: 600;
  cursor: pointer;
  padding: 4px;
}
.btn-sm {
  height: 30px;
  padding: 0 10px;
  font-size: 12px;
}
.totals {
  display: flex;
  flex-wrap: wrap;
  gap: 10px 28px;
  padding: 14px 16px;
  align-items: center;
}
.totals > div {
  display: flex;
  flex-direction: column;
  gap: 2px;
  font-size: 13px;
  font-variant-numeric: tabular-nums;
}
.totals .muted {
  font-size: 11px;
}
.payable {
  margin-left: auto;
  text-align: right;
}
.payable strong {
  font-size: 20px;
  color: var(--acc-ink);
}
.expired td {
  opacity: 0.55;
}
.done {
  padding: 24px;
  max-width: 560px;
}
.done h2 {
  font-size: 16px;
  margin-bottom: 8px;
}
.done-actions {
  display: flex;
  gap: 8px;
  margin-top: 16px;
}
.preview-note {
  font-size: 12px;
  margin: 0;
}
.hints {
  display: flex;
  gap: 16px;
  font-size: 12px;
}
.hints .kbd {
  margin-right: 3px;
}
</style>
