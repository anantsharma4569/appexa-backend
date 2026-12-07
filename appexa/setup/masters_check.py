"""Which masters a pharma distributor needs, and whether the accountant role
can create, update and delete each one. Run on the local bench only."""

import frappe

ROLE_BUNDLE = None  # filled at runtime from the user's roles

CANDIDATES = [
	# (doctype, why it is needed)
	("Item", "Every medicine sold or bought"),
	("Item Group", "Dosage families: tablets, capsules, syrups..."),
	("Brand", "Manufacturer or marketing company"),
	("UOM", "Vial, Strip, Box, Bottle"),
	("UOM Conversion Factor", "1 Box = 10 Strip"),
	("Customer", "Hospitals, distributors, retailers"),
	("Customer Group", "Hospital / distributor / retail"),
	("Supplier", "Manufacturers and C&F agents"),
	("Supplier Group", "Local / interstate"),
	("Territory", "Area and route"),
	("Warehouse", "Godown and racks"),
	("Batch", "Batch number with expiry"),
	("Price List", "Selling and buying lists"),
	("Item Price", "Party special rates"),
	("Pricing Rule", "Company discount schemes"),
	("Sales Taxes and Charges Template", "Sale types (GST)"),
	("Purchase Taxes and Charges Template", "Purchase GST"),
	("Mode of Payment", "Cash, bank, UPI, cheque"),
	("Account", "Chart of accounts"),
	("Cost Center", "Cost centres"),
	("Fiscal Year", "Financial year"),
	("Company", "The company itself"),
]


def check(user="accountant@appexa.test"):
	roles = set(frappe.get_roles(user))
	print(f"{'doctype':<36}{'exists':<8}{'rows':<7}{'create':<8}{'write':<8}{'delete':<8}needed for")
	print("-" * 118)

	totals = {"ok": 0, "partial": 0, "blocked": 0, "missing": 0}

	for doctype, why in CANDIDATES:
		if not frappe.db.exists("DocType", doctype):
			print(f"{doctype:<36}{'NO':<8}")
			totals["missing"] += 1
			continue

		rows = frappe.db.count(doctype)
		perms = frappe.get_all(
			"DocPerm",
			filters={"parent": doctype},
			fields=["role", "`create`", "`write`", "`delete`"],
		)
		can = {"create": False, "write": False, "delete": False}
		for p in perms:
			if p.role in roles:
				for key in can:
					if p.get(key):
						can[key] = True

		mark = lambda v: "yes" if v else "NO"
		print(
			f"{doctype:<36}{'yes':<8}{rows:<7}"
			f"{mark(can['create']):<8}{mark(can['write']):<8}{mark(can['delete']):<8}{why}"
		)

		if all(can.values()):
			totals["ok"] += 1
		elif any(can.values()):
			totals["partial"] += 1
		else:
			totals["blocked"] += 1

	print()
	print("full CRUD   :", totals["ok"])
	print("partial     :", totals["partial"])
	print("no access   :", totals["blocked"])
	print("not on site :", totals["missing"])
	print("total masters considered:", len(CANDIDATES))
