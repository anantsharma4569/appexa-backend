"""The Appexa Accountant role: who is allowed into the ERP.

The role itself is only the gate — it carries no permissions of its own. The
records live in ERPNext doctypes, so the matching ERPNext roles are bundled
beside it in a Role Profile. That keeps permission rules where Frappe and
ERPNext maintain them, instead of a hand-written set that drifts out of date.
"""

import frappe

ERP_ROLE = "Appexa Accountant"

# What an accountant needs to work: invoices and payments, the stock and items
# behind them, and the customers and suppliers they are raised against.
BUNDLED_ROLES = [
	ERP_ROLE,
	"Accounts User",
	"Accounts Manager",
	"Sales User",
	"Purchase User",
	"Stock User",
	# Item Manager carries Batch; Sales Master Manager carries Item Price, which
	# the billing screen reads to fill in a rate; Stock Manager carries Stock
	# Reconciliation, behind the stock adjustment screen.
	"Item Manager",
	"Sales Master Manager",
	"Stock Manager",
	# Purchase Master Manager carries Supplier, which a distributor has to be
	# able to add without an administrator stepping in.
	"Purchase Master Manager",
]


def create_role():
	if not frappe.db.exists("Role", ERP_ROLE):
		frappe.get_doc(
			{
				"doctype": "Role",
				"role_name": ERP_ROLE,
				"desk_access": 1,
				"is_custom": 1,
			}
		).insert(ignore_permissions=True)
		print(f"role created: {ERP_ROLE}")
	else:
		print(f"role exists: {ERP_ROLE}")


def create_role_profile():
	"""One profile so a new accountant is a single field, not seven tick boxes."""
	available = [r for r in BUNDLED_ROLES if frappe.db.exists("Role", r)]
	missing = sorted(set(BUNDLED_ROLES) - set(available))
	if missing:
		print(f"note: roles not on this site, skipped: {', '.join(missing)}")

	if frappe.db.exists("Role Profile", ERP_ROLE):
		profile = frappe.get_doc("Role Profile", ERP_ROLE)
		profile.set("roles", [])
	else:
		profile = frappe.get_doc({"doctype": "Role Profile", "role_profile": ERP_ROLE})

	for role in available:
		profile.append("roles", {"role": role})
	profile.save(ignore_permissions=True)
	print(f"role profile ready with {len(available)} roles")


def setup():
	create_role()
	create_role_profile()
	frappe.db.commit()


def create_accountant(email, first_name, last_name="", send_welcome=False):
	"""Create (or top up) an ERP user. Called from bench execute with kwargs."""
	if frappe.db.exists("User", email):
		user = frappe.get_doc("User", email)
		print(f"user exists: {email}")
	else:
		user = frappe.get_doc(
			{
				"doctype": "User",
				"email": email,
				"first_name": first_name,
				"last_name": last_name,
				"user_type": "System User",
				"send_welcome_email": 1 if send_welcome else 0,
			}
		)
		user.flags.ignore_permissions = True
		user.insert(ignore_permissions=True)
		print(f"user created: {email}")

	existing = {r.role for r in user.get("roles", [])}
	for role in BUNDLED_ROLES:
		if role not in existing and frappe.db.exists("Role", role):
			user.append("roles", {"role": role})

	# v16 replaced the single role_profile_name field with a child table.
	if user.meta.has_field("role_profiles"):
		if not any(r.role_profile == ERP_ROLE for r in user.get("role_profiles", [])):
			user.append("role_profiles", {"role_profile": ERP_ROLE})
	else:
		user.role_profile_name = ERP_ROLE

	user.save(ignore_permissions=True)
	frappe.db.commit()

	print(f"roles now: {', '.join(sorted(r.role for r in user.get('roles', [])))}")
	return user.name
