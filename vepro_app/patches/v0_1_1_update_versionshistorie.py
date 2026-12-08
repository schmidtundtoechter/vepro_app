import frappe


VERSION_ROW = """<tr>
<td style="border:1px solid #d1d8dd;padding:6px;"><strong>0.1.1</strong></td>
<td style="border:1px solid #d1d8dd;padding:6px;">2026-12-07</td>
<td style="border:1px solid #d1d8dd;padding:6px;">V-290 speichert die aus dem Druck-CSS ermittelten Optionen pro Worker zwischen. Dadurch werden weitere Buchungen mit identischem Drucklayout schneller.</td>
</tr>"""


def execute():
	if not frappe.db.exists("Help Article", "Versionshistorie"):
		return

	article = frappe.get_doc("Help Article", "Versionshistorie")
	if "<strong>0.1.1</strong>" in article.content:
		return
	if "<tbody>" not in article.content:
		frappe.throw("Versionshistorie: Changelog-Tabelle fehlt.")

	article.content = article.content.replace("<tbody>", f"<tbody>\n{VERSION_ROW}", 1)
	article.save(ignore_permissions=True)
