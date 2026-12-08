import frappe
from frappe.model.document import Document


class VanLicense(Document):
    def before_insert(self):
        if not self.license_key:
            # VS-XXXX-XXXX-XXXX-XXXX
            raw = frappe.generate_hash(length=16).upper()
            self.license_key = "VS-" + "-".join(raw[i : i + 4] for i in range(0, 16, 4))

    def validate(self):
        if self.site_url:
            from van_license.api import host

            self.site_url = host(self.site_url)
