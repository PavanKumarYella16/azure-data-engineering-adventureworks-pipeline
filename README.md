# Azure Data Engineering — AdventureWorks Pipeline

Current architecture (Documentation v3.0, Dec 2026) by Pavan Kumar Yella.

## Architecture
GitHub AdventureWorks CSVs -> Azure Data Factory `Incremental_GitHub_To_Bronze` -> ADLS Gen2 `adwproject` bronze + manifest -> Azure Databricks `ADW_Project_Databricks` (Unity Catalog) -> silver (cleaning pending).

## Current status
- Main resource group `ADW_Project`, France Central.
- ADF `ADW-Project-Data-Factory`: only `Incremental_GitHub_To_Bronze`; trigger `Daily_Incremental_GitHub_To_Bronze` daily 06:00 Europe/Berlin, Started; unchanged files skipped via manifest.
- Storage `adwproject`: bronze/silver, soft delete 7 days.
- Key Vault `ADW-Project-Key-Vault` for GitHub token secret reference.
- Databricks inside `ADW_Project`; external locations bronze_location/silver_location tested; silver cleaning not yet completed.
- Git: Azure DevOps main/adf_publish for ADF, Databricks Git Folder main, this GitHub portfolio mirror.
- Alerts/budget/daily cost email enabled; student credits monitored.
- Original resource group pending deletion after next trigger check.

## Folders
- `adf/` sanitized ADF pipeline/datasets/linked services/trigger/expressions
- `databricks/` notebook code
- `infra/` Bicep + rollout/rollback README
- `docs/` current state + replication guide
- `images/` screenshots (historical, see images/README.md)
- `python/` helper scripts

## How to replicate
See `docs/replication-guide.md` and `docs/current-state.md`. Deploy `infra/main.bicep`, configure ADF Git, add Key Vault secret, publish ADF, connect Databricks Git Folder, create Unity Catalog credential/external locations, verify trigger and alerts.
