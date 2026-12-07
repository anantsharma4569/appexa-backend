<script setup>
/**
 * One list screen per menu entry, reading the ERPNext doctype behind it.
 * The table, toolbar and keyboard model all come from the shared components.
 */
import { computed, onMounted, ref, watch } from 'vue'
import { RouterLink, useRouter } from 'vue-router'
import { getList } from '@/api'
import { columnsFor } from '@/columns'
import DataTable from '@/components/ui/DataTable.vue'
import ScreenToolbar from '@/components/ui/ScreenToolbar.vue'

const props = defineProps({ screen: { type: Object, required: true } })

const router = useRouter()

const rows = ref([])
const loading = ref(false)
const error = ref('')
const filter = ref('')

const columns = computed(() => columnsFor(props.screen.doctype))

/** Narrow the doctype to the slice this menu entry means. */
const filters = computed(() => {
  const f = {}
  const s = props.screen
  if (s.draft) f.docstatus = 0
  if (s.returns) f.is_return = 1
  else if (s.doctype === 'Sales Invoice' || s.doctype === 'Purchase Invoice') f.is_return = 0
  if (s.payment) f.payment_type = s.payment
  if (s.voucher) f.voucher_type = s.voucher
  if (s.expiring) {
    // Everything already expired, plus anything due within the window.
    const limit = new Date(Date.now() + s.expiring * 864e5).toISOString().slice(0, 10)
    f.expiry_date = ['<=', limit]
  }
  return f
})

const orderBy = computed(() => {
  // Soonest expiry first is the whole point of the expiry screen.
  if (props.screen.expiring) return 'expiry_date asc'
  return columns.value.some((c) => c.field === 'posting_date')
    ? 'posting_date desc, creation desc'
    : 'modified desc'
})

async function load() {
  loading.value = true
  error.value = ''
  try {
    rows.value = await getList(props.screen.doctype, {
      fields: columns.value.map((c) => c.field),
      filters: filters.value,
      order_by: orderBy.value,
      limit: 100,
    })
  } catch (e) {
    rows.value = []
    error.value =
      e.status === 403
        ? `You do not have permission to view ${props.screen.doctype}. Ask your administrator for the matching role.`
        : e.message
  } finally {
    loading.value = false
  }
}

onMounted(load)
watch(() => props.screen.id, load)

const visible = computed(() => {
  const q = filter.value.trim().toLowerCase()
  if (!q) return rows.value
  return rows.value.filter((r) =>
    columns.value.some((c) => String(r[c.field] ?? '').toLowerCase().includes(q)),
  )
})

// Screens with an editable form of their own. Everything else opens the record
// view, which stays inside the app — the Frappe desk is never shown.
const FORMS = { item: (name) => `/masters/item/${encodeURIComponent(name)}` }

const hasForm = computed(() => Boolean(FORMS[props.screen.id]))

function open(row) {
  if (!row) return
  const form = FORMS[props.screen.id]
  router.push(
    form
      ? form(row.name)
      : `/view/${encodeURIComponent(props.screen.doctype)}/${encodeURIComponent(row.name)}`,
  )
}
</script>

<template>
  <section class="screen">
    <ScreenToolbar
      v-model="filter"
      :title="screen.label"
      :subtitle="`${screen.doctype} · ${visible.length} ${visible.length === 1 ? 'record' : 'records'}`"
    >
      <button type="button" class="btn" :disabled="loading" @click="load">
        {{ loading ? 'Loading…' : 'Refresh' }}
      </button>
      <RouterLink v-if="screen.id === 'sale-bill'" class="btn btn-primary" to="/sale/bill/new">
        New bill <span class="kbd">F2</span>
      </RouterLink>
      <RouterLink v-else-if="hasForm" class="btn btn-primary" :to="`${screen.to}/new`">
        New {{ screen.label.toLowerCase() }}
      </RouterLink>
    </ScreenToolbar>

    <div class="card body">
      <DataTable
        :columns="columns"
        :rows="visible"
        :loading="loading"
        :error="error"
        :empty-text="filter ? `Nothing matches “${filter}”.` : 'No records yet.'"
        @open="open"
      />
    </div>

    <footer class="hints muted">
      <span><span class="kbd">↑</span><span class="kbd">↓</span> move</span>
      <span><span class="kbd">Enter</span> open</span>
      <span><span class="kbd">F10</span> filter</span>
    </footer>
  </section>
</template>

<style scoped>
.screen {
  display: flex;
  flex-direction: column;
  gap: 14px;
  padding: 18px 24px 20px;
  min-height: 0;
  flex: 1;
}
.body {
  flex: 1;
  min-height: 0;
  overflow: hidden;
  display: flex;
  flex-direction: column;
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
