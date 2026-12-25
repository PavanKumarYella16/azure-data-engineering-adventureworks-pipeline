# Python alternative

Before completing the Azure Data Factory automation, the same ingestion was prototyped locally with Python and VS Code.

The Python version:

1. Lists CSV files through the GitHub API.
2. Downloads each file.
3. Uploads the files to the ADLS Gen2 bronze container.

Local secrets belong in `.env`, which must never be committed. See `.env.example` for variable names only.

The production-style scheduled implementation in this project is Azure Data Factory.

Current (2026-12-25): ADF Incremental_GitHub_To_Bronze uses bronze/manifest/manifest.json to skip unchanged files; Databricks notebook in ../databricks/.

