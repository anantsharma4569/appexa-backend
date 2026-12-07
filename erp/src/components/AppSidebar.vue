<script setup>
import { computed, ref, watch } from 'vue'
import { RouterLink, useRoute } from 'vue-router'
import { ICONS, NAV } from '@/nav'

const route = useRoute()
const query = ref('')
const openGroup = ref('sale')

// Keep the group holding the current screen open as you navigate.
watch(
  () => route.path,
  (path) => {
    const group = NAV.find((g) => g.items?.some((i) => i.to === path))
    if (group) openGroup.value = group.id
  },
  { immediate: true },
)

const groups = computed(() => {
  const q = query.value.trim().toLowerCase()
  return NAV.map((g) => {
    const items = g.items || []
    const matches = q
      ? items.filter((i) => i.label.toLowerCase().includes(q) || g.label.toLowerCase().includes(q))
      : items
    const groupMatches = g.label.toLowerCase().includes(q)
    if (q && !groupMatches && !matches.length) return null
    return {
      ...g,
      items: matches,
      // A search opens whatever it hits, so results are visible straight away.
      open: items.length > 0 && (q ? matches.length > 0 : openGroup.value === g.id),
      active: route.path === g.to || items.some((i) => i.to === route.path),
    }
  }).filter(Boolean)
})

const toggle = (g) => (openGroup.value = openGroup.value === g.id ? '' : g.id)

defineExpose({ focusSearch: () => document.getElementById('menu-search')?.focus() })
</script>

<template>
  <nav class="sidebar" aria-label="Main menu">
    <RouterLink to="/" class="brand">
      <span class="mark" aria-hidden="true">AP</span>
      <span class="brand-text">
        <strong>Appexa ERP</strong>
        <span class="muted">Pharma distribution</span>
      </span>
    </RouterLink>

    <div class="search-wrap">
      <label class="search">
        <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true">
          <circle cx="11" cy="11" r="7" />
          <path d="M20 20l-4-4" />
        </svg>
        <input
          id="menu-search"
          v-model="query"
          type="search"
          placeholder="Search menu"
          aria-label="Search menu"
          @keydown.esc="query = ''"
        />
        <span class="kbd">/</span>
      </label>
    </div>

    <div class="menu">
      <p v-if="!groups.length" class="muted no-match">No menu matches “{{ query }}”</p>

      <div v-for="g in groups" :key="g.id" class="group">
        <button
          v-if="g.items.length"
          type="button"
          class="head"
          :class="{ active: g.active }"
          :aria-expanded="g.open"
          @click="toggle(g)"
        >
          <span class="head-left">
            <svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true">
              <path :d="ICONS[g.icon]" />
            </svg>
            <span>{{ g.label }}</span>
          </span>
          <span class="head-right">
            <span v-if="g.key" class="muted hint">{{ g.key }}</span>
            <svg
              width="14" height="14" viewBox="0 0 24 24" fill="none"
              stroke="currentColor" stroke-width="2" aria-hidden="true"
              :style="{ transform: g.open ? 'rotate(90deg)' : 'none' }"
            >
              <path d="M9 6l6 6-6 6" />
            </svg>
          </span>
        </button>

        <RouterLink v-else :to="g.to" class="head" :class="{ active: g.active }">
          <span class="head-left">
            <svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true">
              <path :d="ICONS[g.icon]" />
            </svg>
            <span>{{ g.label }}</span>
          </span>
          <span v-if="g.key" class="muted hint">{{ g.key }}</span>
        </RouterLink>

        <div v-if="g.open" class="items">
          <RouterLink v-for="item in g.items" :key="item.id" :to="item.to" class="item">
            <span>{{ item.label }}</span>
            <span v-if="item.key" class="muted hint">{{ item.key }}</span>
          </RouterLink>
        </div>
      </div>
    </div>
  </nav>
</template>

<style scoped>
.sidebar {
  width: 248px;
  flex: none;
  height: 100vh;
  background: var(--surf);
  border-right: 1px solid var(--line);
  display: flex;
  flex-direction: column;
}
.brand {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 16px 16px 12px;
  text-decoration: none;
  color: inherit;
}
.mark {
  width: 34px;
  height: 34px;
  flex: none;
  border-radius: 8px;
  background: var(--acc);
  color: var(--acc-text);
  display: flex;
  align-items: center;
  justify-content: center;
  font-weight: 700;
  font-size: 14px;
}
.brand-text {
  display: flex;
  flex-direction: column;
  min-width: 0;
  line-height: 1.3;
}
.brand-text strong {
  font-size: 15px;
}
.brand-text .muted {
  font-size: 12px;
}

.search-wrap {
  padding: 0 12px 10px;
}
.search {
  display: flex;
  align-items: center;
  gap: 8px;
  height: 40px;
  padding: 0 10px;
  border: 1px solid var(--line2);
  border-radius: 8px;
  background: var(--surf2);
  color: var(--muted);
}
.search input {
  border: 0;
  outline: none;
  background: transparent;
  font: inherit;
  font-size: 13px;
  color: var(--text);
  flex: 1;
  min-width: 0;
}

.menu {
  flex: 1;
  overflow-y: auto;
  padding: 4px 8px 12px;
  display: flex;
  flex-direction: column;
  gap: 2px;
}
.no-match {
  font-size: 13px;
  padding: 8px 10px;
}
.group {
  display: flex;
  flex-direction: column;
}
.head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  width: 100%;
  min-height: 40px;
  padding: 0 10px;
  border: 0;
  border-radius: 8px;
  background: transparent;
  font: inherit;
  font-size: 14px;
  font-weight: 500;
  color: var(--text);
  text-align: left;
  text-decoration: none;
  cursor: pointer;
}
.head:hover {
  background: var(--hover);
}
.head.active {
  color: var(--acc-ink);
  font-weight: 600;
}
.head-left {
  display: flex;
  align-items: center;
  gap: 10px;
}
.head-right {
  display: flex;
  align-items: center;
  gap: 8px;
}
.hint {
  font-size: 11px;
  font-weight: 500;
}
.items {
  display: flex;
  flex-direction: column;
  padding: 2px 0 6px 27px;
  gap: 1px;
}
.item {
  display: flex;
  align-items: center;
  justify-content: space-between;
  min-height: 34px;
  padding: 0 10px;
  border-radius: 6px;
  font-size: 13px;
  color: var(--text);
  text-decoration: none;
}
.item:hover {
  background: var(--hover);
}
.item.router-link-exact-active {
  background: var(--acc-soft);
  color: var(--acc-ink);
  font-weight: 600;
}
</style>
