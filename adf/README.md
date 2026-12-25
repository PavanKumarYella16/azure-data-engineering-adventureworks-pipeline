# ADF current config (sanitized)
Factory ADW-Project-Data-Factory, ADW_Project, France Central. Git Azure DevOps main/adf_publish.
Pipeline: Incremental_GitHub_To_Bronze only (LookUp GitHub contents, Filter CSV, ForEach, Check/Validation file exists, Copy to bronze, Update manifest).
Trigger: Daily_Incremental_GitHub_To_Bronze schedule daily 06:00 Europe/Berlin Started.
Datasets: Bronze_Manifest_Dataset, DS_GitHub_Raw_File, DS_GitHub_Repo_Contents, DS_HTTP_GitHub_Raw, DS_Incremental_Bronze_Sink.
Linked services: Key Vault reference, GitHub HTTP, adwproject ADLS Gen2 (secret values omitted).
Expressions: dynamic file name/path from ForEach item, manifest comparison to skip unchanged files.
