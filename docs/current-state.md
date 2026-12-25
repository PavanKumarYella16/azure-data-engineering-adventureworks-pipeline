# ADW current state

Architecture: GitHub source CSVs -> Azure Data Factory Incremental_GitHub_To_Bronze (daily 06:00 Europe/Berlin) -> ADLS Gen2 adwproject bronze + manifest -> Databricks ADW_Project_Databricks (Unity Catalog bronze_location/silver_location) -> silver (cleaning pending).

## ADF sanitized config
Factory ADW-Project-Data-Factory in ADW_Project, France Central. Pipeline: Incremental_GitHub_To_Bronze only. Trigger: Daily_Incremental_GitHub_To_Bronze Started. Linked services use Key Vault secret reference (no secret values in repo). Git: Azure DevOps main, publish adf_publish.

## Databricks
Workspace ADW_Project_Databricks in ADW_Project, Access Connector ADW_Databricks_Connector_Project with Storage Blob Data Contributor on adwproject. Notebook: databricks/ADW_Data_Silver_Layer.py. Silver not yet cleaned.

## IaC
infra/main.bicep sanitized baseline. Rollout: what-if, deploy, Publish ADF, Pull Databricks Git Folder, recreate Unity Catalog/secrets/role assignments/alerts/budget. Rollback: revert Git commit, redeploy, Publish/Pull.

## Monitoring and cost
Pipeline success/failure alerts, action groups, monthly budget 80%/100%, daily cost email, student credits monitored in Azure Education hub.

## Pending
Original resource group deletion after next daily trigger check. Customers silver cleaning.
