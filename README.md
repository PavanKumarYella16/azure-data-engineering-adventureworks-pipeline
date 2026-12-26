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

## Documentation (easy to follow)

Start here if you are reviewing or replicating this project:

- [Documentation folder on Google Drive](https://drive.google.com/drive/folders/1zsK6Q1_mNmD8hjrrmUm9SlA7yQzbFzRh)
- [Master documentation PDF](https://drive.google.com/file/d/11aVjT1GMCjH5P_ORIw_wIcFq5fabTrKz/view?usp=drivesdk)
- [Interview questions and answers PDF](https://drive.google.com/file/d/1XcELpDmllbGcIlr71uI4otH9ZVMHylSr/view?usp=drivesdk)
- [Interview questions and answers in this repo](docs/09_Interview_Questions_Answers.md)
- [Current state](docs/current-state.md) and [replication guide](docs/replication-guide.md)
- [Infrastructure rollout and rollback notes](infra/README.md)

### Current state (26 December 2026)

- Main resource group: `ADW_Project`.
- Pipeline: `Incremental_GitHub_To_Bronze`, scheduled daily at 06:00.
- Latest check: success alert received for the 26 December run, 06:05-06:12.
- Silver-layer cleaning: not done yet.
- Original resource group: not deleted yet, pending verification in the Azure portal.
