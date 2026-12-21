# Azure Data Engineering Pipeline — GitHub to ADLS Gen2

A metadata-driven Azure Data Factory pipeline that automatically discovers AdventureWorks CSV files in a private GitHub repository and loads them into the bronze layer of Azure Data Lake Storage Gen2.

Built by **Pavan Kumar Yella**, a Berlin-based aspiring Data Engineer.

## What this project does

Every day at **06:00 Europe/Berlin**, Azure Data Factory:

1. Calls the GitHub API to list the current files in the data folder.
2. Filters the response to CSV files only.
3. Loops through the files sequentially with a ForEach activity.
4. Downloads each CSV from GitHub Raw.
5. Writes it to `bronze/Adventure_Data/` in ADLS Gen2, overwriting the previous version.

New CSV files are discovered automatically. Updated CSV files replace the older bronze copies. The current version performs a daily full refresh; incremental ingestion is the next enhancement.

## Architecture

```text
Private GitHub repository
        │
        │ GitHub API: list files
        ▼
Azure Data Factory
  Lookup → Filter → ForEach → Copy
        │                         ▲
        │                         │ GitHub Raw: CSV content
        ▼
ADLS Gen2
  bronze/Adventure_Data/*.csv

Azure Key Vault stores the GitHub authorization header.
Managed Identity is used for Azure service access.
Daily schedule trigger: 06:00 Europe/Berlin
```

## Azure services used

- Azure Data Factory
- Azure Data Lake Storage Gen2
- Azure Key Vault
- Managed Identity
- GitHub API and GitHub Raw

## Pipeline activities

| Activity | Purpose |
|---|---|
| `LookUpGitActivity` | Gets the current GitHub folder file list |
| `Filter_CSV_Files` | Keeps only CSV files |
| `ForEachGitActivity` | Processes files sequentially |
| `DynamicCopyActivity_All_Files_AtOneGo` | Copies each CSV into bronze |

## Parameterized datasets

- `DS_GitHub_FileList_JSON` — GitHub API file-list dataset
- `DS_GitHub_Dynamic` — dynamic GitHub Raw CSV source
- `DS_Sink_Dynamic` — dynamic ADLS Gen2 bronze sink

## Result

- 10 AdventureWorks CSV files loaded successfully
- Files stored together in `bronze/Adventure_Data/`
- Daily trigger created and started
- Secrets kept in Azure Key Vault, not in code or GitHub

## Screenshots

### Dynamic pipeline

![Dynamic Azure Data Factory pipeline](images/01-dynamic-adf-pipeline.png)

### Bronze layer output

![Ten CSV files in bronze Adventure_Data](images/02-bronze-adventure-data.png)

### Daily trigger

![Daily schedule trigger started](images/03-daily-trigger-started.png)

### Linked services

![Linked services](images/04-linked-services.png)

## Documentation

- [Step-by-step replication guide](docs/step-by-step-replication-guide.md)
- [Implementation notes](docs/implementation-notes.md)
- [ADF configuration reference](adf/pipeline-configuration.json)
- [Python alternative](python/README.md)

## Security

- The source data repository remains private.
- The GitHub token is stored only in Azure Key Vault.
- No token, password, storage key, or connection string is included in this repository.
- Azure Data Factory uses Managed Identity for Key Vault and ADLS access.

## Current limitation

The pipeline currently copies every CSV file on every run. It handles new and updated files, but unchanged files are not skipped yet. Files deleted or renamed in GitHub are not automatically deleted from bronze.

## Next steps

- Incremental ingestion using GitHub file `sha` values and a saved manifest
- Monitoring and failure alerts
- Data-quality checks
- Silver and gold layers for transformation and analytics
- Power BI reporting

## Skills demonstrated

Azure Data Factory, ADLS Gen2, parameterized datasets, linked services, pipeline orchestration, scheduling, GitHub API, secure credential management, bronze-layer ingestion, SQL, and Python.
