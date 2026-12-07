"""Load the website's content on a site that already has the app installed.

seed_all only runs at install, so a site that was installed before the design
was backend-driven (production, for one) would deploy the new code and show
empty sections. Only the copy and the lists under it are loaded: the products,
FAQs and testimonials an existing site already has stay exactly as they are.
Patches run once per site, and the seed only fills what is missing, so edits
already made in the desk are left alone.
"""

from appexa.setup.seed_design import seed_content


def execute():
	seed_content()
