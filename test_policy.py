"""Run with python test_policy.py without a Frappe site."""
import runpy
import sys
from types import SimpleNamespace
from unittest.mock import patch

mock = SimpleNamespace(get_roles=lambda user: roles, db=SimpleNamespace(escape=repr))
with patch.dict(sys.modules, frappe=mock):
    policy = runpy.run_path("stock_entry_restrictions/access.py")
DEFAULTS = {
    "Repack": ("Repack Maker", "Repack Approver"),
    "Material Transfer": ("Material Transfer Maker", "Material Transfer Approver"),
}


rows = [SimpleNamespace(stock_entry_type=k, maker_role=m, approver_role=a)
        for k, (m, a) in DEFAULTS.items()]
mock.get_all = lambda *args, **kwargs: rows
for mask in range(16):
    roles = [r for i, r in enumerate(sum(DEFAULTS.values(), ())) if mask & (1 << i)]
    for i, kind in enumerate([*DEFAULTS, "Material Issue"]):
        doc = SimpleNamespace(is_new=lambda: False, stock_entry_type=kind)
        for action, bits in [("read", 3), ("submit", 2)]:
            assert policy["check"](doc, action, "test") == bool(mask & (bits << (2*i)))
        for query in ("entries", "types"):
            assert (repr(kind) in policy[query]("test")) == bool(mask & (3 << (2*i)))
print("192 policy assertions passed")

roles = ["Shift Lead"]
rows[:] = [SimpleNamespace(stock_entry_type="Material Receipt", maker_role="Operator",
                          approver_role="Shift Lead")]
assert policy["allowed"]("test", True) == ["Material Receipt"]
roles = ["Operator"]
assert policy["allowed"]("test") == ["Material Receipt"]
assert not policy["allowed"]("test", True)
rows.clear()
assert policy["entries"]("test") == "1=0"
assert policy["types"]("test") == "1=0"
print("Live configuration and empty mapping checks passed")

def deny(message):
    raise ValueError(message)


mock.throw = deny
mock.only_for = lambda role: None
mock.whitelist = lambda: lambda fn: fn
mock.validate_and_sanitize_search_inputs = lambda fn: fn
mock.db.exists = lambda *args: True
with patch.dict(sys.modules, {"frappe": mock, "frappe.model.document": SimpleNamespace(Document=object),
                             "stock_entry_restrictions.setup": SimpleNamespace(provision=None)}):
    controller = runpy.run_path("stock_entry_restrictions/stock_entry_restrictions/doctype/stock_entry_access_settings/stock_entry_access_settings.py")
settings = controller["StockEntryAccessSettings"]()
row = SimpleNamespace(idx=1, stock_entry_type="Repack", maker_role="Operator", approver_role="Lead")
settings.known_types = None
settings.get_doc_before_save = lambda: None
settings.rules = [row]
settings.validate()
assert settings.initialized == 1
for invalid in ([row, row], [SimpleNamespace(idx=1, stock_entry_type="Repack",
                                            maker_role="Lead", approver_role="Lead")]):
    settings.rules = invalid
    try:
        settings.validate()
    except ValueError:
        continue
    raise AssertionError("Invalid settings accepted")
print("Settings validation passed")

from types import ModuleType

module = ModuleType("stock_entry_restrictions.access")
perms = SimpleNamespace(add_permission=None, update_permission_property=None)
with patch.dict(sys.modules, {"frappe": mock, "frappe.permissions": perms,
                             "stock_entry_restrictions.access": module}):
    setup = runpy.run_module("stock_entry_restrictions.setup")
created = {"Material Receipt Maker"}
types = ["Material Receipt", "Repack", "Material Transfer"]


def insert_role(data):
    name = data["role_name"]
    assert name not in created and len(name) <= 140
    created.add(name)
    return SimpleNamespace(name=name)


mock.get_doc = lambda data: SimpleNamespace(insert=lambda: insert_role(data))
mock.db.exists = lambda dt, key: (key["name"] if isinstance(key, dict) else key) in created
mock.get_all = lambda *args, **kwargs: types
mock.get_single = lambda name: settings
settings.append = lambda field, data: settings.rules.append(SimpleNamespace(**data))
settings.save = lambda **kwargs: settings.validate()
settings.known_types = None
settings.rules = []
install = setup["install"]
install.__globals__["provision"] = lambda rows: None
install()
assert len(settings.rules) == 3 and len(created) == 7
assert settings.rules[0].maker_role != "Material Receipt Maker"
assert settings.rules[-1].approver_role == "Repack Approver"
settings.rules.pop()
settings.rules[0].maker_role = "Material Receipt Maker"
install()
assert len(settings.rules) == 2 and len(created) == 7
assert settings.rules[0].maker_role == "Material Receipt Maker"
types.extend(["Manufacture", "X" * 140])
setup["sync_new_types"]()
assert len(settings.rules) == 4 and len(created) == 11
settings.rules.clear()
install()
assert settings.rules == []
settings.known_types = None
settings.rules = [row]
created.update(["Operator", "Lead"])
install()
assert len(settings.rules) == 5 and settings.rules[0] is row
print("Provisioning, collisions, custom rows, new types and repeated migration checks passed")
