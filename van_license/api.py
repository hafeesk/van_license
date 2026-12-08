"""Licence check called by the customer's ERPNext (van_sales app).

POST /api/method/van_license.api.check
     license_key, site, device_id?, user?, app_version?
-> {"token": "<base64 payload>.<base64 signature>", "payload": {...}}

The payload is signed with this server's Ed25519 key; the customer's site
verifies it with the public key, so it can't be forged or edited there.
"""
import base64
import json
from urllib.parse import urlparse

import frappe
from frappe.rate_limiter import rate_limit
from frappe.utils import add_days, cint, cstr, getdate, now_datetime, nowdate

from van_license.keys import sign


def host(url):
    """'https://ERP.Customer.com:8000/app' -> 'erp.customer.com'"""
    url = cstr(url).strip()
    if "//" not in url:
        url = "//" + url
    return (urlparse(url).hostname or "").lower()


def same_site(a, b):
    """erp.x.com == www.erp.x.com == ERP.X.COM:443; empty matches nothing."""
    a, b = host(a).removeprefix("www."), host(b).removeprefix("www.")
    return bool(a) and a == b


@frappe.whitelist(allow_guest=True, methods=["POST"])
@rate_limit(limit=120, seconds=60)
def check(license_key, site=None, device_id=None, user=None, app_version=None, site_name=None):
    name = frappe.db.get_value("Van License", {"license_key": cstr(license_key).strip()}, "name")
    if not name:
        return _reply({"status": "invalid", "message": f"Unknown licence key {cstr(license_key).strip()!r}"})
    lic = frappe.get_doc("Van License", name)
    # the customer sends its public address and its bench site name; either may match
    names = [n for n in (host(site), host(site_name)) if n]
    site = names[0] if names else ""
    now = now_datetime()

    if lic.site_url and names and not any(same_site(lic.site_url, n) for n in names):
        return _reply({"status": "invalid", "message": f"This licence is for {lic.site_url}, not {' / '.join(names)}"})

    if not lic.active:
        status, message = "inactive", "Licence switched off. Contact your app provider."
    elif getdate(lic.expiry_date) < getdate(nowdate()):
        status, message = "expired", f"Licence expired on {lic.expiry_date}"
    else:
        status, message = "active", ""

    device_status = "none"
    if device_id:
        device_status = _device(lic, cstr(device_id)[:140], site, user, app_version)
        if device_status == "blocked":
            message = message or "This phone has been blocked. Contact your app provider."
        elif device_status == "limit":
            message = message or f"All {lic.max_devices} phones on this licence are in use."

    used = frappe.db.count("Van Device", {"license": lic.name, "blocked": 0})
    lic.db_set(
        {"last_check": now, "devices_used": used, "last_site": site, "last_app_version": cstr(app_version)},
        update_modified=False,
    )
    offline_days = cint(frappe.db.get_single_value("Van License Settings", "offline_days")) or 7
    return _reply({
        "status": status,
        "message": message,
        "license_key": lic.license_key,
        "customer": lic.customer_name,
        "site": site,
        "plan": lic.plan,
        "features": [f.strip() for f in cstr(lic.features).replace("\n", ",").split(",") if f.strip()],
        "max_devices": cint(lic.max_devices),
        "devices_used": used,
        "expiry": cstr(lic.expiry_date),
        "device_id": cstr(device_id),
        "device_status": device_status,
        "issued_at": cstr(now),
        # how long the customer may keep working without reaching this server
        "valid_until": cstr(add_days(now, offline_days)),
    })


def _device(lic, device_id, site, user, app_version):
    name = frappe.db.get_value("Van Device", {"license": lic.name, "device_id": device_id}, ["name", "blocked"], as_dict=True)
    now = now_datetime()
    if name:
        frappe.db.set_value(
            "Van Device", name.name,
            {"last_seen": now, "user": cstr(user), "site": site, "app_version": cstr(app_version)},
            update_modified=False,
        )
        return "blocked" if name.blocked else "ok"
    if frappe.db.count("Van Device", {"license": lic.name, "blocked": 0}) >= cint(lic.max_devices):
        return "limit"
    frappe.get_doc({
        "doctype": "Van Device",
        "license": lic.name,
        "device_id": device_id,
        "user": cstr(user),
        "site": site,
        "app_version": cstr(app_version),
        "first_seen": now,
        "last_seen": now,
    }).insert(ignore_permissions=True)
    return "ok"


def _reply(payload):
    frappe.db.commit()
    body = base64.b64encode(json.dumps(payload, separators=(",", ":"), sort_keys=True).encode()).decode()
    return {"token": body + "." + sign(body.encode()), "payload": payload}
