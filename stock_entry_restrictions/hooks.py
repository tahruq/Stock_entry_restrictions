app_name = "stock_entry_restrictions"
app_title = "Stock Entry Restrictions"
app_publisher = "tahruq"
app_description = "Type-based Stock Entry permissions"
app_email = "143694812+tahruq@users.noreply.github.com"
required_apps = ["erpnext"]

after_install = "stock_entry_restrictions.setup.install"
permission_query_conditions = {
    "Stock Entry": "stock_entry_restrictions.access.entries",
    "Stock Entry Type": "stock_entry_restrictions.access.types",
}
has_permission = {"Stock Entry": "stock_entry_restrictions.access.check"}
doc_events = {"Stock Entry": {
    "validate": "stock_entry_restrictions.access.validate",
    "before_submit": "stock_entry_restrictions.access.validate",
}}
after_migrate = "stock_entry_restrictions.setup.install"

scheduler_events = {
    "cron": {"*/5 * * * *": ["stock_entry_restrictions.setup.sync_new_types"]}
}
