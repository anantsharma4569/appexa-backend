<script setup>
/**
 * One screen serving every simple master: list on the left, create-or-edit
 * panel on the right, delete included. Driven by masters.js, so adding a
 * master is a definition rather than a new component.
 */
import { computed, onBeforeUnmount, onMounted, ref, watch } from 'vue'
import { useRoute } from 'vue-router'
import { createDoc, deleteDoc, getDoc, getList, method } from '@/api'
import { masterFor } from '@/masters'
import DataTable from '@/components/ui/DataTable.vue'
import LookupInput from '@/components/ui/LookupInput.vue'
import ScreenToolbar from '@/components/ui/ScreenToolbar.vue'
import ModalDialog from '@/components/ui/ModalDialog.vue'

const route = useRoute()
const spec = computed(() => masterFor(String(route.params.key || '')))

const rows = ref([])
const loading = ref(false)
const error = ref('')
const filter = ref('')
const toast = ref('')

const editing = ref(null) // null = panel closed, '' = creating, 'NAME' = editing
const form = ref({})
const saving = ref(false)
const confirmDelete = ref(false)

const columns = computed(() =>
  (spec.value?.columns || ['name']).map((field) => ({
    field,
    label: field === 'name' ? 'Name' : field.replace(/_/g, ' ').replace(/^./, (c) => c.toUpperCase()),
    kind: guessKind(field),
  })),
)

function guessKind(field) {
  if (/^(is_group|enabled|disabled|selling|buying|must_be_whole_number)$/.test(field)) return 'bool'
  if (/rate|amount/.test(field)) return 'money'
  if (/date/.test(field)) return 'date'
  return 'text'
}

function blank() {
  const f = {}
  for (const fld of spec.value?.fields || []) f[fld.fieldname] = fld.default ?? (fld.type === 'check' ? 0 : '')
  return f
}

async function load() {
  if (!spec.value) return
  loading.value = true
  error.value = ''
  try {
    rows.value = await getList(spec.value.doctype, {
      fields: spec.value.columns,
      limit: 200,
      order_by: 'modified desc',
    })
  } catch (e) {
    rows.value = []
    error.value =
      e.status === 403 ? `You do not have permission to view ${spec.value.doctype}.` : e.message
  } finally {
    loading.value = false
  }
}

onMounted(load)
watch(() => route.params.key, () => {
  editing.value = null
  filter.value = ''
  load()
})

const visible = computed(() => {
  const q = filter.value.trim().toLowerCase()
  if (!q) return rows.value
  return rows.value.filter((r) =>
    columns.value.some((c) => String(r[c.field] ?? '').toLowerCase().includes(q)),
  )
})

function startCreate() {
  form.value = blank()
  editing.value = ''
  error.value = ''
}

async function startEdit(row) {
  if (!row) return
  error.value = ''
  try {
    const doc = await getDoc(spec.value.doctype, row.name)
    form.value = { ...blank(), ...doc }
    editing.value = row.name
  } catch (e) {
    error.value = e.message
  }
}

async function save() {
  error.value = ''
  for (const fld of spec.value.fields) {
    if (fld.required && !String(form.value[fld.fieldname] ?? '').trim()) {
      error.value = `${fld.label} is required.`
      return
    }
  }
  saving.value = true
  try {
    const payload = {}
    for (const fld of spec.value.fields) payload[fld.fieldname] = form.value[fld.fieldname]

    if (editing.value === '') {
      await createDoc({ doctype: spec.value.doctype, ...payload })
      toast.value = `${cap(spec.value.singular)} created`
    } else {
      await method('frappe.client.set_value', {
        doctype: spec.value.doctype,
        name: editing.value,
        fieldname: payload,
      })
      toast.value = `${cap(spec.value.singular)} saved`
    }
    editing.value = null
    await load()
  } catch (e) {
    error.value = e.message
  } finally {
    saving.value = false
  }
}

async function remove() {
  error.value = ''
  saving.value = true
  try {
    await deleteDoc(spec.value.doctype, editing.value)
    toast.value = `${cap(spec.value.singular)} deleted`
    confirmDelete.value = false
    editing.value = null
    await load()
  } catch (e) {
    // Frappe refuses when something still points at the record, which is the
    // correct answer — show its reason rather than a generic failure.
    error.value = e.message
    confirmDelete.value = false
  } finally {
    saving.value = false
  }
}

const cap = (s) => s.charAt(0).toUpperCase() + s.slice(1)

function onKey(e) {
  if (e.key === 'Escape' && editing.value !== null && !confirmDelete.value) editing.value = null
}
onMounted(() => window.addEventListener('keydown', onKey))
onBeforeUnmount(() => window.removeEventListener('keydown', onKey))
</script>

<template>
  <section v-if="spec" class="screen">
    <ScreenToolbar
      v-model="filter"
      :title="spec.label"
      :subtitle="`${spec.hint} · ${visible.length} ${visible.length === 1 ? 'record' : 'records'}`"
    >
      <button type="button" class="btn" :disabled="loading" @click="load">Refresh</button>
      <button type="button" class="btn btn-primary" @click="startCreate">
        New {{ spec.singular }}
      </button>
    </ScreenToolbar>

    <p v-if="error" class="formerr" role="alert">{{ error }}</p>
    <p v-if="toast" class="ok" role="status">{{ toast }}</p>

    <div class="cols" :class="{ open: editing !== null }">
      <div class="card list">
        <DataTable
          :columns="columns"
          :rows="visible"
          :loading="loading"
          :empty-text="filter ? `Nothing matches “${filter}”.` : `No ${spec.label.toLowerCase()} yet.`"
          :keyboard="editing === null"
          @open="startEdit"
        />
      </div>

      <aside v-if="editing !== null" class="card panel">
        <header class="panel-head">
          <h2>{{ editing === '' ? `New ${spec.singular}` : `Edit · ${editing}` }}</h2>
          <button type="button" class="x" aria-label="Close" @click="editing = null">×</button>
        </header>

        <div class="panel-body">
          <template v-for="fld in spec.fields" :key="fld.fieldname">
            <LookupInput
              v-if="fld.type === 'link'"
              v-model="form[fld.fieldname]"
              :doctype="fld.doctype"
              :label="fld.label + (fld.required ? ' *' : '')"
              :filters="fld.filters || {}"
              :description-field="fld.description || ''"
              placeholder="Start typing…"
            />

            <label v-else-if="fld.type === 'check'" class="check">
              <input v-model="form[fld.fieldname]" type="checkbox" :true-value="1" :false-value="0" />
              <span>
                <strong>{{ fld.label }}</strong>
                <span v-if="fld.hint" class="muted hint">{{ fld.hint }}</span>
              </span>
            </label>

            <div v-else class="field">
              <label :for="fld.fieldname">{{ fld.label }}<span v-if="fld.required" class="req"> *</span></label>
              <select v-if="fld.type === 'select'" :id="fld.fieldname" v-model="form[fld.fieldname]" class="input">
                <option v-for="o in fld.options" :key="o">{{ o }}</option>
              </select>
              <textarea v-else-if="fld.type === 'text'" :id="fld.fieldname" v-model="form[fld.fieldname]" class="input area" />
              <input
                v-else
                :id="fld.fieldname"
                v-model="form[fld.fieldname]"
                class="input"
                :type="fld.type === 'currency' || fld.type === 'int' ? 'number' : fld.type === 'date' ? 'date' : 'text'"
                :step="fld.type === 'currency' ? '0.01' : undefined"
              />
              <span v-if="fld.hint" class="muted hint">{{ fld.hint }}</span>
            </div>
          </template>
        </div>

        <footer class="panel-foot">
          <button
            v-if="editing !== '' && spec.canDelete !== false"
            type="button"
            class="btn danger"
            :disabled="saving"
            @click="confirmDelete = true"
          >
            Delete
          </button>
          <span class="spacer" />
          <button type="button" class="btn" @click="editing = null">Cancel <span class="kbd">Esc</span></button>
          <button type="button" class="btn btn-primary" :disabled="saving" @click="save">
            {{ saving ? 'Saving…' : 'Save' }}
          </button>
        </footer>
      </aside>
    </div>

    <ModalDialog
      v-model="confirmDelete"
      :title="`Delete this ${spec.singular}?`"
      :subtitle="String(editing)"
      width="440px"
    >
      <p class="small">
        This cannot be undone. If anything still refers to it, the deletion will be refused and
        nothing will change.
      </p>
      <template #footer>
        <button type="button" class="btn" @click="confirmDelete = false">Keep it</button>
        <button type="button" class="btn danger" :disabled="saving" @click="remove">
          {{ saving ? 'Deleting…' : 'Delete' }}
        </button>
      </template>
    </ModalDialog>
  </section>

  <section v-else class="screen">
    <p class="empty">Unknown master.</p>
  </section>
</template>

<style scoped>
.screen {
  display: flex;
  flex-direction: column;
  gap: 14px;
  padding: 18px 24px 20px;
  flex: 1;
  min-height: 0;
}
.cols {
  display: grid;
  grid-template-columns: 1fr;
  gap: 14px;
  flex: 1;
  min-height: 0;
}
.cols.open {
  grid-template-columns: minmax(0, 1fr) 380px;
}
.list {
  overflow: hidden;
  display: flex;
  flex-direction: column;
  min-height: 0;
}
.panel {
  display: flex;
  flex-direction: column;
  min-height: 0;
  max-height: 100%;
}
.panel-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 10px;
  padding: 14px 16px;
  border-bottom: 1px solid var(--line);
}
.panel-head h2 {
  font-size: 14px;
  font-weight: 600;
  overflow-wrap: anywhere;
}
.x {
  border: 0;
  background: none;
  color: var(--muted);
  font-size: 22px;
  line-height: 1;
  cursor: pointer;
}
.x:hover {
  color: var(--text);
}
.panel-body {
  padding: 16px;
  display: flex;
  flex-direction: column;
  gap: 14px;
  overflow: auto;
}
.area {
  height: 80px;
  padding: 8px 10px;
  resize: vertical;
}
.hint {
  font-size: 11px;
}
.check {
  display: flex;
  align-items: flex-start;
  gap: 10px;
  cursor: pointer;
}
.check input {
  width: 18px;
  height: 18px;
  margin-top: 2px;
  flex: none;
  accent-color: var(--acc);
}
.check span {
  display: flex;
  flex-direction: column;
  gap: 2px;
  font-size: 13px;
}
.panel-foot {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 12px 16px;
  border-top: 1px solid var(--line);
}
.spacer {
  flex: 1;
}
.danger {
  color: var(--red);
  border-color: var(--red);
}
.danger:hover:not(:disabled) {
  background: var(--red-soft);
}
.ok {
  margin: 0;
  padding: 10px 12px;
  border-radius: 8px;
  background: var(--green-soft);
  color: var(--green);
  font-size: 13px;
}
.small {
  font-size: 13px;
  margin: 0;
  line-height: 1.6;
}
@media (max-width: 1100px) {
  .cols.open {
    grid-template-columns: 1fr;
  }
}
</style>
