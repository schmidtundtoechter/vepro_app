import frappe


VERSION_ROW = """<tr>
<td style="border:1px solid #d1d8dd;padding:6px;"><strong>0.0.80</strong></td>
<td style="border:1px solid #d1d8dd;padding:6px;">2026-12-02</td>
<td style="border:1px solid #d1d8dd;padding:6px;">Anfrage: <code>fetch_if_empty</code> für <code>customer</code> aktiviert; Checkfelder in „DLAS“ und „Bereitschaft“ umbenannt; <code>issue_type</code> sichtbar direkt nach Produktkategorie; natives Feld <code>contact</code> unter „Reference“ ausgeblendet</td>
</tr>"""


def execute():
	if not frappe.db.exists("Help Article", "Versionshistorie"):
		return

	article = frappe.get_doc("Help Article", "Versionshistorie")
	if "<strong>0.0.80</strong>" in article.content:
		return
	if "<tbody>" not in article.content:
		frappe.throw("Versionshistorie: Changelog-Tabelle fehlt.")

	article.content = article.content.replace("<tbody>", f"<tbody>\n{VERSION_ROW}\n", 1)
	article.save(ignore_permissions=True)
