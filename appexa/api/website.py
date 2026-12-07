"""Public API consumed by the appexa-frontend site.

Every endpoint here is readable by Guest on purpose: it only ever returns
published website content. The one write endpoint, submit_enquiry, validates
its input and inserts with a fixed source.
"""

import re

import frappe
from frappe import _
from frappe.rate_limiter import rate_limit

PHONE_RE = re.compile(r"^[6-9]\d{9}$")
EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[a-zA-Z]{2,}$")

PURPOSES = (
	"Distributor or stockist enquiry",
	"Third-party manufacturing",
	"Product or price-list enquiry",
	"Job application",
	"Something else",
)

ORDER_BY = "display_order asc, creation asc"


def _published(doctype, fields, order_by=ORDER_BY, filters=None):
	conditions = {"published": 1}
	if filters:
		conditions.update(filters)
	return frappe.get_all(doctype, filters=conditions, fields=fields, order_by=order_by)


@frappe.whitelist(allow_guest=True)
def get_settings():
	settings = frappe.get_cached_doc("Appexa Settings")
	return {
		"company_name": settings.company_name,
		"tagline": settings.tagline,
		"cin": settings.cin,
		"iso_certification": settings.iso_certification,
		"address": settings.address,
		"city": settings.city,
		"state": settings.state,
		"pincode": settings.pincode,
		"phone": settings.phone,
		"whatsapp_number": settings.whatsapp_number,
		"email": settings.email,
		"business_hours": settings.business_hours,
		"facebook_url": settings.facebook_url,
		"instagram_url": settings.instagram_url,
		"linkedin_url": settings.linkedin_url,
	}


@frappe.whitelist(allow_guest=True)
def get_categories():
	"""Categories that have at least one published product, so retired ranges drop out."""
	in_use = set(frappe.get_all("Product", filters={"published": 1}, pluck="category"))
	categories = frappe.get_all(
		"Product Category",
		fields=["name", "category_name", "slug", "description"],
		order_by=ORDER_BY,
	)
	return [c for c in categories if c.name in in_use]


@frappe.whitelist(allow_guest=True)
def get_products(category=None):
	filters = {"category": category} if category else None
	return _published(
		"Product",
		["name", "brand", "category", "composition", "dosage_form", "pack_size", "mrp", "tag", "image"],
		filters=filters,
	)


@frappe.whitelist(allow_guest=True)
def get_team():
	"""Published members grouped by department.

	A member is listed even if its department record is missing or unpublished
	in the roster; it is then grouped under the department name it carries,
	rather than dropping off the page.
	"""
	departments = frappe.get_all("Appexa Department", fields=["name", "department_name"], order_by=ORDER_BY)
	members = _published(
		"Team Member",
		["name", "member_name", "designation", "department", "location", "photo"],
	)

	labels = {d.name: d.department_name for d in departments}
	order = [d.name for d in departments]
	for member in members:
		if member.department not in labels:
			labels[member.department] = member.department or "Team"
			order.append(member.department)

	grouped = []
	for key in dict.fromkeys(order):
		people = [m for m in members if m.department == key]
		if people:
			grouped.append({"department": labels[key], "members": people})
	return grouped


@frappe.whitelist(allow_guest=True)
def get_jobs():
	jobs = _published(
		"Job Opening",
		["name", "job_title", "location", "experience", "employment_type", "about"],
	)
	for job in jobs:
		job["duties"] = frappe.get_all(
			"Job Duty",
			filters={"parent": job["name"], "parenttype": "Job Opening"},
			fields=["duty"],
			order_by="idx asc",
			pluck="duty",
		)
		job["requirements"] = frappe.get_all(
			"Job Requirement",
			filters={"parent": job["name"], "parenttype": "Job Opening"},
			fields=["requirement"],
			order_by="idx asc",
			pluck="requirement",
		)
	return jobs


@frappe.whitelist(allow_guest=True)
def get_slides():
	return _published(
		"Hero Slide",
		[
			"name",
			"title",
			"slide_text",
			"image",
			"primary_cta_label",
			"primary_cta_link",
			"secondary_cta_label",
			"secondary_cta_link",
		],
	)


@frappe.whitelist(allow_guest=True)
def get_testimonials():
	return _published("Testimonial", ["name", "author", "author_role", "quote"])


@frappe.whitelist(allow_guest=True)
def get_faqs():
	return _published("FAQ Item", ["name", "question", "answer"])


@frappe.whitelist(allow_guest=True)
def get_whatsapp_topics():
	return _published("WhatsApp Topic", ["name", "topic_label", "message_template"])


TOKEN_RE = re.compile(r"\{(products|categories|city|phone)\}")


def _fill(value, tokens):
	"""Swap {products}, {city}… in editable copy for live figures."""
	if not isinstance(value, str):
		return value
	return TOKEN_RE.sub(lambda m: str(tokens[m.group(1)]), value)


def _fill_rows(rows, tokens):
	return [{k: _fill(v, tokens) for k, v in row.items()} for row in rows]


@frappe.whitelist(allow_guest=True)
def get_website_content():
	"""The copy and images for each section of the site."""
	doc = frappe.get_cached_doc("Website Content")
	skip = {"name", "owner", "creation", "modified", "modified_by", "docstatus", "idx", "doctype"}
	return {k: v for k, v in doc.as_dict().items() if k not in skip and not isinstance(v, list)}


SECTION_LISTS = {
	"value_points": ("Value Point", ["title", "text"]),
	"steps": ("Process Step", ["title", "text"]),
	"institutions": ("Institution", ["title", "text"]),
	"perks": ("Career Perk", ["title", "text"]),
	"highlights": ("Plant Highlight", ["text"]),
	"regions": ("Supply Region", ["region_name", "kind"]),
	"partners": ("Partner Type", ["title", "text", "tag", "colour", "icon"]),
	"proof_items": ("Proof Item", ["label", "value"]),
	"trust_items": ("Trust Item", ["value", "count_from", "label"]),
	"service_links": ("Service Link", ["label", "link"]),
	"articles": ("Article", ["tag", "title", "summary", "meta"]),
	"certificates": (
		"Certificate",
		["name", "certificate_name", "scope", "issuer", "certificate_no", "valid_until", "image"],
	),
}


@frappe.whitelist(allow_guest=True)
def get_home():
	"""Everything the site needs, in one request."""
	settings = get_settings()
	products = get_products()
	categories = get_categories()
	tokens = {
		"products": len(products),
		"categories": len(categories),
		"city": settings.get("city") or "",
		"phone": re.sub(r"^\+?91\s*", "", settings.get("phone") or ""),
	}

	faqs = get_faqs()
	for faq in faqs:
		faq["answer"] = _fill(faq["answer"], tokens)

	home = {
		"settings": settings,
		"content": {k: _fill(v, tokens) for k, v in get_website_content().items()},
		"slides": get_slides(),
		"categories": categories,
		"products": products,
		"team": get_team(),
		"jobs": get_jobs(),
		"testimonials": get_testimonials(),
		"faqs": faqs,
		"whatsapp_topics": get_whatsapp_topics(),
	}
	for key, (doctype, fields) in SECTION_LISTS.items():
		home[key] = _fill_rows(_published(doctype, fields), tokens)
	return home


@frappe.whitelist(allow_guest=True)
def submit_enquiry(
	purpose,
	full_name,
	phone,
	email,
	city=None,
	company=None,
	product_interest=None,
	position=None,
	experience=None,
	resume_link=None,
	message=None,
	consent=0,
):
	if purpose not in PURPOSES:
		frappe.throw(_("Please choose a valid purpose."))
	if not (full_name or "").strip():
		frappe.throw(_("Please enter your name."))

	phone = re.sub(r"\D", "", phone or "")[-10:]
	if not PHONE_RE.match(phone):
		frappe.throw(_("Enter a valid 10-digit mobile number."))
	if not EMAIL_RE.match((email or "").strip()):
		frappe.throw(_("Enter a valid email address."))

	enquiry = frappe.get_doc(
		{
			"doctype": "Enquiry",
			"purpose": purpose,
			"status": "New",
			"full_name": full_name.strip()[:140],
			"phone": phone,
			"email": email.strip(),
			"city": city,
			"company": company,
			"product_interest": product_interest,
			"position": position,
			"experience": experience,
			"resume_link": resume_link,
			"message": message,
			"consent": 1 if str(consent) in ("1", "true", "True", "on") else 0,
			"source": "Website",
		}
	)
	enquiry.insert(ignore_permissions=True)
	frappe.db.commit()
	return {"name": enquiry.name, "message": _("Thank you. We will get back to you shortly.")}


LEAD_PURPOSES = {
	"Distributorship / PCD franchise": "Distributor or stockist enquiry",
	"Third-party manufacturing": "Third-party manufacturing",
	"Bulk order": "Product or price-list enquiry",
	"Rate list only": "Product or price-list enquiry",
}


@frappe.whitelist(allow_guest=True)
@rate_limit(limit=10, seconds=60 * 10)
def submit_lead(full_name, phone, company=None, city=None, requirement=None, message=None):
	"""The short enquiry boxes (banner, rate list, footer): no email asked for.

	The site opens WhatsApp as well, but recording the lead here means it is not
	lost if the visitor never presses send.
	"""
	if not (full_name or "").strip():
		frappe.throw(_("Please enter your name."))
	phone = re.sub(r"\D", "", phone or "")[-10:]
	if not PHONE_RE.match(phone):
		frappe.throw(_("Enter a valid 10-digit mobile number."))

	enquiry = frappe.get_doc(
		{
			"doctype": "Enquiry",
			"purpose": LEAD_PURPOSES.get(requirement, "Something else"),
			"status": "New",
			"full_name": full_name.strip()[:140],
			"phone": phone,
			"city": (city or "")[:140],
			"company": (company or "")[:140],
			"message": (message or requirement or "")[:1000],
			"source": "Website",
		}
	)
	enquiry.insert(ignore_permissions=True)
	frappe.db.commit()
	return {"name": enquiry.name}
