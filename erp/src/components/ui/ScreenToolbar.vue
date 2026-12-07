<script setup>
/** The header strip every screen carries: title, record count, a filter box
 *  bound to F10, and whatever actions the screen adds through the slot. */
import { onBeforeUnmount, onMounted } from 'vue'

defineProps({
  title: { type: String, required: true },
  subtitle: { type: String, default: '' },
  filterable: { type: Boolean, default: true },
})
const model = defineModel({ type: String, default: '' })

const ID = 'screen-filter'

function onKey(e) {
  if (e.key === 'F10') {
    e.preventDefault()
    document.getElementById(ID)?.focus()
  }
}

onMounted(() => window.addEventListener('keydown', onKey))
onBeforeUnmount(() => window.removeEventListener('keydown', onKey))
</script>

<template>
  <header class="bar">
    <div class="titles">
      <h1>{{ title }}</h1>
      <p v-if="subtitle" class="muted sub">{{ subtitle }}</p>
    </div>
    <div class="actions">
      <label v-if="filterable" class="filter">
        <input
          :id="ID"
          v-model="model"
          type="search"
          placeholder="Filter"
          aria-label="Filter records"
          @keydown.esc="model = ''"
        />
        <span class="kbd">F10</span>
      </label>
      <slot />
    </div>
  </header>
</template>

<style scoped>
.bar {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
}
h1 {
  font-size: 20px;
  font-weight: 700;
}
.sub {
  margin: 4px 0 0;
  font-size: 13px;
}
.actions {
  display: flex;
  align-items: center;
  gap: 8px;
}
.filter {
  display: flex;
  align-items: center;
  gap: 8px;
  height: 36px;
  padding: 0 10px;
  border: 1px solid var(--line2);
  border-radius: 8px;
  background: var(--surf);
}
.filter input {
  border: 0;
  outline: none;
  background: transparent;
  font: inherit;
  font-size: 13px;
  color: var(--text);
  width: 160px;
}
</style>
