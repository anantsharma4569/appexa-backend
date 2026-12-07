<script setup>
/**
 * Sign-in for the ERP.
 *
 * This posts to Frappe's own /api/method/login, so password checking, rate
 * limiting and session creation stay with the framework — the page is only a
 * front for it, styled to match the rest of the app.
 */
import { onMounted, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { session } from '@/api'
import { resetAuthCache } from '@/router'

const router = useRouter()
const route = useRoute()

const usr = ref('')
const pwd = ref('')
const busy = ref(false)
const error = ref('')

onMounted(() => document.getElementById('usr')?.focus())

async function submit() {
  error.value = ''
  if (!usr.value.trim() || !pwd.value) {
    error.value = 'Enter your email and password.'
    return
  }
  busy.value = true
  try {
    await session.login(usr.value.trim(), pwd.value)
    resetAuthCache()
    // Full reload rather than a route change: the shell was rendered with the
    // Guest CSRF token, and every later write needs the signed-in one.
    const next = String(route.query.next || '/')
    window.location.assign('/erp' + (next.startsWith('/') ? next : `/${next}`))
  } catch (e) {
    // Frappe answers a bad password with 401 and its own message; anything
    // else is worth showing as-is so a real fault is not disguised.
    error.value =
      e.status === 401
        ? 'That email and password did not match. Please try again.'
        : e.message || 'Could not sign in. Please try again.'
    pwd.value = ''
  } finally {
    busy.value = false
  }
}
</script>

<template>
  <main class="wrap">
    <!-- novalidate: Frappe accepts a username as well as an email, and the
         browser's own check would block submission for one like it. -->
    <form class="card panel" novalidate @submit.prevent="submit">
      <div class="head">
        <span class="mark" aria-hidden="true">AP</span>
        <span>
          <h1>Appexa ERP</h1>
          <p class="muted">Pharma distribution</p>
        </span>
      </div>

      <p v-if="error" class="error" role="alert">{{ error }}</p>

      <div class="field">
        <label for="usr">Email or username</label>
        <input
          id="usr"
          v-model="usr"
          class="input"
          type="text"
          inputmode="email"
          autocomplete="username"
          autocapitalize="none"
          spellcheck="false"
          :disabled="busy"
        />
      </div>

      <div class="field">
        <label for="pwd">Password</label>
        <input
          id="pwd"
          v-model="pwd"
          class="input"
          type="password"
          autocomplete="current-password"
          :disabled="busy"
        />
      </div>

      <button class="btn btn-primary btn-lg submit" type="submit" :disabled="busy">
        {{ busy ? 'Signing in…' : 'Sign in' }}
      </button>

      <p class="muted foot">
        Trouble signing in? <a href="/login#forgot">Reset your password</a>, or ask your
        administrator to check your account.
      </p>
    </form>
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
  max-width: 380px;
  padding: 28px;
  display: flex;
  flex-direction: column;
  gap: 16px;
}
.head {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 4px;
}
.mark {
  width: 42px;
  height: 42px;
  flex: none;
  border-radius: 10px;
  background: var(--acc);
  color: var(--acc-text);
  display: flex;
  align-items: center;
  justify-content: center;
  font-weight: 700;
}
.head h1 {
  font-size: 18px;
}
.head p {
  margin: 2px 0 0;
  font-size: 12px;
}
.error {
  margin: 0;
  padding: 10px 12px;
  border-radius: 8px;
  background: var(--red-soft);
  color: var(--red);
  font-size: 13px;
}
.submit {
  margin-top: 4px;
}
.foot {
  margin: 0;
  font-size: 12px;
  line-height: 1.5;
}
</style>
