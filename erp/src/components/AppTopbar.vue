<script setup>
import { ref } from 'vue'
import { RouterLink, useRouter } from 'vue-router'
import { session } from '@/api'
import { resetAuthCache } from '@/router'

const props = defineProps({
  crumb: { type: String, default: '' },
  company: { type: String, default: 'Appexa Pharmaceuticals' },
  fiscalYear: { type: String, default: '' },
  user: { type: String, default: '' },
})

const router = useRouter()
const panel = ref('')
const theme = ref(document.documentElement.dataset.theme || 'light')

const initials = (email) =>
  (email || '?')
    .split('@')[0]
    .split(/[.\-_]/)
    .slice(0, 2)
    .map((p) => p[0]?.toUpperCase() || '')
    .join('')

function toggleTheme() {
  theme.value = theme.value === 'dark' ? 'light' : 'dark'
  document.documentElement.dataset.theme = theme.value
  try {
    localStorage.setItem('appexa:erp:theme', theme.value)
  } catch {
    // Blocked storage just means the choice does not persist.
  }
}

async function signOut() {
  await session.logout().catch(() => {})
  resetAuthCache()
  router.push('/login')
}
</script>

<template>
  <header class="topbar">
    <div class="left">
      <button type="button" class="btn company">
        <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true">
          <path d="M3 21h18M5 21V7l7-4 7 4v14M9 9h1M14 9h1M9 13h1M14 13h1M10 21v-4h4v4" />
        </svg>
        {{ company }}
      </button>
      <span v-if="fiscalYear" class="fy">FY {{ fiscalYear }}</span>
      <span class="muted crumb">{{ crumb }}</span>
    </div>

    <div class="right">
      <div class="quick" role="group" aria-label="Quick actions">
        <RouterLink class="btn" to="/sale/bill">+ Sale <span class="muted hint">Alt+S</span></RouterLink>
        <RouterLink class="btn" to="/purchase/bill">+ Purchase <span class="muted hint">Alt+P</span></RouterLink>
        <RouterLink class="btn" to="/accounts/receipt">+ Receipt <span class="muted hint">Alt+R</span></RouterLink>
      </div>

      <span class="divider" />

      <button type="button" class="icon-btn" aria-label="Switch theme" @click="toggleTheme">
        <svg width="19" height="19" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true">
          <path d="M21 13A9 9 0 1111 3a7 7 0 0010 10z" />
        </svg>
      </button>

      <button
        type="button"
        class="avatar"
        :aria-label="`Account: ${user}`"
        :aria-expanded="panel === 'user'"
        @click="panel = panel === 'user' ? '' : 'user'"
        @keydown.esc="panel = ''"
      >
        {{ initials(user) }}
      </button>

      <div v-if="panel === 'user'" class="menu card" role="dialog" aria-label="Account">
        <p class="who">{{ user }}</p>
        <button type="button" class="btn sign-out" @click="signOut">Sign out</button>
      </div>
    </div>
  </header>
</template>

<style scoped>
.topbar {
  position: relative;
  height: 60px;
  flex: none;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
  padding: 0 20px;
  background: var(--surf);
  border-bottom: 1px solid var(--line);
}
.left,
.right {
  display: flex;
  align-items: center;
  gap: 8px;
  min-width: 0;
}
.left {
  gap: 12px;
}
.company {
  height: 40px;
  font-weight: 600;
  font-size: 14px;
}
.fy {
  height: 32px;
  display: inline-flex;
  align-items: center;
  padding: 0 10px;
  border-radius: 999px;
  background: var(--acc-soft);
  color: var(--acc-ink);
  font-size: 12px;
  font-weight: 600;
  white-space: nowrap;
}
.crumb {
  font-size: 13px;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}
.quick {
  display: flex;
  gap: 6px;
}
.hint {
  font-size: 11px;
}
.divider {
  width: 1px;
  height: 28px;
  background: var(--line);
  margin: 0 4px;
}
.icon-btn {
  width: 40px;
  height: 40px;
  border: 0;
  border-radius: 8px;
  background: transparent;
  color: var(--text);
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
}
.icon-btn:hover {
  background: var(--hover);
}
.avatar {
  width: 36px;
  height: 36px;
  border: 0;
  border-radius: 18px;
  background: var(--acc);
  color: var(--acc-text);
  font: inherit;
  font-size: 13px;
  font-weight: 700;
  cursor: pointer;
  margin-left: 4px;
}
.menu {
  position: absolute;
  top: 56px;
  right: 16px;
  width: 240px;
  padding: 10px;
  box-shadow: 0 12px 32px rgba(0, 0, 0, 0.18);
  z-index: 20;
}
.who {
  margin: 0 0 10px;
  font-size: 13px;
  color: var(--muted);
  overflow-wrap: anywhere;
}
.sign-out {
  width: 100%;
}
@media (max-width: 1100px) {
  .quick {
    display: none;
  }
}
</style>
