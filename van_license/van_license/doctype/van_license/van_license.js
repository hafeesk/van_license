frappe.ui.form.on("Van License", {
	refresh(frm) {
		if (frm.is_new()) return;
		frm.add_custom_button(__("Copy setup for customer"), () => {
			frappe.db.get_single_value("Van License Settings", "public_key").then((pk) => {
				const text = [
					"Van Sales Settings",
					"Licence server: " + window.location.origin,
					"Licence key: " + frm.doc.license_key,
					"Public key: " + pk,
				].join("\n");
				frappe.utils.copy_to_clipboard(text);
			});
		});
		frm.add_custom_button(__("Phones"), () => frappe.set_route("List", "Van Device", { license: frm.doc.name }));
	},
});
