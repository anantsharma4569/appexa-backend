"""Pharma fields ERPNext's Item does not carry.

ERPNext covers the general ones — name, code, group, unit, batch and expiry —
but not composition, drug schedule, or the MRP/PTR/PTS ladder a distributor
prices on. Those go on as Custom Fields rather than a forked doctype, so
ERPNext upgrades stay routine.

The custom_ prefix is Frappe's convention for app-added fields and keeps them
clear of anything ERPNext may add later under the same name.
"""

import frappe
from frappe.custom.doctype.custom_field.custom_field import create_custom_fields

CUSTOM_FIELDS = {
	"Item": [
		{
			"fieldname": "custom_pharma_section",
			"label": "Pharma",
			"fieldtype": "Section Break",
			"insert_after": "item_group",
		},
		{
			"fieldname": "custom_composition",
			"label": "Salt / composition",
			"fieldtype": "Small Text",
			"insert_after": "custom_pharma_section",
			"description": "Generic name, e.g. Ceftriaxone sodium 1 g. Links substitutes.",
		},
		{
			"fieldname": "custom_schedule",
			"label": "Drug schedule",
			"fieldtype": "Select",
			"options": "None\nH\nH1\nX",
			"default": "None",
			"insert_after": "custom_composition",
			"description": "Schedule H and H1 require a prescription register.",
		},
		{
			"fieldname": "custom_pack",
			"label": "Packing",
			"fieldtype": "Data",
			"insert_after": "custom_schedule",
			"description": "e.g. 1 Vial, 10 x 10 Alu-Alu",
		},
		{
			"fieldname": "custom_rack",
			"label": "Rack",
			"fieldtype": "Data",
			"insert_after": "custom_pack",
		},
		{
			"fieldname": "custom_cold_chain",
			"label": "Cold chain item",
			"fieldtype": "Check",
			"insert_after": "custom_rack",
			"description": "Store at 2-8 C; printed on the invoice.",
		},
		{
			"fieldname": "custom_pricing_section",
			"label": "Pricing",
			"fieldtype": "Section Break",
			"insert_after": "custom_cold_chain",
		},
		{
			"fieldname": "custom_mrp",
			"label": "MRP",
			"fieldtype": "Currency",
			"insert_after": "custom_pricing_section",
		},
		{
			"fieldname": "custom_ptr",
			"label": "PTR",
			"fieldtype": "Currency",
			"insert_after": "custom_mrp",
			"description": "Price to retailer",
		},
		{
			"fieldname": "custom_pts",
			"label": "PTS",
			"fieldtype": "Currency",
			"insert_after": "custom_ptr",
			"description": "Price to stockist",
		},
		{
			"fieldname": "custom_min_sale_rate",
			"label": "Minimum sale rate",
			"fieldtype": "Currency",
			"insert_after": "custom_pts",
			"description": "Billing warns below this.",
		},
		{
			"fieldname": "custom_block_short_expiry_days",
			"label": "Block short expiry (days)",
			"fieldtype": "Int",
			"insert_after": "custom_min_sale_rate",
			"description": "Refuse to bill a batch expiring within this many days. 0 disables it.",
		},
	]
}


def setup():
	create_custom_fields(CUSTOM_FIELDS, ignore_validate=True)
	frappe.db.commit()
	added = frappe.get_all(
		"Custom Field", filters={"dt": "Item", "fieldname": ["like", "custom_%"]}, pluck="fieldname"
	)
	print(f"Item custom fields present: {len(added)}")
	for name in sorted(added):
		print("  ", name)
