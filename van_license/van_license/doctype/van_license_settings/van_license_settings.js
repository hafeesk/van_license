frappe.ui.form.on("Van License Settings", {
	refresh(frm) {
		frm.add_custom_button(__("Make new keys"), () => {
			frappe.confirm(
				__("All customers will need the new public key, and their current licences stop verifying until they update it. Continue?"),
				() => frappe.call("van_license.keys.new_keys").then(() => frm.reload_doc())
			);
		});
	},
});
