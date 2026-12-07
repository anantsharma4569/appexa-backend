<script setup>
/**
 * Shown to someone signed in to Frappe who does not hold the Appexa
 * Accountant role. The server has already refused them; this only explains it
 * and offers a way out, so they are not left at a broken screen.
 */
import { ref } from 'vue'
import { session } from '@/api'
import { resetAuthCache } from '@/router'

const user = ref(window.erp_user || '')
const busy = ref(false)

async function signOut() {
  busy.value = true
  await session.logout().catch(() => {})
  resetAuthCache()
  window.location.assign('/erp/login')
}
</script>

<template>
  <main class="wrap">
    <div class="card panel">
      <span class="mark" aria-hidden="true">AP</span>
      <h1>You do not have access to the ERP</h1>
      <p class="muted">
        You are signed in as <strong>{{ user }}</strong>, but this account does not hold the
        <strong>Appexa Accountant</strong> role, which is required here.
      </p>
      <p class="muted">Ask your administrator to add that role to your account.</p>
      <button class="btn btn-primary" type="button" :disabled="busy" @click="signOut">
        {{ busy ? 'Signing out…' : 'Sign in as someone else' }}
      </button>
    </div>
  </main>
</template>

<style scoped>
.wrap {
  min-height: 100vh;
  display: grid;
  place-items: center;
  padding: 24px;
}
.panel {
  width: 100%;
  max-width: 440px;
  padding: 28px;
  display: flex;
  flex-direction: column;
  gap: 12px;
  align-items: flex-start;
}
.mark {
  width: 42px;
  height: 42px;
  border-radius: 10px;
  background: var(--acc);
  color: var(--acc-text);
  display: flex;
  align-items: center;
  justify-content: center;
  font-weight: 700;
  margin-bottom: 4px;
}
h1 {
  font-size: 17px;
}
p {
  margin: 0;
  font-size: 13px;
  line-height: 1.6;
}
.btn {
  margin-top: 8px;
}
</style>
