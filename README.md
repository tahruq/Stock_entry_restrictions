# Stock Entry Restrictions

ERPNext v16. Installation creates Repack Maker, Repack Approver, Material Transfer Maker and Material Transfer Approver. Assign roles on User records. Makers create and edit drafts. Approvers can also submit their own or others' entries of that type. No user assignments are made automatically.

## Staging first

Back up the site. From the bench directory with repository access run

    bench get-app https://github.com/tahruq/Stock_entry_restrictions.git
    bench --site SITE install-app stock_entry_restrictions
    bench --site SITE migrate
    bench --site SITE clear-cache

Restart workers through the host. Replace SITE with your staging site. Disable earlier equivalent Server Scripts during controlled cutover. Check existing roles of the same names before installation because their members inherit access. Provide required Item, Company, Warehouse and other linked master permissions separately.

All non-Administrator accounts including stock managers and integrations are restricted. Unmapped types are denied. Review service accounts before deployment. Edit RULES in access.py to extend coverage and run bench --site SITE execute stock_entry_restrictions.setup.install to provision additional roles. Review obsolete grants manually.

## Security scope

Use Assigned Stock Entries for reporting. Other SQL reports, Stock Ledger, General Ledger, exports, cached results, scheduled emails and custom APIs that bypass document permissions need independent review. Remove access to unreviewed reports via all effective roles before rollout. Audit existing Stock Entry shares and revoke conflicting shares. Prevent re-sharing through roles and automations. Frappe can fall back to explicit shares. Removing the app leaves roles and permission grants behind. Revoke those before uninstalling.

Test with Repack Approver plus Material Transfer Maker. Verify both types in dropdown, list and report, only Repack submission, denial for a known Material Issue URL, print and REST read, and cross-company restrictions. Repeat with no mapped roles and after role removal. Test integrations and existing workflows. Do not deploy until these checks pass.
