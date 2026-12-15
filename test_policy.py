"""Run with python test_policy.py without a Frappe site."""
import runpy
import sys
from types import SimpleNamespace
from unittest.mock import patch

mock = SimpleNamespace(get_roles=lambda user: roles, db=SimpleNamespace(escape=repr))
with patch.dict(sys.modules, frappe=mock):
    policy = runpy.run_path("stock_entry_restrictions/access.py")
for mask in range(16):
    roles = [r for i, r in enumerate(sum(policy["RULES"].values(), ())) if mask & (1 << i)]
    for i, kind in enumerate([*policy["RULES"], "Material Issue"]):
        doc = SimpleNamespace(is_new=lambda: False, stock_entry_type=kind)
        for action, bits in [("read", 3), ("submit", 2)]:
            assert policy["check"](doc, action, "test") == bool(mask & (bits << (2*i)))
        for query in ("entries", "types"):
            assert (repr(kind) in policy[query]("test")) == bool(mask & (3 << (2*i)))
print("192 policy assertions passed")
