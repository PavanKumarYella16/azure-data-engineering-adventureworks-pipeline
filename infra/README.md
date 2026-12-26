# Infra
Sanitized Bicep baseline main.bicep for ADW_Project. Rollout: what-if, deploy, Publish ADF, Pull Databricks, recreate Unity Catalog/secrets/roles/alerts/budget. Rollback: revert commit, redeploy, Publish/Pull.



## Current state (26 December 2026)

- Main resource group: `ADW_Project`.
- Pipeline `Incremental_GitHub_To_Bronze` runs daily at 06:00; the 26 December run was confirmed by a success alert for 06:05-06:12.
- Silver-layer cleaning is not done yet.
- The original resource group has not been deleted; deletion is pending verification in the Azure portal. Do not delete it until the new group, trigger, alerts, and data are verified there.

## Rollout checklist (sanitized)

1. Run a what-if deployment and review every change before deploying.
2. Deploy the Bicep baseline, then publish Data Factory changes and pull Databricks changes.
3. Recreate Unity Catalog objects, secret scopes (values entered only in Azure, never in Git), role assignments, alerts, and budget.
4. Run the pipeline once manually, verify bronze output and the success alert, then confirm the daily 06:00 trigger.

## Rollback

1. Stop or disable the trigger if a bad run is repeating.
2. Revert the offending commit, redeploy, and republish/pull as above.
3. Keep the original resource group until portal verification is complete, so it remains the fallback.

No secrets, personal contact details, or subscription identifiers belong in this repository.
