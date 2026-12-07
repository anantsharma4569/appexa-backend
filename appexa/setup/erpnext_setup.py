"""Run ERPNext's setup for the local bench: country fixtures, company, defaults.

The earlier install-app was cut short by a redis failure, so the doctypes
exist but none of ERPNext's base records do. setup_complete is ERPNext's own
documented programmatic entry point for exactly this.
Local development only.
"""

import frappe
from erpnext.setup.setup_wizard.setup_wizard import setup_complete

ARGS = {
	"country": "India",
	"currency": "INR",
	"timezone": "Asia/Kolkata",
	"language": "en",
	"company_name": "Appexa Pharmaceuticals",
	"company_abbr": "AP",
	"chart_of_accounts": "Standard",
	"fy_start_date": "2026-04-01",
	"fy_end_date": "2027-03-31",
	"bank_account": "Bank Account",
	"module_accounting": 1,
	"module_stock": 1,
}


def run():
	# install_company reads its args as attributes, not keys.
	setup_complete(frappe._dict(ARGS))
	frappe.db.commit()
	for doctype in (
		"Company",
		"Fiscal Year",
		"Warehouse Type",
		"Warehouse",
		"Item Group",
		"Customer Group",
		"Territory",
		"UOM",
		"Mode of Payment",
	):
		print(f"{doctype:<18} {frappe.db.count(doctype)}")
