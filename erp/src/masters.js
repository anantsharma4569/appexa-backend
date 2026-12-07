/**
 * The masters an Appexa accountant maintains, and the fields each one needs.
 *
 * One definition drives the list, the form and the delete action, so a master
 * is a few lines here rather than a screen of its own. Anything needing a
 * tailored layout — Item, for one — keeps its own component.
 *
 * field types: data | link | check | select | currency | int | date | text
 */

const d = (fieldname, label, type = 'data', extra = {}) => ({ fieldname, label, type, ...extra })

export const MASTERS = {
  'item-group': {
    doctype: 'Item Group',
    label: 'Item groups',
    singular: 'item group',
    hint: 'Dosage families — tablets, capsules, syrups, injectables',
    titleField: 'item_group_name',
    columns: ['name', 'parent_item_group', 'is_group'],
    fields: [
      d('item_group_name', 'Group name', 'data', { required: true }),
      d('parent_item_group', 'Parent group', 'link', { doctype: 'Item Group', filters: { is_group: 1 } }),
      d('is_group', 'Is a group', 'check', { hint: 'Groups hold other groups and cannot be chosen on an item' }),
    ],
  },
  brand: {
    doctype: 'Brand',
    label: 'Brands',
    singular: 'brand',
    hint: 'Manufacturer or marketing company',
    titleField: 'brand',
    columns: ['name', 'description'],
    fields: [
      d('brand', 'Brand name', 'data', { required: true }),
      d('description', 'Description', 'text'),
    ],
  },
  uom: {
    doctype: 'UOM',
    label: 'Units',
    singular: 'unit',
    hint: 'Vial, Strip, Box, Bottle, Tube',
    titleField: 'uom_name',
    columns: ['name', 'must_be_whole_number', 'enabled'],
    fields: [
      d('uom_name', 'Unit name', 'data', { required: true }),
      d('must_be_whole_number', 'Whole numbers only', 'check', { hint: 'No half vials' }),
      d('enabled', 'Enabled', 'check', { default: 1 }),
    ],
  },
  'customer-group': {
    doctype: 'Customer Group',
    label: 'Customer groups',
    singular: 'customer group',
    hint: 'Hospital, distributor, retail',
    titleField: 'customer_group_name',
    columns: ['name', 'parent_customer_group', 'is_group'],
    fields: [
      d('customer_group_name', 'Group name', 'data', { required: true }),
      d('parent_customer_group', 'Parent group', 'link', {
        doctype: 'Customer Group',
        filters: { is_group: 1 },
      }),
      d('is_group', 'Is a group', 'check'),
    ],
  },
  'supplier-group': {
    doctype: 'Supplier Group',
    label: 'Supplier groups',
    singular: 'supplier group',
    hint: 'Local, interstate, importer',
    titleField: 'supplier_group_name',
    columns: ['name', 'parent_supplier_group', 'is_group'],
    fields: [
      d('supplier_group_name', 'Group name', 'data', { required: true }),
      d('parent_supplier_group', 'Parent group', 'link', {
        doctype: 'Supplier Group',
        filters: { is_group: 1 },
      }),
      d('is_group', 'Is a group', 'check'),
    ],
  },
  supplier: {
    doctype: 'Supplier',
    label: 'Suppliers',
    singular: 'supplier',
    hint: 'Manufacturers and C&F agents',
    titleField: 'supplier_name',
    columns: ['name', 'supplier_group', 'disabled'],
    fields: [
      d('supplier_name', 'Supplier name', 'data', { required: true }),
      d('supplier_group', 'Group', 'link', { doctype: 'Supplier Group', filters: { is_group: 0 }, required: true }),
      d('tax_id', 'GSTIN'),
      d('disabled', 'Disabled', 'check'),
    ],
  },
  customer: {
    doctype: 'Customer',
    label: 'Customers',
    singular: 'customer',
    hint: 'Hospitals, distributors, retailers',
    titleField: 'customer_name',
    columns: ['name', 'customer_group', 'territory', 'disabled'],
    fields: [
      d('customer_name', 'Customer name', 'data', { required: true }),
      d('customer_group', 'Group', 'link', { doctype: 'Customer Group', filters: { is_group: 0 }, required: true }),
      d('territory', 'Territory', 'link', { doctype: 'Territory', filters: { is_group: 0 } }),
      d('tax_id', 'GSTIN'),
      d('disabled', 'Disabled', 'check'),
    ],
  },
  warehouse: {
    doctype: 'Warehouse',
    label: 'Warehouses',
    singular: 'warehouse',
    hint: 'Godowns and racks',
    titleField: 'warehouse_name',
    columns: ['name', 'parent_warehouse', 'is_group'],
    fields: [
      d('warehouse_name', 'Warehouse name', 'data', { required: true }),
      d('parent_warehouse', 'Parent', 'link', { doctype: 'Warehouse', filters: { is_group: 1 } }),
      d('company', 'Company', 'link', { doctype: 'Company', required: true }),
      d('is_group', 'Is a group', 'check'),
    ],
  },
  territory: {
    doctype: 'Territory',
    label: 'Areas & routes',
    singular: 'area',
    hint: 'Sales territory and delivery route',
    titleField: 'territory_name',
    columns: ['name', 'parent_territory', 'is_group'],
    fields: [
      d('territory_name', 'Area name', 'data', { required: true }),
      d('parent_territory', 'Parent area', 'link', { doctype: 'Territory', filters: { is_group: 1 } }),
      d('is_group', 'Is a group', 'check'),
    ],
  },
  'price-list': {
    doctype: 'Price List',
    label: 'Price lists',
    singular: 'price list',
    hint: 'Separate selling and buying lists',
    titleField: 'price_list_name',
    columns: ['name', 'currency', 'selling', 'buying', 'enabled'],
    fields: [
      d('price_list_name', 'List name', 'data', { required: true }),
      d('currency', 'Currency', 'link', { doctype: 'Currency', required: true, default: 'INR' }),
      d('selling', 'Used for selling', 'check'),
      d('buying', 'Used for buying', 'check'),
      d('enabled', 'Enabled', 'check', { default: 1 }),
    ],
  },
  'item-price': {
    doctype: 'Item Price',
    label: 'Party special rates',
    singular: 'rate',
    hint: 'A rate for one item on one price list',
    titleField: 'item_code',
    columns: ['name', 'item_code', 'price_list', 'price_list_rate'],
    fields: [
      d('item_code', 'Item', 'link', { doctype: 'Item', required: true, description: 'item_name' }),
      d('price_list', 'Price list', 'link', { doctype: 'Price List', required: true }),
      d('price_list_rate', 'Rate', 'currency', { required: true }),
      d('valid_from', 'Valid from', 'date'),
      d('valid_upto', 'Valid until', 'date'),
    ],
  },
  'mode-of-payment': {
    doctype: 'Mode of Payment',
    label: 'Payment modes',
    singular: 'payment mode',
    hint: 'Cash, bank, UPI, cheque',
    titleField: 'mode_of_payment',
    columns: ['name', 'type', 'enabled'],
    canDelete: false,
    fields: [
      d('mode_of_payment', 'Mode name', 'data', { required: true }),
      d('type', 'Type', 'select', { options: ['Cash', 'Bank', 'General'], default: 'Cash' }),
      d('enabled', 'Enabled', 'check', { default: 1 }),
    ],
  },
  'cost-center': {
    doctype: 'Cost Center',
    label: 'Cost centres',
    singular: 'cost centre',
    hint: 'Split costs by branch or activity',
    titleField: 'cost_center_name',
    columns: ['name', 'parent_cost_center', 'is_group'],
    fields: [
      d('cost_center_name', 'Cost centre name', 'data', { required: true }),
      d('parent_cost_center', 'Parent', 'link', { doctype: 'Cost Center', filters: { is_group: 1 } }),
      d('company', 'Company', 'link', { doctype: 'Company', required: true }),
      d('is_group', 'Is a group', 'check'),
    ],
  },
}

export const masterFor = (key) => MASTERS[key] || null
export const MASTER_KEYS = Object.keys(MASTERS)
