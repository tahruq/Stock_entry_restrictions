# Stock Entry Restrictions

ERPNext v16. Installation creates Repack Maker, Repack Approver, Material Transfer Maker and Material Transfer Approver. Assign roles on User records. Makers create and edit drafts. Approvers can also submit their own or others' entries of that type. No user assignments are made automatically.

## Staging first

Back up the site. From the bench directory with repository access run

    bench get-app https://github.com/tahruq/Stock_entry_restrictions.git
    bench --site SITE install-app stock_entry_restrictions
    bench --site SITE migrate
    bench --site SITE clear-cache

Restart workers through the host. Replace SITE with your staging site. Disable earlier equivalent Server Scripts during controlled cutover. Check existing roles of the same names before installation because their members inherit access. Provide required Item, Company, Warehouse and other linked master permissions separately.

All non-Administrator accounts including stock managers and integrations are restricted. Unmapped types are denied. Review service accounts before deployment. Review obsolete grants manually.

## Security scope

Use Assigned Stock Entries for reporting. Other SQL reports, Stock Ledger, General Ledger, exports, cached results, scheduled emails and custom APIs that bypass document permissions need independent review. Remove access to unreviewed reports via all effective roles before rollout. Audit existing Stock Entry shares and revoke conflicting shares. Prevent re-sharing through roles and automations. Frappe can fall back to explicit shares. Removing the app leaves roles and permission grants behind. Revoke those before uninstalling.

Test with Repack Approver plus Material Transfer Maker. Verify both types in dropdown, list and report, only Repack submission, denial for a known Material Issue URL, print and REST read, and cross-company restrictions. Repeat with no mapped roles and after role removal. Test integrations and existing workflows. Do not deploy until these checks pass.

## Configure access in Desk

On CloudClusters, back up and update the app on staging first. From the bench directory with a clean app checkout on main run

    git -C apps/stock_entry_restrictions pull --ff-only origin main
    bench --site SITE migrate
    bench --site SITE clear-cache

Restart web and worker processes through your host and refresh Desk. Use the actual folder name if your checkout differs. Migration initializes the two original defaults once when those types exist. If you previously customized the Python defaults outside this repository, record and re-enter those mappings before opening access.

1. As Administrator or System Manager search for **Stock Entry Access Settings** in the Awesome Bar.
2. Add a row for each type including any custom Stock Entry Types. The settings search includes types outside your own transaction access.
3. Select two different enabled Desk roles per type. Create custom roles under Role first. A role may be reused across types. For example, a shift lead can approve Material Receipt and make Material Transfer.
4. Review role membership, save and assign roles under User. Refresh active sessions. The app reads saved rules directly. An empty table denies every non-Administrator account. Subsequent migrations preserve edits and deliberate deletions.
5. Test with a non-manager account. Check the list, type search, direct link, Assigned Stock Entries report and submission. Disable superseded Server Scripts that would conflict.

Saving grants base permissions and adds the selected roles to the included report. Removing or demoting a role immediately changes the app's type checks but does not revoke shared base rights or report membership. Review leftover grants in Role Permission Manager and any custom report overrides. Avoid broad roles. Existing shares and unrelated reports still require the controls described above.
