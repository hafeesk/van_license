# Van License

Licence server for the **Van Sales** app. Install it on **your own** Frappe site
(not on the customers' sites). Each customer's ERPNext (app `van_sales`) asks this
server whether its licence is valid and whether a phone may be used.

## Install

```bash
bench get-app https://github.com/<you>/van_license.git
bench new-site license.yourdomain.com --install-app van_license   # or: bench --site <site> install-app van_license
bench --site license.yourdomain.com migrate
```

A signing key pair is created on install (**Van License Settings**).

## Give a customer a licence

1. **Van License › New**: customer, ERPNext site (e.g. `erp.customer.com`), plan,
   *Valid until*, *Phones allowed*, features (optional, comma separated).
2. Save → a key like `VS-1A2B-3C4D-5E6F-7A8B` is created.
3. Click **Copy setup for customer** and paste the three lines into the customer's
   ERPNext: **Van Sales Settings** (licence server, licence key, public key).

## Control

| You want to | Do this |
|---|---|
| Renew | change *Valid until* |
| Switch a customer off now | untick *Active* |
| More / fewer phones | change *Phones allowed* |
| Stop one phone | **Van Device** › tick *Blocked* |
| Free a phone slot (new phone) | delete its **Van Device** record |
| See usage | *Phones in use*, *Last check*, app version on the licence |

Changes reach the customer within a few hours (each phone is re-checked every
6 hours and at sign-in). If the customer can't reach this server they keep working
for *offline days* (Van License Settings, default 7), then the app goes read-only.

## Security

Tokens are signed with Ed25519; the customer's site only has the public key, so
it can't make or change a licence. Keep the private key secret; **Make new keys**
invalidates every customer until they paste the new public key.
