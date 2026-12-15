import frappe
from stock_entry_restrictions.access import allowed


def execute(filters=None):
    columns = [
        dict(label="Stock Entry", fieldname="name", fieldtype="Link", options="Stock Entry", width=200),
        dict(label="Posting Date", fieldname="posting_date", fieldtype="Date", width=125),
        dict(label="Type", fieldname="stock_entry_type", fieldtype="Data", width=195),
        dict(label="Company", fieldname="company", fieldtype="Data", width=210),
        dict(label="Status", fieldname="docstatus", fieldtype="Int", width=90),
    ]
    user = frappe.session.user
    criteria = {}
    if user != "Administrator":
        kinds = allowed(user)
        if not kinds:
            return columns, []
        criteria["stock_entry_type"] = ["in", kinds]
    rows = frappe.get_list("Stock Entry", filters=criteria,
        fields=[c["fieldname"] for c in columns],
        order_by="posting_date desc, creation desc", limit_page_length=0)
    return columns, rows
