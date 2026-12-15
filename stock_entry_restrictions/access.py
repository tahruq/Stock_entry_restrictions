import frappe

DEFAULTS = {
    "Repack": ("Repack Maker", "Repack Approver"),
    "Material Transfer": ("Material Transfer Maker", "Material Transfer Approver"),
}


def rules():
    rows = frappe.get_all("Stock Entry Access Rule",
        filters={"parent": "Stock Entry Access Settings",
                 "parenttype": "Stock Entry Access Settings", "parentfield": "rules"},
        fields=["stock_entry_type", "maker_role", "approver_role"])
    return {row.stock_entry_type: (row.maker_role, row.approver_role) for row in rows}


def allowed(user, submit=False):
    roles = set(frappe.get_roles(user))
    return [kind for kind, (maker, approver) in rules().items()
            if approver in roles or (not submit and maker in roles)]


def condition(user, column):
    user = user or frappe.session.user
    if user == "Administrator":
        return ""
    values = ", ".join(frappe.db.escape(k) for k in allowed(user))
    return f"{column} IN ({values})" if values else "1=0"


def entries(user=None, **kwargs):
    return condition(user, "`tabStock Entry`.`stock_entry_type`")


def types(user=None, **kwargs):
    return condition(user, "`tabStock Entry Type`.`name`")


def check(doc, ptype=None, user=None, **kwargs):
    user = user or frappe.session.user
    if user == "Administrator":
        return True
    kinds = allowed(user, ptype == "submit")
    if doc.is_new() and not doc.stock_entry_type:
        return bool(kinds) and ptype in ("create", "write", "read")
    return doc.stock_entry_type in kinds


def validate(doc, method=None):
    user = frappe.session.user
    if user == "Administrator":
        return
    old = doc.get_doc_before_save()
    submitting = method == "before_submit" or doc.docstatus == 1
    if (old and old.stock_entry_type not in allowed(user)) or doc.stock_entry_type not in allowed(user, submitting):
        frappe.throw("Your roles do not permit this Stock Entry action.", frappe.PermissionError)
    purpose = frappe.db.get_value("Stock Entry Type", doc.stock_entry_type, "purpose")
    if not purpose or purpose != doc.purpose:
        frappe.throw("Stock Entry purpose must match the selected type.")
