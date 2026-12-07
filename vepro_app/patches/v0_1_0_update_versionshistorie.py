import frappe

ENTRY = (
	'<p data-version="0.1.0"><strong>0.1.0 · 2026-12-04</strong> · V-290 '
	"speichert beim Buchen ein ZUGFeRD-PDF und wählt es im E-Mail-Dialog vor. "
	"Dies gilt auch für automatisch wiederholte Rechnungen.</p>"
)


def execute():
	if not frappe.db.exists("Help Article", "Versionshistorie"):
		return

	article = frappe.get_doc("Help Article", "Versionshistorie")
	if 'data-version="0.1.0"' not in (article.content or ""):
		article.content = ENTRY + (article.content or "")
		article.save(ignore_permissions=True)
