import hashlib
import json

import frappe
from frappe.permissions import add_permission, update_permission_property


def create_role(kind, level):
    # Never attach users of an unrelated existing role to a new type.
    base = " ".join(kind.split())
    candidate = f"{base} {level}"
    attempt = 0
    while len(candidate) > 140 or frappe.db.exists("Role", candidate):
        token = hashlib.sha256(f"{kind}:{level}:{attempt}".encode()).hexdigest()[:10]
        candidate = f"{base[:110]} {token} {level}"
        attempt += 1
    return frappe.get_doc(dict(doctype="Role", role_name=candidate, desk_access=1)).insert().name


def install():
    sync_new_types(migrate=True)


def sync_new_types(migrate=False):
    # Only trusted installation, migration and scheduler contexts call this.
    frappe.only_for("System Manager")
    settings = frappe.get_single("Stock Entry Access Settings")
    mapped = {row.stock_entry_type for row in settings.rules}
    known = set(json.loads(settings.known_types or "[]"))
    types = set(frappe.get_all("Stock Entry Type", pluck="name"))
    missing = types - mapped - known
    for kind in sorted(missing):
        settings.append("rules", dict(
            stock_entry_type=kind,
            maker_role=create_role(kind, "Maker"),
            approver_role=create_role(kind, "Approver"),
        ))
    if missing or not settings.known_types or mapped - known:
        # Controller validation records the types and on_update provisions the grants.
        settings.save(ignore_permissions=True)
    elif migrate:
        provision(settings.rules)


def provision(rows):
    approvers = {r.approver_role for r in rows}
    selected = approvers | {r.maker_role for r in rows}
    for role in sorted(selected):
        for dt in ("Stock Entry Type", "Stock Entry"):
            key = dict(parent=dt, role=role, permlevel=0, if_owner=0)
            if not frappe.db.exists("Custom DocPerm", key):
                add_permission(dt, role, 0)
            rights = ["read"]
            if dt == "Stock Entry":
                rights.extend(["write", "create", "report"])
                if role in approvers:
                    rights.append("submit")
            for right in rights:
                if not frappe.db.get_value("Custom DocPerm", key, right):
                    update_permission_property(dt, role, 0, right, 1)

    report = frappe.get_doc("Report", "Assigned Stock Entries")
    existing = {r.role for r in report.roles}
    for role in sorted(selected - existing):
        report.append("roles", {"role": role}).db_insert()
    frappe.clear_cache()
