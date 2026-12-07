/**
 * Column sets per ERPNext doctype, shared by the list screens.
 * kind drives formatting in DataTable: text | money | date | bool | docstatus | status
 */

const col = (field, label, kind = 'text') => ({ field, label, kind })

export const COLUMNS = {
  'Sales Invoice': [
    col('name', 'Invoice'),
    col('posting_date', 'Date', 'date'),
    col('customer', 'Customer'),
    col('grand_total', 'Total', 'money'),
    col('outstanding_amount', 'Outstanding', 'money'),
    col('status', 'Status', 'status'),
  ],
  'Purchase Invoice': [
    col('name', 'Bill'),
    col('posting_date', 'Date', 'date'),
    col('supplier', 'Supplier'),
    col('grand_total', 'Total', 'money'),
    col('outstanding_amount', 'Outstanding', 'money'),
    col('status', 'Status', 'status'),
  ],
  'Sales Order': [
    col('name', 'Order'),
    col('transaction_date', 'Date', 'date'),
    col('customer', 'Customer'),
    col('grand_total', 'Total', 'money'),
    col('status', 'Status', 'status'),
  ],
  'Purchase Order': [
    col('name', 'Order'),
    col('transaction_date', 'Date', 'date'),
    col('supplier', 'Supplier'),
    col('grand_total', 'Total', 'money'),
    col('status', 'Status', 'status'),
  ],
  'Delivery Note': [
    col('name', 'Note'),
    col('posting_date', 'Date', 'date'),
    col('customer', 'Customer'),
    col('grand_total', 'Total', 'money'),
    col('status', 'Status', 'status'),
  ],
  'Purchase Receipt': [
    col('name', 'Receipt'),
    col('posting_date', 'Date', 'date'),
    col('supplier', 'Supplier'),
    col('grand_total', 'Total', 'money'),
    col('status', 'Status', 'status'),
  ],
  'Payment Entry': [
    col('name', 'Voucher'),
    col('posting_date', 'Date', 'date'),
    col('party', 'Party'),
    col('paid_amount', 'Amount', 'money'),
    col('mode_of_payment', 'Mode'),
    col('status', 'Status', 'status'),
  ],
  'Journal Entry': [
    col('name', 'Voucher'),
    col('posting_date', 'Date', 'date'),
    col('voucher_type', 'Type'),
    col('total_debit', 'Debit', 'money'),
    col('docstatus', 'Status', 'docstatus'),
  ],
  Item: [
    col('name', 'Code'),
    col('item_name', 'Name'),
    col('item_group', 'Group'),
    col('stock_uom', 'UOM'),
    col('disabled', 'Disabled', 'bool'),
  ],
  Customer: [
    col('name', 'Customer'),
    col('customer_group', 'Group'),
    col('territory', 'Territory'),
    col('disabled', 'Disabled', 'bool'),
  ],
  Batch: [
    col('name', 'Batch'),
    col('item', 'Item'),
    col('batch_qty', 'Qty', 'money'),
    col('expiry_date', 'Expiry', 'date'),
    col('disabled', 'Disabled', 'bool'),
  ],
  'Stock Entry': [
    col('name', 'Entry'),
    col('posting_date', 'Date', 'date'),
    col('stock_entry_type', 'Type'),
    col('docstatus', 'Status', 'docstatus'),
  ],
  'Stock Reconciliation': [
    col('name', 'Entry'),
    col('posting_date', 'Date', 'date'),
    col('purpose', 'Purpose'),
    col('docstatus', 'Status', 'docstatus'),
  ],
  'Sales Taxes and Charges Template': [
    col('name', 'Template'),
    col('company', 'Company'),
    col('is_default', 'Default', 'bool'),
  ],
  'Pricing Rule': [
    col('name', 'Rule'),
    col('title', 'Title'),
    col('discount_percentage', 'Discount %', 'money'),
    col('disable', 'Disabled', 'bool'),
  ],
  'Item Price': [
    col('name', 'Price'),
    col('item_code', 'Item'),
    col('price_list', 'Price list'),
    col('price_list_rate', 'Rate', 'money'),
  ],
  Territory: [col('name', 'Territory'), col('parent_territory', 'Parent'), col('is_group', 'Group', 'bool')],
}

const FALLBACK = [col('name', 'Name'), col('modified', 'Changed', 'date')]

export const columnsFor = (doctype) => COLUMNS[doctype] || FALLBACK
