<script setup>
import { computed, onMounted, onBeforeUnmount, ref } from 'vue'
import { RouterView, useRoute, useRouter } from 'vue-router'
import AppSidebar from '@/components/AppSidebar.vue'
import AppTopbar from '@/components/AppTopbar.vue'
import { method, session } from '@/api'

const route = useRoute()
const router = useRouter()

const user = ref('')
const fiscalYear = ref('')
const bare = computed(() => route.meta.public === true)
const crumb = computed(() =>
  route.meta.group && route.meta.group !== route.meta.title
    ? `${route.meta.group} / ${route.meta.title}`
    : route.meta.title || '',
)

/** The Alt shortcuts the design puts on the top bar and menu groups. */
const SHORTCUTS = {
  d: '/',
  s: '/sale/bill',
  p: '/purchase/bill',
  a: '/accounts/receipt',
  r: '/accounts/receipt',
  m: '/masters/item',
  i: '/masters/item',
  v: '/inventory/stock',
  g: '/gst/gstr-1',
  o: '/reports/registers',
  t: '/settings',
}

function onKey(e) {
  if (bare.value) return

  // "/" focuses the menu search, unless the caret is already in a field.
  const typing = ['INPUT', 'TEXTAREA', 'SELECT'].includes(document.activeElement?.tagName)
  if (e.key === '/' && !typing) {
    e.preventDefault()
    document.getElementById('menu-search')?.focus()
    return
  }
  // F2 starts a new bill, as the design's menu shows against Sale > Bill.
  if (e.key === 'F2') {
    e.preventDefault()
    router.push('/sale/bill/new')
    return
  }
  if (e.altKey && !e.ctrlKey && !e.metaKey) {
    const to = SHORTCUTS[e.key.toLowerCase()]
    if (to) {
      e.preventDefault()
      router.push(to)
    }
  }
}

onMounted(async () => {
  try {
    const saved = localStorage.getItem('appexa:erp:theme')
    if (saved) document.documentElement.dataset.theme = saved
  } catch {
    // Storage blocked: the default theme is fine.
  }

  window.addEventListener('keydown', onKey)

  // Signed out there is nothing to load, and asking anyway would only put a
  // pair of 403s in the client's console. The route has not always settled by
  // the time this runs, so go by what the server stamped on the page.
  const stamped = typeof window.erp_user === 'string' ? window.erp_user : null
  if (stamped === '' || window.erp_access === 'denied') return

  user.value = stamped || (await session.whoami().catch(() => null)) || ''
  if (!user.value) return
  // Best effort: the company's current fiscal year, for the top bar chip.
  fiscalYear.value =
    (await method('frappe.client.get_value', {
      doctype: 'Fiscal Year',
      filters: { disabled: 0 },
      fieldname: 'name',
    }).catch(() => null))?.name || ''
})

onBeforeUnmount(() => window.removeEventListener('keydown', onKey))
</script>

<template>
  <RouterView v-if="bare" />

  <div v-else class="shell">
    <AppSidebar />
    <div class="main">
      <AppTopbar :crumb="crumb" :fiscal-year="fiscalYear" :user="user" />
      <RouterView />
    </div>
  </div>
</template>

<style scoped>
.shell {
  display: flex;
  height: 100vh;
  overflow: hidden;
}
.main {
  flex: 1;
  min-width: 0;
  display: flex;
  flex-direction: column;
  overflow: auto;
}
</style>
