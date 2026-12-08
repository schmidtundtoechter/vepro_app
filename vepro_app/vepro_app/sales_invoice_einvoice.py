from io import BytesIO

import frappe
from frappe import _
from frappe.utils.print_format import print_language
from lxml import etree
from pypdf import PdfReader
from pypdf.errors import PyPdfError

from vepro_app.vepro_app.print_options_cache import cache_print_options

INVOICE_TYPE = "Sales Invoice"
FILE_FIELD = "custom_vepro_zugferd_file"
PDF_DOWNLOAD = "frappe.utils.print_format.download_pdf"


def has_invoice_xml(pdf, invoice_name):
	"""Check the embedded invoice even when the PDF renderer silently fell back."""
	try:
		reader = PdfReader(BytesIO(pdf))
		parser = etree.XMLParser(resolve_entities=False, no_network=True)
		for filename, attachments in reader.attachments.items():
			if not filename.lower().endswith(".xml"):
				continue
			for data in attachments:
				try:
					root = etree.fromstring(data, parser)
				except etree.XMLSyntaxError:
					continue
				if etree.QName(root).localname == "CrossIndustryInvoice" and root.xpath(
					"string(./*[local-name()='ExchangedDocument']/*[local-name()='ID'])"
				) == invoice_name:
					return True
	except (PyPdfError, OSError, TypeError, ValueError):
		return False
	return False


def generate_zugferd(doc, pdf):
	# EU E-Invoice moved the function between releases. Its own hook identifies the
	# installed module, regardless of which app wins the global download override.
	download = frappe.get_hooks("override_whitelisted_methods", app_name="eu_einvoice")[PDF_DOWNLOAD]
	module = download[-1].rsplit(".", 1)[0]
	return frappe.get_attr(f"{module}.attach_xml_to_pdf")(doc.name, pdf)


def supports_zugferd(doc):
	return doc.get("einvoice_profile") not in (None, "", "XRECHNUNG")


def attachment_filters(doc):
	return {"attached_to_doctype": INVOICE_TYPE, "attached_to_name": doc.name}


def generated_file(doc):
	if doc.get(FILE_FIELD):
		return frappe.db.exists("File", {"name": doc.get(FILE_FIELD), **attachment_filters(doc)})
	return None


def render_invoice_pdf(doc):
	# Frappe's print view logs access and otherwise commits the active transaction.
	# In read-only rendering mode its access log is deferred instead.
	read_only = frappe.flags.read_only
	frappe.flags.read_only = True
	try:
		with cache_print_options(), print_language(doc.get("language")):
			return frappe.get_print(
				INVOICE_TYPE,
				doc.name,
				print_format=doc.meta.default_print_format,
				doc=doc,
				as_pdf=True,
				pdf_options=dict(frappe.conf.get("pdf_options") or {}),
			)
	finally:
		frappe.flags.read_only = read_only


def attach_on_submit(doc, method=None):
	if not supports_zugferd(doc) or generated_file(doc):
		return

	try:
		pdf = generate_zugferd(doc, render_invoice_pdf(doc))
		if not has_invoice_xml(pdf, doc.name):
			raise ValueError("The PDF does not contain matching invoice XML")

		file = frappe.get_doc(
			{
				"doctype": "File",
				"file_name": f"{doc.name.replace('/', '-')}-ZUGFeRD.pdf",
				"content": pdf,
				"is_private": 1,
				**attachment_filters(doc),
			}
		).insert(ignore_permissions=True)
		doc.db_set(FILE_FIELD, file.name, update_modified=False)
	except Exception:
		frappe.logger("vepro_app").exception("V-290: ZUGFeRD attachment failed during submit")
		frappe.throw(_("The invoice could not be submitted because the ZUGFeRD PDF could not be created or attached."))


def is_readable_local_file(file):
	return file.has_permission("read") and (file.file_url or "").startswith(("/files/", "/private/files/"))


@frappe.whitelist()
def find_zugferd_attachment(invoice_name):
	doc = frappe.get_doc(INVOICE_TYPE, invoice_name)
	doc.check_permission("read")
	preferred = generated_file(doc)
	if preferred:
		file = frappe.get_doc("File", preferred)
		if is_readable_local_file(file) and file.exists_on_disk():
			return preferred

	files = frappe.get_all(
		"File",
		filters={**attachment_filters(doc), "is_folder": 0, "file_name": ["like", "%.pdf"]},
		fields=["name", "content_hash"],
		order_by="creation desc, name desc",
	)
	for row in files:
		file = frappe.get_doc("File", row.name)
		if not is_readable_local_file(file):
			continue
		cache_key = f"vepro_zugferd:{doc.name}:{row.content_hash}" if row.content_hash else None
		matches = frappe.cache.get_value(cache_key, expires=True) if cache_key else None
		if matches is None:
			try:
				matches = has_invoice_xml(file.get_content(), doc.name)
			except OSError:
				continue
			if cache_key:
				frappe.cache.set_value(cache_key, matches, expires_in_sec=86400)
		if matches:
			return file.name
	return None
