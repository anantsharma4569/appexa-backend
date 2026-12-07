<script setup>
/**
 * Type-ahead against any doctype — customers, items, batches.
 *
 * Keyboard-first like the rest: arrows move through matches, Enter picks,
 * Escape closes. Queries are debounced so a fast typist does not fire one
 * request per keystroke.
 */
import { nextTick, onBeforeUnmount, ref, watch } from 'vue'
import { getList } from '@/api'

const props = defineProps({
  doctype: { type: String, required: true },
  label: { type: String, default: '' },
  placeholder: { type: String, default: 'Start typing…' },
  // Field shown beside the code, e.g. item_name next to item_code.
  descriptionField: { type: String, default: '' },
  searchField: { type: String, default: 'name' },
  filters: { type: Object, default: () => ({}) },
  disabled: { type: Boolean, default: false },
})
const emit = defineEmits(['picked'])
const model = defineModel({ type: String, default: '' })

const open = ref(false)
const matches = ref([])
const active = ref(0)
const loading = ref(false)
const error = ref('')
let timer = null

const fields = () => {
  const f = ['name']
  if (props.descriptionField) f.push(props.descriptionField)
  return f
}

async function search(text) {
  loading.value = true
  error.value = ''
  try {
    const filters = { ...props.filters }
    if (text) filters[props.searchField] = ['like', `%${text}%`]
    matches.value = await getList(props.doctype, { fields: fields(), filters, limit: 12 })
    active.value = 0
    open.value = true
  } catch (e) {
    matches.value = []
    error.value = e.status === 403 ? `No permission to read ${props.doctype}.` : e.message
    open.value = true
  } finally {
    loading.value = false
  }
}

watch(model, (value) => {
  if (props.disabled) return
  clearTimeout(timer)
  timer = setTimeout(() => search(value), 180)
})

onBeforeUnmount(() => clearTimeout(timer))

function pick(row) {
  if (!row) return
  model.value = row.name
  open.value = false
  emit('picked', row)
}

function onKey(e) {
  if (e.key === 'ArrowDown') {
    e.preventDefault()
    if (!open.value) return search(model.value)
    active.value = Math.min(active.value + 1, matches.value.length - 1)
  } else if (e.key === 'ArrowUp') {
    e.preventDefault()
    active.value = Math.max(active.value - 1, 0)
  } else if (e.key === 'Enter' && open.value) {
    e.preventDefault()
    pick(matches.value[active.value])
  } else if (e.key === 'Escape') {
    open.value = false
  }
}

// A click outside should close it, but a click on a match must land first.
const blur = () => nextTick(() => setTimeout(() => (open.value = false), 120))
</script>

<template>
  <div class="field lookup">
    <label v-if="label">{{ label }}</label>
    <div class="box">
      <input
        v-model="model"
        class="input"
        type="text"
        :placeholder="placeholder"
        :disabled="disabled"
        autocomplete="off"
        role="combobox"
        :aria-expanded="open"
        aria-autocomplete="list"
        @keydown="onKey"
        @focus="search(model)"
        @blur="blur"
      />

      <ul v-if="open" class="menu card" role="listbox">
        <li v-if="loading" class="note muted">Searching…</li>
        <li v-else-if="error" class="note err">{{ error }}</li>
        <li v-else-if="!matches.length" class="note muted">No match</li>
        <li
          v-for="(m, i) in matches"
          v-else
          :key="m.name"
          role="option"
          :aria-selected="i === active"
          :class="{ on: i === active }"
          @mousedown.prevent="pick(m)"
          @mouseenter="active = i"
        >
          <span class="code">{{ m.name }}</span>
          <span v-if="descriptionField && m[descriptionField]" class="muted desc">
            {{ m[descriptionField] }}
          </span>
        </li>
      </ul>
    </div>
  </div>
</template>

<style scoped>
.lookup {
  position: relative;
}
.box {
  position: relative;
}
.menu {
  position: absolute;
  top: calc(100% + 4px);
  left: 0;
  right: 0;
  max-height: 260px;
  overflow: auto;
  margin: 0;
  padding: 4px;
  list-style: none;
  z-index: 30;
  box-shadow: 0 12px 32px rgba(0, 0, 0, 0.18);
}
.menu li {
  display: flex;
  flex-direction: column;
  gap: 1px;
  padding: 7px 9px;
  border-radius: 6px;
  font-size: 13px;
  cursor: pointer;
}
.menu li.on {
  background: var(--acc-soft);
  color: var(--acc-ink);
}
.note {
  cursor: default;
}
.note.err {
  color: var(--red);
}
.code {
  font-weight: 500;
}
.desc {
  font-size: 12px;
}
</style>
