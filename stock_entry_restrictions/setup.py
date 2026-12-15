import frappe
from frappe.permissions import add_permission, update_permission_property
from .access import DEFAULTS


def roles():
    for pair in DEFAULTS.values():
        for role in pair:
            if not frappe.db.exists("Role", role):
                frappe.get_doc(dict(doctype="Role", role_name=role, desk_access=1)).insert()


def install():
    settings = frappe.get_single("Stock Entry Access Settings")
    if not settings.initialized and not settings.rules:
        roles()
        for kind, (maker, approver) in DEFAULTS.items():
            if frappe.db.exists("Stock Entry Type", kind):
                settings.append("rules", dict(stock_entry_type=kind, maker_role=maker,
                                              approver_role=approver))
        settings.save(ignore_permissions=True)
    else:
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
