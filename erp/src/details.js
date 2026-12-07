/**
 * What to show when a record is opened, per doctype.
 *
 * Built from the document itself rather than Frappe's metadata API, which the
 * accountant role cannot read. `fields` are the header pairs; `table` names the
 * child table to list underneath, with its own columns.
 */

const f = (field, label, kind = 'text') => ({ field, label, kind })

const INVOICE_ITEMS = {
  field: 'items',
  columns: [
    f('item_code', 'Item'),
    f('item_name', 'Name'),
    f('batch_no', 'Batch'),
    f('qty', 'Qty', 'number'),
    f('uom', 'UOM'),
    f('rate', 'Rate', 'money'),
    f('discount_percentage', 'Disc%', 'number'),
    f('amount', 'Amount', 'money'),
  ],
}

export const DETAILS = {
  'Sales Invoice': {
    title: (d) => d.name,
    subtitle: (d) => `${d.customer || ''}`,
    submittable: true,
    fields: [
      f('customer', 'Customer'),
      f('posting_date', 'Date', 'date'),
      f('due_date', 'Due', 'date'),
      f('status', 'Status', 'status'),
      f('net_total', 'Net total', 'money'),
      f('total_taxes_and_charges', 'Tax', 'money'),
      f('grand_total', 'Grand total', 'money'),
      f('outstanding_amount', 'Outstanding', 'money'),
    ],
    table: INVOICE_ITEMS,
  },
  'Purchase Invoice': {
    title: (d) => d.name,
    subtitle: (d) => `${d.supplier || ''}`,
    submittable: true,
    fields: [
      f('supplier', 'Supplier'),
      f('posting_date', 'Date', 'date'),
      f('due_date', 'Due', 'date'),
      f('status', 'Status', 'status'),
      f('net_total', 'Net total', 'money'),
      f('total_taxes_and_charges', 'Tax', 'money'),
      f('grand_total', 'Grand total', 'money'),
      f('outstanding_amount', 'Outstanding', 'money'),
    ],
    table: INVOICE_ITEMS,
  },
  'Sales Order': {
    title: (d) => d.name,
    subtitle: (d) => d.customer,
    submittable: true,
    fields: [
      f('customer', 'Customer'),
      f('transaction_date', 'Date', 'date'),
      f('delivery_date', 'Delivery', 'date'),
      f('status', 'Status', 'status'),
      f('grand_total', 'Grand total', 'money'),
    ],
    table: INVOICE_ITEMS,
  },
  'Purchase Order': {
    title: (d) => d.name,
    subtitle: (d) => d.supplier,
    submittable: true,
    fields: [
      f('supplier', 'Supplier'),
      f('transaction_date', 'Date', 'date'),
      f('status', 'Status', 'status'),
      f('grand_total', 'Grand total', 'money'),
    ],
    table: INVOICE_ITEMS,
  },
  'Delivery Note': {
    title: (d) => d.name,
    subtitle: (d) => d.customer,
    submittable: true,
    fields: [
      f('customer', 'Customer'),
      f('posting_date', 'Date', 'date'),
      f('status', 'Status', 'status'),
      f('grand_total', 'Total', 'money'),
    ],
    table: INVOICE_ITEMS,
  },
  'Purchase Receipt': {
    title: (d) => d.name,
    subtitle: (d) => d.supplier,
    submittable: true,
    fields: [
      f('supplier', 'Supplier'),
      f('posting_date', 'Date', 'date'),
      f('status', 'Status', 'status'),
      f('grand_total', 'Total', 'money'),
    ],
    table: INVOICE_ITEMS,
  },
  'Payment Entry': {
    title: (d) => d.name,
    subtitle: (d) => d.party,
    submittable: true,
    fields: [
      f('payment_type', 'Type'),
      f('party_type', 'Party type'),
      f('party', 'Party'),
      f('posting_date', 'Date', 'date'),
      f('mode_of_payment', 'Mode'),
      f('paid_amount', 'Paid', 'money'),
      f('status', 'Status', 'status'),
    ],
    table: {
      field: 'references',
      columns: [
        f('reference_doctype', 'Against'),
        f('reference_name', 'Document'),
        f('total_amount', 'Total', 'money'),
        f('allocated_amount', 'Allocated', 'money'),
      ],
    },
  },
  'Journal Entry': {
    title: (d) => d.name,
    subtitle: (d) => d.voucher_type,
    submittable: true,
    fields: [
      f('voucher_type', 'Type'),
      f('posting_date', 'Date', 'date'),
      f('total_debit', 'Debit', 'money'),
      f('total_credit', 'Credit', 'money'),
      f('docstatus', 'Status', 'docstatus'),
    ],
    table: {
      field: 'accounts',
      columns: [
        f('account', 'Account'),
        f('party', 'Party'),
        f('debit_in_account_currency', 'Debit', 'money'),
        f('credit_in_account_currency', 'Credit', 'money'),
      ],
    },
  },
  'Stock Entry': {
    title: (d) => d.name,
    subtitle: (d) => d.stock_entry_type,
    submittable: true,
    fields: [
      f('stock_entry_type', 'Type'),
      f('posting_date', 'Date', 'date'),
      f('docstatus', 'Status', 'docstatus'),
    ],
    table: {
      field: 'items',
      columns: [
        f('item_code', 'Item'),
        f('batch_no', 'Batch'),
        f('qty', 'Qty', 'number'),
        f('basic_rate', 'Rate', 'money'),
        f('amount', 'Amount', 'money'),
      ],
    },
  },
  'Stock Reconciliation': {
    title: (d) => d.name,
    subtitle: (d) => d.purpose,
    submittable: true,
    fields: [
      f('purpose', 'Purpose'),
      f('posting_date', 'Date', 'date'),
      f('docstatus', 'Status', 'docstatus'),
    ],
    table: {
      field: 'items',
      columns: [
        f('item_code', 'Item'),
        f('batch_no', 'Batch'),
        f('qty', 'Qty', 'number'),
        f('valuation_rate', 'Valuation', 'money'),
      ],
    },
  },
  Customer: {
    title: (d) => d.customer_name || d.name,
    subtitle: (d) => d.customer_group,
    fields: [
      f('customer_name', 'Name'),
      f('customer_group', 'Group'),
      f('territory', 'Territory'),
      f('customer_type', 'Type'),
      f('tax_id', 'GSTIN'),
      f('disabled', 'Disabled', 'bool'),
    ],
  },
  Batch: {
    title: (d) => d.name,
    subtitle: (d) => d.item,
    fields: [
      f('item', 'Item'),
      f('batch_qty', 'Quantity', 'number'),
      f('expiry_date', 'Expiry', 'date'),
      f('manufacturing_date', 'Manufactured', 'date'),
      f('disabled', 'Disabled', 'bool'),
    ],
  },
  Territory: {
    title: (d) => d.name,
    fields: [f('territory_name', 'Name'), f('parent_territory', 'Parent'), f('is_group', 'Group', 'bool')],
  },
  'Item Price': {
    title: (d) => d.name,
    subtitle: (d) => d.item_code,
    fields: [
      f('item_code', 'Item'),
      f('price_list', 'Price list'),
      f('price_list_rate', 'Rate', 'money'),
      f('valid_from', 'Valid from', 'date'),
    ],
  },
  'Pricing Rule': {
    title: (d) => d.title || d.name,
    fields: [
      f('title', 'Title'),
      f('apply_on', 'Apply on'),
      f('discount_percentage', 'Discount %', 'number'),
      f('valid_from', 'From', 'date'),
      f('valid_upto', 'Upto', 'date'),
      f('disable', 'Disabled', 'bool'),
    ],
  },
  'Sales Taxes and Charges Template': {
    title: (d) => d.title || d.name,
    fields: [f('title', 'Title'), f('company', 'Company'), f('is_default', 'Default', 'bool')],
    table: {
      field: 'taxes',
      columns: [
        f('charge_type', 'Charge type'),
        f('account_head', 'Account'),
        f('rate', 'Rate', 'number'),
        f('description', 'Description'),
      ],
    },
  },
}

/** Anything without an entry still opens — just with a plain field dump. */
export const detailFor = (doctype) => DETAILS[doctype] || null
