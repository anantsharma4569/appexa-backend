import { createRouter, createWebHistory } from 'vue-router'
import { SCREENS } from '@/nav'
import { session } from '@/api'

const Dashboard = () => import('@/pages/Dashboard.vue')
const RecordList = () => import('@/pages/RecordList.vue')
const Login = () => import('@/pages/Login.vue')
const Placeholder = () => import('@/pages/Placeholder.vue')
const SaleBilling = () => import('@/pages/SaleBilling.vue')
const NoAccess = () => import('@/pages/NoAccess.vue')
const ItemForm = () => import('@/pages/ItemForm.vue')
const Settings = () => import('@/pages/Settings.vue')
const RecordView = () => import('@/pages/RecordView.vue')
const MasterScreen = () => import('@/pages/MasterScreen.vue')

// Every leaf in the menu becomes a route. Screens backed by a doctype get the
// record list; the rest show what they will hold, rather than a dead link.
// Masters are served by one dynamic route below, not one component each.
const screenRoutes = SCREENS.filter((s) => s.to !== '/' && !s.master).map((s) => ({
  path: s.to,
  name: s.id,
  component: s.doctype ? RecordList : Placeholder,
  props: { screen: s },
  meta: { title: s.label, group: s.group },
}))

const router = createRouter({
  history: createWebHistory('/erp/'),
  routes: [
    { path: '/login', name: 'login', component: Login, meta: { public: true, title: 'Sign in' } },
    {
      path: '/no-access',
      name: 'no-access',
      component: NoAccess,
      meta: { public: true, title: 'No access' },
    },
    { path: '/', name: 'dash', component: Dashboard, meta: { title: 'Dashboard' } },
    // The billing form sits above the Sale > Bill list, which it returns to.
    {
      path: '/sale/bill/new',
      name: 'sale-bill-new',
      component: SaleBilling,
      meta: { title: 'New sale bill', group: 'Sale' },
    },
    // Master forms sit above their list, which they return to.
    {
      path: '/masters/item/new',
      name: 'item-new',
      component: ItemForm,
      meta: { title: 'New item', group: 'Masters' },
    },
    {
      path: '/masters/item/:name',
      name: 'item-edit',
      component: ItemForm,
      meta: { title: 'Item', group: 'Masters' },
    },
    {
      path: '/settings',
      name: 'settings',
      component: Settings,
      meta: { title: 'Company & preferences', group: 'Settings' },
    },
    // Every simple master, from one definition in masters.js.
    {
      path: '/settings/:key',
      name: 'master',
      component: MasterScreen,
      meta: { title: 'Setup', group: 'Settings' },
    },
    // Opening any record stays inside the app rather than the Frappe desk.
    {
      path: '/view/:doctype/:name',
      name: 'record-view',
      component: RecordView,
      meta: { title: 'Record' },
    },
    ...screenRoutes,
    { path: '/:pathMatch(.*)*', redirect: '/' },
  ],
})

// www/erp.py stamps the signed-in user into the page, so the guard decides
// without a request. Falling back to asking covers the dev server, where the
// page is served by Vite rather than Frappe.
// An empty string is a definite "signed out", not an unknown — only an absent
// value (the Vite dev server, which does not render the Frappe template) means
// we still have to ask.
let signedIn = typeof window.erp_user === 'string' ? window.erp_user || false : null

/** 'guest' | 'denied' | 'ok', stamped on the page by www/erp.py. */
const access = () => window.erp_access || ''

router.beforeEach(async (to) => {
  // Someone signed in without the Appexa Accountant role gets the explanation
  // rather than a shell that 403s on every request. The server has already
  // refused them; this only keeps the app honest about it.
  if (access() === 'denied') {
    return to.name === 'no-access' ? true : { name: 'no-access' }
  }
  if (to.meta.public) return true

  if (signedIn === null) {
    signedIn = await session.whoami().catch(() => null)
  }
  if (!signedIn) {
    return { name: 'login', query: to.fullPath === '/' ? {} : { next: to.fullPath } }
  }
  return true
})

/** Called after a successful sign-in or sign-out so the guard re-checks. */
export const resetAuthCache = () => {
  signedIn = null
}

export default router
