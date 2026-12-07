"""Seed the content behind the website design: the injectables catalogue, the
copy for each home-page section, and the repeated items under them.

seed_content fills the copy and lists on a site that already has its own
products, FAQs and testimonials (that is what the migrate patch runs);
seed_design adds the catalogue and the design's FAQs for a fresh install.

Everything here is editable from the desk afterwards, so this only fills what
is missing: a field you have edited is never overwritten, and a list that
already has records is left alone.

The catalogue (setup/data/catalogue.json) was transcribed from the company
catalogue PDF; the MRP column was read off a scanned page, so check each price
against the original before going live. Certificates and articles are seeded
unpublished because they are placeholders until real scans and text exist.
"""

import json
import os
import re

import frappe

IMAGE_BASE = "/assets/appexa/images"

PRESENTATIONS = [
	("Prefilled syringes", re.compile(r"syringe")),
	("Infusions", re.compile(r"infusion|glass bottle")),
	("Ampoules", re.compile(r"amp")),
	("Dry powder vials", re.compile(r"wfi|lyophil|tubular|s\.chloride")),
]


def presentation_of(pack, composition):
	"""Presentation is read off the packing text, as the design does."""
	text = f"{pack} {composition}".lower()
	for label, pattern in PRESENTATIONS:
		if pattern.search(text):
			return label
	return "Liquid vials"


COPY = {
	"banner_image": f"{IMAGE_BASE}/banner-line.webp",
	"banner_eyebrow": "PCD Pharma Franchise · Monopoly rights",
	"banner_heading": "Critical care injectables for your district.",
	"banner_text": (
		"Appexa Pharmaceuticals supplies {products} injectable formulations — cardiac, emergency, "
		"anaesthesia and anti-infective — to PCD franchise partners, distributors and stockists from "
		"{city}, Uttar Pradesh."
	),
	"banner_primary_label": "Enquire on WhatsApp",
	"banner_secondary_label": "See the injectable range",
	"lead_title": "Submit for product enquiry / rate list",
	"lead_subtitle": "We reply on WhatsApp, usually within the hour.",
	"lead_requirements": "Distributorship / PCD franchise\nThird-party manufacturing\nBulk order\nRate list only",
	"value_heading": "Why distributors take the Appexa line",
	"value_text": "A PCD franchise built on a wide critical care range, protected territory and supply you can plan around.",
	"browse_heading": "Browse by presentation",
	"browse_text": "Every formulation in the range is an injectable. Pick the presentation your market moves most.",
	"rate_heading": "Download the full product list",
	"rate_text": (
		"All {products} formulations with composition, packing and MRP. Tell us who you are and we will "
		"send the current PDF on WhatsApp straight away."
	),
	"strip_heading": "From the catalogue",
	"strip_text": "Packs photographed from our own product catalogue. Ask for the current price list of any range.",
	"steps_heading": "How a batch is made",
	"steps_text": (
		"Every consignment that leaves {city} has passed the same five stages, each documented and "
		"signed off before the next begins."
	),
	"reach_eyebrow": "SUPPLY NETWORK",
	"reach_heading": "Where we supply",
	"reach_text": (
		"Stock moves out of {city} to distributors across India, and we take export enquiries from "
		"overseas buyers and importers."
	),
	"domestic_heading": "Across India",
	"domestic_text": (
		"Direct supply to appointed distributors, stockists, hospitals and institutional buyers, with "
		"dispatch timelines set by location and order size. Territories we are strongest in today:"
	),
	"export_heading": "International markets",
	"export_text": (
		"We welcome enquiries from importers, government tenders and private-label buyers overseas. "
		"Each shipment is prepared against the destination country’s registration and labelling "
		"requirements. Markets we are open to:"
	),
	"export_docs": (
		"Export documentation: certificate of analysis, certificate of pharmaceutical product, free-sale "
		"certificate, export invoice and packing list, plus destination-specific labelling and artwork. "
		"Share your country and product list and we will confirm what is required at your end."
	),
	"forces_heading": "Supply to armed forces hospitals",
	"forces_text": (
		"Alongside our distributor network, we supply medicines to service hospitals — from permanent "
		"tertiary-care establishments through to forward units that need packaging robust enough to travel."
	),
	"forces_note": (
		"How institutional supply works with us: we quote against tenders and rate contracts, dispatch with "
		"a certificate of analysis for every batch, and keep full batch traceability from raw material to "
		"consignment. Share the tender reference or indent and we will respond with rates, pack availability "
		"and lead times."
	),
	"plant_image": f"{IMAGE_BASE}/banner-line.webp",
	"plant_heading": "Inside the plant",
	"plant_text": "Injectable manufacturing, in-process checks and packing at our {city} facility.",
	"plant_subheading": "Explore our manufacturing facility",
	"partners_heading": "Who we supply",
	"partners_text": (
		"Six kinds of buyer move our range. Each works on different terms — tell us which one you are and "
		"we will quote accordingly."
	),
	"articles_heading": "Updates & guides",
	"articles_text": "Short explainers for distributors and franchise partners.",
	"certs_heading": "Certifications",
	"certs_text": (
		"Manufacturing runs against WHO-GMP guidelines and a quality management system certified to "
		"ISO 9001:2015."
	),
	"products_image": f"{IMAGE_BASE}/banner-vials.webp",
	"products_heading": "Product catalogue",
	"products_text": (
		"Every formulation Appexa supplies, with composition, packing and MRP. Open any product for its "
		"full specification."
	),
	"team_image": f"{IMAGE_BASE}/banner-care.webp",
	"team_heading": "The people behind Appexa",
	"team_text": (
		"A small, accountable team across production, quality, regulatory affairs, field sales and "
		"support — the names you will actually deal with."
	),
	"careers_image": f"{IMAGE_BASE}/banner-line.webp",
	"careers_heading": "Work at Appexa",
	"careers_text": (
		"A young company, so the work is broad and the decisions are close to you. Most roles sit in "
		"{city}; field roles cover western Uttar Pradesh and Uttarakhand."
	),
	"contact_heading": "Talk to us",
	"contact_text": (
		"Distributor appointments, third-party manufacturing, export, institutional supply or a job "
		"application — one form handles all of it."
	),
	"footer_image": f"{IMAGE_BASE}/banner-vials.webp",
	"footer_heading": "Open for distributor appointments",
	"footer_text": (
		"District-wise monopoly rights across Uttar Pradesh, Uttarakhand, Delhi NCR and beyond. Tell us "
		"your territory and we will send the current rate list."
	),
	"footer_primary_label": "Become a distributor",
	"footer_secondary_label": "Get the rate list",
	"footer_message": "Hello Appexa Pharmaceuticals. I would like to discuss a distributorship. My district is ____.",
}

# (doctype, key field, rows). Rows are dicts; position in the list sets display_order.
LISTS = {
	"Value Point": [
		{"title": "Monopoly rights", "text": "One partner per district. Your territory is not sold to anyone else, so your chemists stay yours."},
		{"title": "A complete range", "text": "{products} injectable formulations across {categories} therapeutic categories — you rarely need a second supplier."},
		{"title": "Promotional support", "text": "Visual aids, sample packs, MR bags and product literature to help your team sell the line."},
	],
	"Process Step": [
		{"title": "Formulation", "text": "A formulation is developed and refined against current regulatory standards, then tested for safety, efficacy and shelf stability before it is cleared for production."},
		{"title": "Raw material testing", "text": "Incoming actives and excipients are quarantined and analysed for identity, purity and potency. Nothing enters production on a supplier’s certificate alone."},
		{"title": "Manufacturing", "text": "Injectables in dry-powder vial, liquid vial, ampoule, infusion and prefilled-syringe presentations, produced to WHO-GMP guidelines under controlled hygiene with in-process checks at every stage."},
		{"title": "Batch release", "text": "The finished batch is held until quality assurance signs the release. A certificate of analysis is raised, and the batch record stays traceable from raw material to carton."},
		{"title": "Dispatch", "text": "Stock moves to distributors, private hospitals and institutional buyers with batch and expiry marked on every carton, packed for the conditions it will travel in."},
	],
	"Institution": [
		{"title": "Command Hospitals", "text": "Tertiary-care referral hospitals serving an entire command. Large, scheduled requirements across multiple therapeutic categories."},
		{"title": "Military Hospitals", "text": "Station-level hospitals treating serving personnel and dependants. Regular replenishment of routine and emergency formulations."},
		{"title": "Base Hospitals", "text": "Multi-speciality establishments supporting a wider region, including surgical and intensive-care consumption of injectables."},
		{"title": "Field Hospitals", "text": "Mobile and forward-deployed units. Supplied with rugged secondary packing, clear batch marking and the longest practical shelf life."},
	],
	"Career Perk": [
		{"title": "Training that counts", "text": "Product and compliance training from day one, including shop-floor and laboratory exposure for non-technical roles."},
		{"title": "Clear progression", "text": "Defined review cycles and internal movement between field, production and quality functions."},
		{"title": "Stable, growing base", "text": "An expanding product range and distribution network means new territories and new responsibilities regularly."},
	],
	"Plant Highlight": [
		{"text": "Vial and ampoule filling lines under controlled conditions"},
		{"text": "In-process checks at every stage, recorded against the batch"},
		{"text": "Laboratory testing of raw material, in-process and finished batches"},
		{"text": "Batch release only after quality assurance sign-off"},
		{"text": "Batch and expiry marked on every carton for traceability"},
	],
	"Supply Region": [
		*({"region_name": n, "kind": "Domestic"} for n in ("Uttar Pradesh", "Uttarakhand", "Delhi NCR", "Haryana", "Punjab", "Rajasthan", "Madhya Pradesh", "Bihar")),
		*({"region_name": n, "kind": "Export"} for n in ("Africa", "Middle East", "Southeast Asia", "South Asia", "CIS countries", "Latin America")),
	],
	"Partner Type": [
		{"title": "Distributors & stockists", "text": "District-wise monopoly rights, promotional support and a rate list you can plan margins against.", "tag": "Monopoly rights", "colour": "Teal", "icon": "Truck"},
		{"title": "Private hospitals & nursing homes", "text": "Direct supply of emergency, cardiac and anaesthesia injectables with a certificate of analysis per batch.", "tag": "Batch-wise COA", "colour": "Blue", "icon": "Hospital"},
		{"title": "Retail chemists", "text": "Fast-moving injectables through your appointed stockist, with batch and expiry marked on every carton.", "tag": "Through stockists", "colour": "Cyan", "icon": "Store"},
		{"title": "Armed forces hospitals", "text": "Command, Military, Base and Field Hospitals — quoted against tenders and rate contracts.", "tag": "Tender supply", "colour": "Violet", "icon": "Shield"},
		{"title": "Third-party & private-label brands", "text": "Your brand name on our formulations, with packaging artwork and regulatory documentation handled.", "tag": "Contract manufacturing", "colour": "Green", "icon": "Tag"},
		{"title": "Institutional & tender buyers", "text": "Government and institutional orders with full batch traceability from raw material to consignment.", "tag": "Full traceability", "colour": "Amber", "icon": "Document"},
	],
	"Proof Item": [
		{"label": "Business model", "value": "PCD franchise"},
		{"label": "Range", "value": "Critical care injectables"},
		{"label": "Territory", "value": "District-wise monopoly"},
		{"label": "Head office", "value": "{city}, UP"},
		{"label": "Enquiries", "value": "{phone}"},
	],
	"Trust Item": [
		{"value": "ISO 9001:2015", "label": "& GMP certified manufacturing"},
		{"count_from": "Products", "label": "Formulations in the range"},
		{"count_from": "Categories", "label": "Therapeutic categories"},
		{"value": "Pan-India", "label": "Distributor & stockist supply"},
	],
	"Service Link": [
		{"label": "PCD franchise & monopoly rights", "link": "/contact"},
		{"label": "Third-party manufacturing", "link": "/contact"},
		{"label": "Institutional & tender supply", "link": "/contact"},
		{"label": "Download the rate list", "link": "/#ratelist"},
		{"label": "Plant & gallery", "link": "/#gallery"},
	],
}

# Placeholders until real scans and articles exist, so they start unpublished.
DRAFTS = {
	"Certificate": [
		{"certificate_name": "WHO-GMP", "scope": "Certificate of Good Manufacturing Practice", "issuer": "Issued by the State Licensing Authority under WHO-GMP guidelines", "certificate_no": "Certificate no. to be added", "valid_until": "—"},
		{"certificate_name": "ISO 9001:2015", "scope": "Quality Management System", "issuer": "Certified against ISO 9001:2015 for manufacture and distribution of pharmaceutical formulations", "certificate_no": "Certificate no. to be added", "valid_until": "—"},
	],
	"Article": [
		{"tag": "For distributors", "title": "How a PCD pharma franchise works", "summary": "What monopoly rights actually cover, how margins are set, and what a distributor is expected to invest in the first quarter.", "meta": "Outline — article to be written"},
		{"tag": "For partners", "title": "Third-party manufacturing, step by step", "summary": "From sharing a composition to receiving finished stock: documentation, batch sizes, artwork approval and realistic timelines.", "meta": "Outline — article to be written"},
		{"tag": "Product notes", "title": "Reading an injectable label", "summary": "Composition, strength, packing and batch markings — what each line on the carton means and why it matters at the counter.", "meta": "Outline — article to be written"},
	],
}

TESTIMONIALS = [
	("Rohit Verma", "Distributor, New Delhi", "Appexa has been our supplier for over three years. Product quality, delivery timing and communication are consistent — that is rare."),
	("Dr Sameer Khan", "General Physician, Uttar Pradesh", "The formulations are safe, effective and aligned with medical standards. I am confident prescribing Appexa products to my patients."),
]

FAQS = [
	("What products does Appexa Pharmaceuticals offer?", "Critical care injectables — {products} formulations across {categories} therapeutic categories, supplied as ampoules, vials, infusions and prefilled syringes. The full catalogue is on the products page."),
	("Are your products quality certified?", "Yes. Manufacturing follows WHO-GMP and GLP guidelines, and the quality management system is certified to ISO 9001:2015. Both certificates can be viewed on this page, and every batch is tested before release."),
	("Do you offer third-party contract manufacturing?", "Yes, for a range of formulations. Share your composition, pack size and volume requirement and we will revert with feasibility and costing."),
	("Can distributors and stockists work with you?", "Yes. We are actively appointing distributors, stockists and retailers. Use the enquiry form and mention your district and current portfolio."),
	("Do you supply across India, and do you export?", "Yes to both. The domestic network covers Uttar Pradesh, Uttarakhand, Delhi NCR and neighbouring states and is still expanding. For export, send your country and product list and we will confirm the registration and documentation needed for that market."),
	("Do you supply government and armed forces hospitals?", "Yes. We supply Command Hospitals, Military Hospitals, Base Hospitals and Field Hospitals, and quote against tenders and rate contracts. Every consignment carries a certificate of analysis and full batch traceability."),
	("How do I place an order?", "Call, email, or send the enquiry form. Once quantities and terms are confirmed, we issue a proforma invoice and share the delivery schedule."),
]

WHATSAPP_TOPICS = [
	("Export enquiry", "Hello Appexa Pharmaceuticals. I am an importer in ____ and would like to discuss export. Products of interest: ____, approximate quantity: ____."),
	("Institutional or tender supply", "Hello Appexa Pharmaceuticals. I am enquiring on behalf of ____ hospital. Tender or indent reference: ____. Items required: ____."),
]


def _insert(doc):
	frappe.get_doc(doc).insert(ignore_if_duplicate=True, ignore_permissions=True)


def _load_catalogue():
	path = os.path.join(os.path.dirname(__file__), "data", "catalogue.json")
	with open(path) as handle:
		return json.load(handle)


CATALOGUE = _load_catalogue()


def _fill(text):
	# Tokens such as {products} and {city} stay in the stored text; the API
	# fills them from live data on every request.
	return text


def _seed_catalogue():
	from appexa.setup import seed

	by_id = {}
	for i, category in enumerate(CATALOGUE["categories"]):
		by_id[category["id"]] = category["name"]
		_insert(
			{
				"doctype": "Product Category",
				"category_name": category["name"],
				"slug": category["id"],
				"display_order": 100 + i,
			}
		)

	for i, row in enumerate(CATALOGUE["products"]):
		doc = {
			"doctype": "Product",
			"brand": row["b"],
			"category": by_id[row["c"]],
			"composition": row["m"],
			"dosage_form": presentation_of(row["p"], row["m"]),
			"pack_size": row["p"],
			"mrp": row["r"],
			"published": 1,
			"display_order": 100 + i,
		}
		if row.get("i"):
			doc["image"] = f"{IMAGE_BASE}/{os.path.basename(row['i'])}"
		_insert(doc)

	# The earlier sample catalogue (tablets, syrups…) is superseded; hide it
	# rather than delete it, and only the rows this app itself seeded.
	sample = [row[1] for row in seed.PRODUCTS]
	for brand in sample:
		if frappe.db.exists("Product", brand):
			frappe.db.set_value("Product", brand, "published", 0)


def _seed_copy():
	content = frappe.get_doc("Website Content")
	changed = False
	for fieldname, value in COPY.items():
		if not content.get(fieldname):
			content.set(fieldname, _fill(value))
			changed = True
	if changed:
		content.save(ignore_permissions=True)


def _seed_lists():
	for doctype, rows in LISTS.items():
		if frappe.db.count(doctype):
			continue
		for i, row in enumerate(rows):
			row = {k: (_fill(v) if isinstance(v, str) else v) for k, v in row.items()}
			_insert({"doctype": doctype, **row, "published": 1, "display_order": i})

	for doctype, rows in DRAFTS.items():
		if frappe.db.count(doctype):
			continue
		for i, row in enumerate(rows):
			_insert({"doctype": doctype, **row, "published": 0, "display_order": i})


def _seed_voice():
	from appexa.setup import seed

	for i, (author, role, quote) in enumerate(TESTIMONIALS):
		if not frappe.db.exists("Testimonial", {"author": author}):
			_insert({"doctype": "Testimonial", "author": author, "author_role": role, "quote": quote, "published": 1, "display_order": i})
	keep = {author for author, _, _ in TESTIMONIALS}
	for author, _, _ in seed.TESTIMONIALS:
		if author not in keep:
			frappe.db.set_value("Testimonial", {"author": author}, "published", 0)

	for i, (question, answer) in enumerate(FAQS):
		if not frappe.db.exists("FAQ Item", {"question": question}):
			_insert({"doctype": "FAQ Item", "question": question, "answer": _fill(answer), "published": 1, "display_order": i})
		else:
			frappe.db.set_value("FAQ Item", {"question": question}, "display_order", i)
	keep = {q for q, _ in FAQS}
	for question, _ in seed.FAQS:
		if question not in keep:
			frappe.db.set_value("FAQ Item", {"question": question}, "published", 0)

	for i, (label, message) in enumerate(WHATSAPP_TOPICS):
		if not frappe.db.exists("WhatsApp Topic", label):
			_insert({"doctype": "WhatsApp Topic", "topic_label": label, "message_template": message, "published": 1, "display_order": 50 + i})


def seed_content():
	"""The section copy and the lists under it — nothing about products, FAQs or
	testimonials, which an existing site already has its own of."""
	_seed_copy()
	_seed_lists()
	frappe.db.commit()


def seed_design():
	"""Everything, for a fresh site: the injectables catalogue and design FAQs too."""
	_seed_catalogue()
	seed_content()
	_seed_voice()
	frappe.db.commit()
