/**
 * The menu from the design canvas, with each entry mapped to the ERPNext
 * doctype that actually holds its data. `doctype` null means the screen is a
 * report or is not wired up yet, and the UI says so rather than pretending.
 */

export const ICONS = {
  dash: 'M3 3h7v7H3zM14 3h7v7h-7zM3 14h7v7H3zM14 14h7v7h-7z',
  sale: 'M6 2h12v20l-3-2-3 2-3-2-3 2zM9 7h6M9 11h6M9 15h4',
  purchase: 'M2 3h3l2.5 12h12l2-8H6M9 20h.01M18 20h.01',
  acc: 'M4 4h16v16H4zM4 9h16M9 9v11',
  master: 'M21 8l-9-5-9 5 9 5 9-5zM3 8v8l9 5 9-5V8M12 13v8',
  inv: 'M3 7h18M3 12h18M3 17h18',
  gst: 'M9 14l6-6M9.5 8.5h.01M14.5 13.5h.01M5 3h14v18l-3-2-2 2-2-2-2 2-2-2-3 2z',
  rep: 'M4 20V10M10 20V4M16 20v-7M22 20H2',
  set: 'M12 15a3 3 0 100-6 3 3 0 000 6zM19 12a7 7 0 00-.1-1.2l2-1.6-2-3.4-2.4 1a7 7 0 00-2-1.2L14 3h-4l-.5 2.6a7 7 0 00-2 1.2l-2.4-1-2 3.4 2 1.6a7 7 0 000 2.4l-2 1.6 2 3.4 2.4-1a7 7 0 002 1.2L10 21h4l.5-2.6a7 7 0 002-1.2l2.4 1 2-3.4-2-1.6c.1-.4.1-.8.1-1.2z',
}

export const NAV = [
  { id: 'dash', label: 'Dashboard', key: 'Alt+D', icon: 'dash', to: '/' },
  {
    id: 'sale',
    label: 'Sale',
    key: 'Alt+S',
    icon: 'sale',
    items: [
      { id: 'sale-bill', label: 'Bill', key: 'F2', to: '/sale/bill', doctype: 'Sales Invoice' },
      { id: 'sale-online', label: 'Online order', to: '/sale/online', doctype: 'Sales Order' },
      { id: 'sale-issue', label: 'Stock issue', to: '/sale/issue', doctype: 'Delivery Note' },
      { id: 'sale-order', label: 'Order', to: '/sale/order', doctype: 'Sales Order' },
      { id: 'sale-return', label: 'Return', to: '/sale/return', doctype: 'Sales Invoice', returns: true },
      { id: 'sale-brk', label: 'Breakage / expiry receive', to: '/sale/breakage', doctype: 'Stock Entry' },
      { id: 'sale-draft', label: 'Draft', to: '/sale/draft', doctype: 'Sales Invoice', draft: true },
    ],
  },
  {
    id: 'purchase',
    label: 'Purchase',
    key: 'Alt+P',
    icon: 'purchase',
    items: [
      { id: 'pur-bill', label: 'Bill', to: '/purchase/bill', doctype: 'Purchase Invoice' },
      { id: 'pur-challan', label: 'Challan', to: '/purchase/challan', doctype: 'Purchase Receipt' },
      { id: 'pur-recv', label: 'Stock receive', to: '/purchase/receive', doctype: 'Purchase Receipt' },
      { id: 'pur-order', label: 'Order', to: '/purchase/order', doctype: 'Purchase Order' },
      { id: 'pur-return', label: 'Return', to: '/purchase/return', doctype: 'Purchase Invoice', returns: true },
      { id: 'pur-brk', label: 'Breakage / expiry issue', to: '/purchase/breakage', doctype: 'Stock Entry' },
      { id: 'pur-draft', label: 'Draft', to: '/purchase/draft', doctype: 'Purchase Invoice', draft: true },
    ],
  },
  {
    id: 'acc',
    label: 'Accounts',
    key: 'Alt+A',
    icon: 'acc',
    items: [
      { id: 'rcpt', label: 'Receipt', key: 'Alt+R', to: '/accounts/receipt', doctype: 'Payment Entry', payment: 'Receive' },
      { id: 'pay', label: 'Payment', to: '/accounts/payment', doctype: 'Payment Entry', payment: 'Pay' },
      { id: 'dn', label: 'Debit note', to: '/accounts/debit-note', doctype: 'Purchase Invoice', returns: true },
      { id: 'cn', label: 'Credit note', to: '/accounts/credit-note', doctype: 'Sales Invoice', returns: true },
      { id: 'contra', label: 'Contra', to: '/accounts/contra', doctype: 'Journal Entry', voucher: 'Contra Entry' },
      { id: 'jv', label: 'Journal', to: '/accounts/journal', doctype: 'Journal Entry' },
    ],
  },
  {
    id: 'master',
    label: 'Masters',
    key: 'Alt+M',
    icon: 'master',
    items: [
      { id: 'item', label: 'Item', key: 'Alt+I', to: '/masters/item', doctype: 'Item' },
      { id: 'ledger', label: 'Ledger / party', to: '/masters/ledger', doctype: 'Customer' },
      { id: 'saletype', label: 'Sale types (GST)', to: '/masters/sale-type', doctype: 'Sales Taxes and Charges Template' },
      { id: 'disc', label: 'Company discount', to: '/masters/discount', doctype: 'Pricing Rule' },
      { id: 'special', label: 'Party special rates', to: '/masters/special-rate', doctype: 'Item Price' },
      { id: 'area', label: 'Area & route', to: '/masters/area', doctype: 'Territory' },
      { id: 'opening', label: 'Opening balance', to: '/masters/opening', doctype: null },
    ],
  },
  {
    id: 'inv',
    label: 'Inventory',
    key: 'Alt+V',
    icon: 'inv',
    items: [
      { id: 'stock', label: 'Stock & batches', to: '/inventory/stock', doctype: 'Batch' },
      // Same doctype as stock, narrowed to what is close to expiry or past it.
      { id: 'expiry', label: 'Expiry management', to: '/inventory/expiry', doctype: 'Batch', expiring: 180 },
      { id: 'adjust', label: 'Stock adjustment', to: '/inventory/adjustment', doctype: 'Stock Reconciliation' },
    ],
  },
  {
    id: 'gst',
    label: 'GST',
    key: 'Alt+G',
    icon: 'gst',
    items: [
      { id: 'gstr1', label: 'GSTR-1', to: '/gst/gstr-1', doctype: null },
      { id: 'gstr3b', label: 'GSTR-3B', to: '/gst/gstr-3b', doctype: null },
      { id: 'eway', label: 'E-way bills', to: '/gst/e-way-bill', doctype: null },
    ],
  },
  {
    id: 'rep',
    label: 'Reports',
    key: 'Alt+O',
    icon: 'rep',
    items: [
      { id: 'reg', label: 'Registers', to: '/reports/registers', doctype: null },
      { id: 'outs', label: 'Outstanding', to: '/reports/outstanding', doctype: null },
      { id: 'schh', label: 'Schedule H / H1', to: '/reports/schedule-h', doctype: null },
    ],
  },
  {
    id: 'set',
    label: 'Settings',
    key: 'Alt+T',
    icon: 'set',
    items: [
      { id: 'set-overview', label: 'Company & preferences', to: '/settings' },
      { id: 'm-item-group', label: 'Item groups', to: '/settings/item-group', master: true },
      { id: 'm-brand', label: 'Brands', to: '/settings/brand', master: true },
      { id: 'm-uom', label: 'Units', to: '/settings/uom', master: true },
      { id: 'm-customer', label: 'Customers', to: '/settings/customer', master: true },
      { id: 'm-customer-group', label: 'Customer groups', to: '/settings/customer-group', master: true },
      { id: 'm-supplier', label: 'Suppliers', to: '/settings/supplier', master: true },
      { id: 'm-supplier-group', label: 'Supplier groups', to: '/settings/supplier-group', master: true },
      { id: 'm-warehouse', label: 'Warehouses', to: '/settings/warehouse', master: true },
      { id: 'm-territory', label: 'Areas & routes', to: '/settings/territory', master: true },
      { id: 'm-price-list', label: 'Price lists', to: '/settings/price-list', master: true },
      { id: 'm-item-price', label: 'Party special rates', to: '/settings/item-price', master: true },
      { id: 'm-mode-of-payment', label: 'Payment modes', to: '/settings/mode-of-payment', master: true },
      { id: 'm-cost-center', label: 'Cost centres', to: '/settings/cost-center', master: true },
    ],
  },
]

/** Flat lookup of every leaf, for the router and the command palette. */
export const SCREENS = NAV.flatMap((g) =>
  g.items ? g.items.map((i) => ({ ...i, group: g.label })) : [{ ...g, group: g.label }],
)

export const screenFor = (path) => SCREENS.find((s) => s.to === path)
