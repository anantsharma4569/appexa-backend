<script setup>
/** Centred dialog — the batch pop-up and confirmations. Escape closes it and
 *  focus moves inside on open, so the keyboard never escapes to the page. */
import { nextTick, onBeforeUnmount, onMounted, ref, watch } from 'vue'

const props = defineProps({
  title: { type: String, required: true },
  subtitle: { type: String, default: '' },
  width: { type: String, default: '560px' },
})
const emit = defineEmits(['close'])
const open = defineModel({ type: Boolean, default: false })

const panel = ref(null)

watch(open, (is) => {
  if (is) nextTick(() => panel.value?.querySelector('input, button, [tabindex]')?.focus())
})

function onKey(e) {
  if (open.value && e.key === 'Escape') {
    e.preventDefault()
    e.stopPropagation()
    close()
  }
}

function close() {
  open.value = false
  emit('close')
}

onMounted(() => window.addEventListener('keydown', onKey, true))
onBeforeUnmount(() => window.removeEventListener('keydown', onKey, true))
</script>

<template>
  <div v-if="open" class="backdrop" @mousedown.self="close">
    <div
      ref="panel"
      class="card panel"
      role="dialog"
      aria-modal="true"
      :aria-label="title"
      :style="{ width }"
    >
      <header class="head">
        <div>
          <h2>{{ title }}</h2>
          <p v-if="subtitle" class="muted sub">{{ subtitle }}</p>
        </div>
        <button type="button" class="x" aria-label="Close" @click="close">×</button>
      </header>

      <div class="body"><slot /></div>

      <footer v-if="$slots.footer" class="foot"><slot name="footer" /></footer>
    </div>
  </div>
</template>

<style scoped>
.backdrop {
  position: fixed;
  inset: 0;
  background: rgba(8, 15, 25, 0.45);
  display: grid;
  place-items: center;
  padding: 24px;
  z-index: 100;
}
.panel {
  max-width: 100%;
  max-height: 85vh;
  display: flex;
  flex-direction: column;
  box-shadow: 0 24px 60px rgba(0, 0, 0, 0.3);
}
.head {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 12px;
  padding: 16px 18px;
  border-bottom: 1px solid var(--line);
}
.head h2 {
  font-size: 15px;
}
.sub {
  margin: 3px 0 0;
  font-size: 12px;
}
.x {
  border: 0;
  background: transparent;
  color: var(--muted);
  font-size: 22px;
  line-height: 1;
  cursor: pointer;
  padding: 0 2px;
}
.x:hover {
  color: var(--text);
}
.body {
  padding: 16px 18px;
  overflow: auto;
  min-height: 0;
}
.foot {
  display: flex;
  justify-content: flex-end;
  gap: 8px;
  padding: 14px 18px;
  border-top: 1px solid var(--line);
}
</style>
