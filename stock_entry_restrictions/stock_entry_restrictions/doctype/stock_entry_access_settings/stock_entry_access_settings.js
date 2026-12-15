frappe.ui.form.on("Stock Entry Access Settings", {
    setup(frm) {
        frm.set_query("stock_entry_type", "rules", () => ({
            query: "stock_entry_restrictions.stock_entry_restrictions.doctype.stock_entry_access_settings.stock_entry_access_settings.search_types"
        }));
        for (const field of ["maker_role", "approver_role"]) {
            frm.set_query(field, "rules", () => ({
                filters: { disabled: 0, desk_access: 1, name: ["not in", ["All", "Guest", "Desk User", "Administrator"]] }
            }));
        }
    }
});
