# Replication guide
1. Create resource group ADW_Project France Central.
2. Deploy infra/main.bicep (what-if first).
3. Add GitHub token secret to Key Vault; configure ADF linked services/datasets/pipeline per adf/README.md; connect Azure DevOps Git main/adf_publish and Publish.
4. Verify trigger Daily_Incremental_GitHub_To_Bronze Started 06:00 Europe/Berlin; run once; check bronze + manifest.
5. Databricks: assign connector Storage Blob Data Contributor, create Unity Catalog credential + bronze/silver external locations, test connection, Pull Git Folder, open databricks notebook.
6. Configure alerts/action groups, budget 80/100, daily cost email.
7. Silver cleaning pending.
