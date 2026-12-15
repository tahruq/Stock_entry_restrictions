import json
import frappe
from frappe.model.document import Document
from stock_entry_restrictions.setup import provision


class StockEntryAccessSettings(Document):
    def validate(self):
        frappe.only_for("System Manager")
        seen = set()
        for row in self.rules:
            kind = row.stock_entry_type
            if kind in seen:
                frappe.throw(f"Row {row.idx}: each Stock Entry Type may appear only once.")
            seen.add(kind)
            if row.maker_role == row.approver_role:
                frappe.throw(f"Row {row.idx}: choose two different roles.")
            for role in (row.maker_role, row.approver_role):
                if role in ("All", "Guest", "Desk User", "Administrator") or not frappe.db.exists(
                    "Role", {"name": role, "disabled": 0, "desk_access": 1}
                ):
                    frappe.throw(f"Row {row.idx}: choose an enabled Desk role.")
        previous = self.get_doc_before_save()
        known = set(json.loads(self.known_types or "[]"))
        if previous:
            known.update(json.loads(previous.known_types or "[]"))
            known.update(row.stock_entry_type for row in previous.rules)
        self.known_types = json.dumps(sorted(known | seen))
        self.initialized = 1

    def on_update(self):
        provision(self.rules)


@frappe.whitelist()
@frappe.validate_and_sanitize_search_inputs
def search_types(doctype, txt, searchfield, start, page_len, filters, **kwargs):
    # Managers must be able to configure types they cannot transact.
    frappe.only_for("System Manager")
    return frappe.get_all("Stock Entry Type", filters={"name": ["like", f"%{txt}%"]},
                          fields=["name"], order_by="name", as_list=True,
                          start=start, page_length=page_len)
