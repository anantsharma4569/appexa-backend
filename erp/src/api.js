/**
 * Frappe API access for the ERP.
 *
 * The ERP is served by Frappe from the same origin, so the session cookie is
 * sent automatically and there is no token to manage. The CSRF token is handed
 * to the page by www/erp.py and has to go back on every write, because the
 * accountant is a real logged-in user, not a Guest.
 */

const csrfToken = () => window.csrf_token || ''

async function call(path, { method = 'POST', body, params } = {}) {
  let url = path
  if (params) {
    const qs = new URLSearchParams(params).toString()
    url += (url.includes('?') ? '&' : '?') + qs
  }

  const response = await fetch(url, {
    method,
    credentials: 'same-origin',
    headers: {
      Accept: 'application/json',
      'Content-Type': 'application/json; charset=utf-8',
      ...(method === 'GET' ? {} : { 'X-Frappe-CSRF-Token': csrfToken() }),
    },
    body: method === 'GET' ? undefined : JSON.stringify(body || {}),
  })

  const payload = await response.json().catch(() => ({}))

  if (!response.ok) {
    throw buildError(response, payload)
  }
  return payload
}

function buildError(response, payload) {
  let detail = ''
  try {
    detail = JSON.parse(payload._server_messages || '[]')
      .map((m) => JSON.parse(m).message)
      .join(' ')
  } catch {
    // Not a Frappe validation error; fall through to the generic text.
  }
  const error = new Error(
    detail || payload.exception || `Request failed (${response.status})`,
  )
  error.status = response.status
  error.type = payload.exc_type
  return error
}

/** Call a whitelisted method by dotted path. */
export const method = (name, args) =>
  call(`/api/method/${name}`, { body: args }).then((r) => r.message)

/** Fetch a list of documents. Frappe wants its list args JSON-encoded. */
export const getList = (doctype, { fields = ['name'], filters, limit = 50, order_by, start = 0 } = {}) =>
  call(`/api/resource/${encodeURIComponent(doctype)}`, {
    method: 'GET',
    params: {
      fields: JSON.stringify(fields),
      ...(filters ? { filters: JSON.stringify(filters) } : {}),
      limit_page_length: limit,
      limit_start: start,
      ...(order_by ? { order_by } : {}),
    },
  }).then((r) => r.data)

export const getDoc = (doctype, name) =>
  call(`/api/resource/${encodeURIComponent(doctype)}/${encodeURIComponent(name)}`, {
    method: 'GET',
  }).then((r) => r.data)

export const getCount = (doctype, filters) =>
  method('frappe.client.get_count', { doctype, filters: filters || {} })

/** Create a document. ERPNext recalculates taxes and totals on insert, so the
 *  returned doc — not the client-side preview — is the authoritative one. */
export const createDoc = (doc) =>
  call(`/api/resource/${encodeURIComponent(doc.doctype)}`, { body: doc }).then((r) => r.data)

/** A single field off a document, without fetching the whole thing. */
export const getValue = (doctype, filters, fieldname) =>
  method('frappe.client.get_value', { doctype, filters, fieldname })

/**
 * Delete a document. Frappe refuses when another record still links to it —
 * that refusal is the correct answer and its message is worth showing.
 */
export const deleteDoc = (doctype, name) =>
  call(`/api/resource/${encodeURIComponent(doctype)}/${encodeURIComponent(name)}`, {
    method: 'DELETE',
  })

/** Who is signed in, and are they allowed in here. */
export const session = {
  async whoami() {
    const user = await method('frappe.auth.get_logged_user')
    return user && user !== 'Guest' ? user : null
  },
  login: (usr, pwd) => call('/api/method/login', { body: { usr, pwd } }),
  logout: () => call('/api/method/logout', {}),
}

/** Indian number formatting, which is what every figure on these screens uses. */
export const money = (value) =>
  new Intl.NumberFormat('en-IN', {
    minimumFractionDigits: 2,
    maximumFractionDigits: 2,
  }).format(Number(value || 0))

export const shortDate = (value) => {
  if (!value) return '—'
  const d = new Date(value)
  return Number.isNaN(d.getTime())
    ? String(value)
    : d.toLocaleDateString('en-IN', { day: '2-digit', month: 'short', year: '2-digit' })
}
