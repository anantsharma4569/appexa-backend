"""Give the roster its own doctype so it stops colliding with ERPNext's Department.

Appexa first shipped a doctype called Department. ERPNext has one too, so on a
site with both installed the two fought over a single table: Appexa's schema
replaced ERPNext's, and ERPNext's per-company rows ("Accounts - A") landed in
the roster, which then could not keep department_name unique.

This moves the roster to "Appexa Department" and puts ERPNext's Department back
the way ERPNext defines it. Runs before the model sync, which is what would
otherwise trip over the duplicate names.
"""

import frappe

from appexa.setup.seed import DEPARTMENTS


def execute():
	if frappe.db.get_value("DocType", "Department", "module") != "Appexa":
		return  # a fresh site, or already split

	frappe.reload_doc("appexa", "doctype", "appexa_department")

	roster = set(DEPARTMENTS)
	roster.update(frappe.get_all("Team Member", pluck="department"))
	# ERPNext's own rows always carry a company; the roster's never did.
	only_roster = "and ifnull(company, '') = ''" if frappe.db.has_column("Department", "company") else ""
	rows = frappe.db.sql(
		f"""select name, department_name, display_order from `tabDepartment`
		where name in %(names)s {only_roster}""",
		{"names": tuple(roster) or ("",)},
		as_dict=True,
	)
	for row in rows:
		if not frappe.db.exists("Appexa Department", row.name):
			frappe.get_doc(
				{
					"doctype": "Appexa Department",
					"department_name": row.department_name or row.name,
					"display_order": row.display_order or 0,
				}
			).insert(ignore_permissions=True)

	if "erpnext" in frappe.get_installed_apps():
		frappe.db.delete("Department", {"name": ("in", [row.name for row in rows])})
		frappe.reload_doc("setup", "doctype", "department", force=True)
	else:
		frappe.delete_doc("DocType", "Department", force=True, ignore_missing=True)
