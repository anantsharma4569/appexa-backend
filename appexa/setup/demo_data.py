"""Create a little real ERPNext data locally, so the ERP screens can be checked
against records rather than empty tables. Local bench only — never production."""

import frappe
from frappe.utils import add_days, nowdate


def make():
	if not frappe.db.exists("Company", {"company_name": "Appexa Pharmaceuticals"}):
		frappe.get_doc(
			{
				"doctype": "Company",
				"company_name": "Appexa Pharmaceuticals",
				"abbr": "AP",
				"default_currency": "INR",
				"country": "India",
			}
		).insert()
		print("company created")
	company = frappe.db.get_value("Company", {"company_name": "Appexa Pharmaceuticals"}, "name")

	# Customer Group and Territory are trees; only leaf nodes may be selected.
	group = frappe.db.get_value("Customer Group", {"is_group": 0}, "name")
	territory = frappe.db.get_value("Territory", {"is_group": 0}, "name")

	for name in ("Military Hospital, Roorkee", "Command Hospital, Lucknow"):
		if not frappe.db.exists("Customer", name):
			frappe.get_doc(
				{
					"doctype": "Customer",
					"customer_name": name,
					"customer_group": group,
					"territory": territory,
				}
			).insert()
	print("customers:", frappe.db.count("Customer"))

	# Batch tracking is off by default in v16 and pharma needs it on. Item
	# validation reads this single by field name, so set and clear that cache.
	if not frappe.get_single_value("Stock Settings", "enable_serial_and_batch_no_for_item"):
		settings = frappe.get_single("Stock Settings")
		settings.enable_serial_and_batch_no_for_item = 1
		settings.save()
		frappe.db.commit()
		frappe.clear_document_cache("Stock Settings", "Stock Settings")
		print("batch tracking enabled")

	items = [
		("APX-CEF-1G", "Ceftriaxone 1 g Inj", 210.0),
		("APX-PAN-40", "Pantoprazole 40 mg Tab", 48.5),
		("APX-MOL-650", "Paracetamol 650 mg Tab", 22.0),
	]
	item_group = frappe.db.get_value("Item Group", {"is_group": 0}, "name")
	for code, label, rate in items:
		if not frappe.db.exists("Item", code):
			frappe.get_doc(
				{
					"doctype": "Item",
					"item_code": code,
					"item_name": label,
					"item_group": item_group,
					"stock_uom": "Nos",
					"is_stock_item": 1,
					"has_batch_no": 1,
					"create_new_batch": 1,
					"standard_rate": rate,
				}
			).insert()
	print("items:", frappe.db.count("Item"))

	# Batches, including some expiring inside the dashboard's 90-day window.
	for code, days in (("APX-CEF-1G", 45), ("APX-PAN-40", 80), ("APX-MOL-650", 400)):
		batch_id = f"B-{code}-01"
		if not frappe.db.exists("Batch", batch_id):
			frappe.get_doc(
				{
					"doctype": "Batch",
					"batch_id": batch_id,
					"item": code,
					"expiry_date": add_days(nowdate(), days),
				}
			).insert()
	print("batches:", frappe.db.count("Batch"))

	if not frappe.db.count("Sales Invoice"):
		invoice = frappe.get_doc(
			{
				"doctype": "Sales Invoice",
				"company": company,
				"customer": "Military Hospital, Roorkee",
				"posting_date": nowdate(),
				"due_date": add_days(nowdate(), 30),
				"update_stock": 0,
				"items": [
					{"item_code": "APX-CEF-1G", "qty": 50, "rate": 210.0},
					{"item_code": "APX-PAN-40", "qty": 200, "rate": 48.5},
				],
			}
		)
		invoice.insert()
		print("sales invoice:", invoice.name, invoice.grand_total)

	frappe.db.commit()
	print("done")
