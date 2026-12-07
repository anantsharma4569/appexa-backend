"""Serves the Appexa ERP single-page app at /erp.

Access is gated on the Appexa Accountant role, and the gate is here on the
server rather than only in the app: a check the browser performs is a
convenience, not a boundary.
"""

import json
import os

import frappe

from appexa.setup.roles import ERP_ROLE

no_cache = 1

BUILD_DIR = "public/erp"
ASSET_BASE = "/assets/appexa/erp"


def _manifest_paths():
	manifest_path = os.path.join(frappe.get_app_path("appexa"), BUILD_DIR, ".vite", "manifest.json")
	if not os.path.exists(manifest_path):
		return [], []

	with open(manifest_path) as handle:
		manifest = json.load(handle)

	entry = next((chunk for chunk in manifest.values() if chunk.get("isEntry")), None)
	if not entry:
		return [], []

	js = [f"{ASSET_BASE}/{entry['file']}"]
	css = [f"{ASSET_BASE}/{path}" for path in entry.get("css", [])]
	return js, css


def _access_for(user):
	"""guest → sign in · denied → signed in without the role · ok → allowed."""
	if user == "Guest":
		return "guest"
	if user == "Administrator" or ERP_ROLE in frappe.get_roles(user):
		return "ok"
	return "denied"


def get_context(context):
	# The shell is served to everyone so the app can show its own sign-in and
	# its own refusal page. Nothing sensitive is in it, and every piece of data
	# behind it goes through Frappe's permission checks regardless.
	context.frontend_js, context.frontend_css = _manifest_paths()
	context.csrf_token = frappe.sessions.get_csrf_token()

	user = frappe.session.user
	context.access = _access_for(user)
	context.session_user = "" if context.access == "guest" else user
	context.no_breadcrumbs = True
	return context
