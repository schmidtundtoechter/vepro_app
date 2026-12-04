frappe.ui.form.on("Sales Invoice", {
	custom_incoterm_benutzen: function(frm) {
		if (frm.doc.custom_incoterm_benutzen) {
			if (!frm.doc.incoterm) {
				frm.set_value("incoterm", "CPT");
			}
		} else {
			frm.set_value("incoterm", "");
			frm.set_value("named_place", "");
		}
	},
});

(() => {
	const composer = frappe.views.CommunicationComposer.prototype;
	if (composer.vepro_zugferd_defaults) return;
	composer.vepro_zugferd_defaults = true;
	const { setup_email, setup_last_edited_communication, clear_cache } = composer;
	const draft_choices = new Map();
	const is_invoice = (dialog) => dialog.frm?.doctype === "Sales Invoice";

	composer.setup_email = function () {
		if (is_invoice(this)) this.attach_document_print = false;
		return setup_email.call(this);
	};

	composer.setup_last_edited_communication = function () {
		setup_last_edited_communication.call(this);
		if (!is_invoice(this)) return;

		const draft_key = this.key;
		const booked = this.frm.doc.docstatus === 1;
		const fields = this.dialog.fields_dict;
		const print = $(fields.attach_document_print.input);
		const attachment_area = $(fields.select_attachments.wrapper);
		const attachments = () => attachment_area.find("[data-file-name]");
		const draft = draft_choices.get(draft_key) || {};

		if (draft.print) print.trigger("click");
		if (draft.files) {
			attachments().each(function () {
				this.checked = draft.files.includes(this.dataset.fileName);
			});
		}
		print.on("change", () => {
			draft.print = print.prop("checked");
			draft_choices.set(draft_key, draft);
		});
		attachment_area.on("change", "[data-file-name]", () => {
			draft.files = attachments().filter(":checked").toArray().map((input) => input.dataset.fileName);
			draft_choices.set(draft_key, draft);
		});

		frappe.call({
			method: "vepro_app.vepro_app.sales_invoice_einvoice.find_zugferd_attachment",
			args: { invoice_name: this.frm.docname },
			freeze: false,
		}).then(({ message: file }) => {
			if (this.vepro_defaults_discarded) return;
			const match = attachments().filter((_, input) => input.dataset.fileName === file);
			if (!match.length) {
				$("<p>").addClass("text-muted").text(
					__("No PDF with an embedded e-invoice is currently available for this invoice.")
				).appendTo(attachment_area);
			} else if (booked && !draft.files) {
				match.prop("checked", true);
			}
		});
	};

	composer.clear_cache = function () {
		if (is_invoice(this)) {
			this.vepro_defaults_discarded = true;
			draft_choices.delete(this.key);
		}
		return clear_cache.call(this);
	};
})();
