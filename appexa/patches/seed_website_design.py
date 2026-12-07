"""Load the website's content on a site that already has the app installed.

seed_all only runs at install, so a site that was installed before the design
was backend-driven (production, for one) would deploy the new code and show
empty sections. Patches run once per site, which also stops a product you later
delete from coming back on every migrate. seed_design only fills what is
missing, so edits already made in the desk are left alone.
"""

from appexa.setup.seed_design import seed_design


def execute():
	seed_design()
