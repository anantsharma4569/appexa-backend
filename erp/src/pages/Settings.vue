<script setup>
/**
 * Settings — the company and billing preferences the design's settings screen
 * lists. These are real records: Company and Fiscal Year from ERPNext, plus
 * the stock options the billing screen depends on.
 */
import { onMounted, ref } from 'vue'
import { getDoc, getList, method, shortDate } from '@/api'

const rows = ref([])
const loading = ref(true)
const notes = ref([])

async function safe(label, fn) {
  try {
    return await fn()
  } catch (e) {
    notes.value.push(`${label}: ${e.status === 403 ? 'no permission' : e.message}`)
    return null
  }
}

onMounted(async () => {
  const company = await safe('Company', async () => {
    const list = await getList('Company', { fields: ['name'], limit: 1 })
    return list.length ? await getDoc('Company', list[0].name) : null
  })

  const fy = await safe('Fiscal Year', () =>
    getList('Fiscal Year', {
      fields: ['name', 'year_start_date', 'year_end_date'],
      filters: { disabled: 0 },
      order_by: 'year_start_date desc',
      limit: 1,
    }),
  )

  const batchOn = await safe('Stock Settings', () =>
    method('frappe.client.get_value', {
      doctype: 'Stock Settings',
      filters: {},
      fieldname: 'enable_serial_and_batch_no_for_item',
    }),
  )

  const year = fy?.[0]
  rows.value = [
    ['Company name', company?.company_name || '—', 'Company'],
    ['Abbreviation', company?.abbr || '—', 'Company'],
    ['Default currency', company?.default_currency || '—', 'Company'],
    ['Country', company?.country || '—', 'Company'],
    ['GSTIN', company?.gstin || 'Not set — needed for GST invoices', 'Company'],
    ['Financial year', year?.name || '—', 'Fiscal Year'],
    [
      'Year runs',
      year ? `${shortDate(year.year_start_date)} → ${shortDate(year.year_end_date)}` : '—',
      'Fiscal Year',
    ],
    [
      'Batch tracking',
      batchOn?.enable_serial_and_batch_no_for_item ? 'On' : 'Off',
      'Stock Settings',
    ],
  ].map(([setting, value, source]) => ({ setting, value, source }))

  loading.value = false
})
</script>

<template>
  <section class="screen">
    <header>
      <h1>Settings</h1>
      <p class="muted sub">Company, billing and stock preferences</p>
    </header>

    <div class="card body">
      <p v-if="loading" class="empty">Loading…</p>
      <table v-else class="table">
        <thead>
          <tr><th>Setting</th><th>Value</th><th>Held in</th></tr>
        </thead>
        <tbody>
          <tr v-for="r in rows" :key="r.setting">
            <td>{{ r.setting }}</td>
            <td :class="{ warn: String(r.value).startsWith('Not set') }">{{ r.value }}</td>
            <td class="muted">{{ r.source }}</td>
          </tr>
        </tbody>
      </table>
    </div>

    <p class="muted foot">
      These are read-only here. They are edited in the Frappe desk, because changing a company or
      financial year has consequences across every ledger — not something to do from a list.
    </p>
    <p v-if="notes.length" class="muted foot">Could not read — {{ notes.join('; ') }}.</p>
  </section>
</template>

<style scoped>
.screen {
  display: flex;
  flex-direction: column;
  gap: 14px;
  padding: 18px 24px 20px;
}
h1 {
  font-size: 20px;
  font-weight: 700;
}
.sub {
  margin: 4px 0 0;
  font-size: 13px;
}
.body {
  overflow: hidden;
  max-width: 820px;
}
.warn {
  color: var(--amber);
  font-weight: 500;
}
.foot {
  font-size: 12px;
  margin: 0;
  max-width: 820px;
  line-height: 1.6;
}
</style>
