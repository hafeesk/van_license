"""Ed25519 signing keys for licence tokens."""
import base64

import frappe
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

SETTINGS = "Van License Settings"


def _b64(b):
    return base64.b64encode(b).decode()


def ensure_keys():
    """Creates the key pair once (after install / migrate)."""
    if not frappe.db.get_single_value(SETTINGS, "public_key"):
        _make()


@frappe.whitelist()
def new_keys():
    frappe.only_for("System Manager")
    _make()


def _make():
    key = Ed25519PrivateKey.generate()
    raw = key.private_bytes(serialization.Encoding.Raw, serialization.PrivateFormat.Raw, serialization.NoEncryption())
    pub = key.public_key().public_bytes(serialization.Encoding.Raw, serialization.PublicFormat.Raw)
    s = frappe.get_single(SETTINGS)
    s.private_key = _b64(raw)
    s.public_key = _b64(pub)
    if not s.offline_days:
        s.offline_days = 7
    s.flags.ignore_permissions = True
    s.save()
    frappe.db.commit()


def sign(data: bytes) -> str:
    raw = base64.b64decode(frappe.get_single(SETTINGS).get_password("private_key"))
    return _b64(Ed25519PrivateKey.from_private_bytes(raw).sign(data))
