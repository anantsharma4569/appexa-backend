<script setup>
/**
 * Dashboard. Every figure here is counted live from ERPNext — a tile shows a
 * dash when its doctype is missing or not permitted, rather than a made-up
 * number.
 */
import { onMounted, ref } from 'vue'
import { RouterLink } from 'vue-router'
import { getCount, getList, money, shortDate } from '@/api'

const tiles = ref([
  { id: 'sales', label: 'Sales invoices', value: null, to: '/sale/bill' },
  { id: 'unpaid', label: 'Unpaid invoices', value: null, to: '/sale/bill', tone: 'amber' },
  { id: 'purchases', label: 'Purchase bills', value: null, to: '/purchase/bill' },
  { id: 'items', label: 'Items', value: null, to: '/masters/item' },
])

const expiring = ref([])
const recent = ref([])
const loading = ref(true)
const notes = ref([])

/** 90 days is the window the design uses for the expiry warning. */
const ninetyDays = () => {
  const d = new Date()
  d.setDate(d.getDate() + 90)
  return d.toISOString().slice(0, 10)
}

async function safe(label, fn) {
  try {
    return await fn()
  } catch (e) {
    notes.value.push(`${label}: ${e.status === 403 ? 'no permission' : e.message}`)
    return null
  }
}

onMounted(async () => {
  const today = new Date().toISOString().slice(0, 10)

  const [sales, unpaid, purchases, items] = await Promise.all([
    safe('Sales invoices', () => getCount('Sales Invoice', { docstatus: 1 })),
    safe('Unpaid invoices', () => getCount('Sales Invoice', { docstatus: 1, status: 'Unpaid' })),
    safe('Purchase bills', () => getCount('Purchase Invoice', { docstatus: 1 })),
    safe('Items', () => getCount('Item', { disabled: 0 })),
  ])
  const values = { sales, unpaid, purchases, items }
  tiles.value = tiles.value.map((t) => ({ ...t, value: values[t.id] }))

  expiring.value =
    (await safe('Expiring batches', () =>
      getList('Batch', {
        fields: ['name', 'item', 'batch_qty', 'expiry_date'],
        filters: { expiry_date: ['between', [today, ninetyDays()]] },
        order_by: 'expiry_date asc',
        limit: 8,
      }),
    )) || []

  recent.value =
    (await safe('Recent invoices', () =>
      getList('Sales Invoice', {
        fields: ['name', 'customer', 'posting_date', 'grand_total', 'status'],
        order_by: 'creation desc',
        limit: 8,
      }),
    )) || []

  loading.value = false
})
</script>

<template>
  <section class="screen">
    <header>
      <h1>Dashboard</h1>
      <p class="muted sub">Live from ERPNext</p>
    </header>

    <div class="tiles">
      <RouterLink v-for="t in tiles" :key="t.id" :to="t.to" class="card tile">
        <span class="muted label">{{ t.label }}</span>
        <strong class="value" :class="{ amber: t.tone === 'amber' && t.value }">
          {{ t.value === null ? '—' : t.value }}
        </strong>
      </RouterLink>
    </div>

    <div class="cols">
      <section class="card panel">
        <header class="panel-head">
          <h2>Batches expiring in 90 days</h2>
          <RouterLink to="/inventory/expiry" class="muted more">Open</RouterLink>
        </header>
        <p v-if="loading" class="empty">Loading…</p>
        <p v-else-if="!expiring.length" class="empty">Nothing expiring in the next 90 days.</p>
        <table v-else class="table">
          <thead>
            <tr><th>Batch</th><th>Item</th><th class="num">Qty</th><th>Expiry</th></tr>
          </thead>
          <tbody>
            <tr v-for="b in expiring" :key="b.name">
              <td>{{ b.name }}</td>
              <td>{{ b.item }}</td>
              <td class="num">{{ money(b.batch_qty) }}</td>
              <td>{{ shortDate(b.expiry_date) }}</td>
            </tr>
          </tbody>
        </table>
      </section>

      <section class="card panel">
        <header class="panel-head">
          <h2>Recent sale bills</h2>
          <RouterLink to="/sale/bill" class="muted more">Open</RouterLink>
        </header>
        <p v-if="loading" class="empty">Loading…</p>
        <p v-else-if="!recent.length" class="empty">No invoices yet.</p>
        <table v-else class="table">
          <thead>
            <tr><th>Invoice</th><th>Customer</th><th class="num">Total</th><th>Status</th></tr>
          </thead>
          <tbody>
            <tr v-for="r in recent" :key="r.name">
              <td>{{ r.name }}</td>
              <td>{{ r.customer }}</td>
              <td class="num">{{ money(r.grand_total) }}</td>
              <td><span class="pill pill-gray">{{ r.status }}</span></td>
            </tr>
          </tbody>
        </table>
      </section>
    </div>

    <p v-if="notes.length" class="muted notes">
      Some figures could not be read — {{ notes.join('; ') }}.
    </p>
  </section>
</template>

<style scoped>
.screen {
  display: flex;
  flex-direction: column;
  gap: 16px;
  padding: 18px 24px 24px;
}
h1 {
  font-size: 20px;
  font-weight: 700;
}
.sub {
  margin: 4px 0 0;
  font-size: 13px;
}
.tiles {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(190px, 1fr));
  gap: 14px;
}
.tile {
  padding: 16px;
  display: flex;
  flex-direction: column;
  gap: 6px;
  text-decoration: none;
  color: inherit;
}
.tile:hover {
  border-color: var(--acc);
}
.label {
  font-size: 12px;
}
.value {
  font-size: 26px;
  font-weight: 700;
  font-variant-numeric: tabular-nums;
}
.value.amber {
  color: var(--amber);
}
.cols {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(380px, 1fr));
  gap: 14px;
  align-items: start;
}
.panel {
  overflow: hidden;
}
.panel-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 14px 16px;
  border-bottom: 1px solid var(--line);
}
.panel-head h2 {
  font-size: 14px;
}
.more {
  font-size: 12px;
  font-weight: 600;
  color: var(--acc-ink);
  text-decoration: none;
}
.notes {
  font-size: 12px;
}
</style>
