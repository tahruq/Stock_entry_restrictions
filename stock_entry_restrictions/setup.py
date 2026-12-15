import frappe
from frappe.permissions import add_permission, update_permission_property
from .access import RULES


def roles():
    for pair in RULES.values():
        for role in pair:
            if not frappe.db.exists("Role", role):
                frappe.get_doc(dict(doctype="Role", role_name=role, desk_access=1)).insert()


def install():
    roles()
    for maker, approver in RULES.values():
        for role in (maker, approver):
            for dt in ("Stock Entry Type", "Stock Entry"):
                add_permission(dt, role, 0)
                rights = ["read"]
                if dt == "Stock Entry":
                    rights.extend(["write", "create", "report"])
                    if role == approver:
                        rights.append("submit")
                for right in rights:
                    update_permission_property(dt, role, 0, right, 1)
    frappe.clear_cache()
