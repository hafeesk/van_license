app_name = "van_license"
app_title = "Van License"
app_publisher = "VKR"
app_description = "Licence server for the Van Sales app"
app_email = "admin@example.com"
app_license = "mit"

# creates the signing keys on first install
after_install = "van_license.keys.ensure_keys"
after_migrate = "van_license.keys.ensure_keys"
