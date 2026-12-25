# Azure Data Factory: Automatic GitHub CSV Ingestion to ADLS Gen2

**Project:** AdventureWorks Data Engineering portfolio  
**Date started:** 21 December 2026  
**Status:** Built, published, debug run succeeded, bronze verified on 21 December 2026  
**Goal:** Automatically discover CSV files in a private GitHub folder, copy new files to ADLS Gen2 bronze, and overwrite existing bronze files when GitHub data changes.

> This document records the design and every implementation step. It does not contain passwords, one-time codes, GitHub tokens, storage keys, connection strings, or secret values.

---

## 1. Final architecture

```text
Private GitHub repository
PavanKumarYella16/Adventure-Works-Data
Branch: main
Folder: Adventure works Data
        |
        | GitHub API: list current files
        v
LookUpGitActivity
        |
        | Keep only real CSV files
        v
Filter_CSV_Files
        |
        | Loop one file at a time
        v
ForEachGitActivity (Sequential)
        |
        | Raw GitHub: download actual CSV content
        v
Copy activity
        |
        v
ADLS Gen2 storage: adventureworksstoragea
Container: bronze
Path: bronze/Adventure_Data/<file-name>.csv
```

Example output:

```text
bronze/Adventure_Data/AdventureWorks_Calendar.csv
bronze/Adventure_Data/AdventureWorks_Customers.csv
bronze/Adventure_Data/AdventureWorks_Sales_2015.csv
```

### Why automatic discovery?

The YouTube reference project uses a manually maintained `parameters/git.json` file. That method copies listed files, but a newly added GitHub file is not discovered until `git.json` is edited.

This project instead asks the GitHub API for the current folder contents on every pipeline run. Therefore:

- a new CSV file is discovered on the next run;
- an updated CSV file is copied again and overwrites the bronze version;
- no manual file-name list is required;
- daily schedule trigger makes runs automatic in time.

Known limitation: deleting or renaming a file in GitHub does not automatically delete the old bronze copy. Cleanup logic would be a later enhancement.

---

## 2. Azure resources

| Resource | Name | Purpose |
|---|---|---|
| Data Factory | `Adventure-Works-Project-Data-Factory` | Pipeline orchestration |
| Storage account | `adventureworksstoragea` | ADLS Gen2 destination |
| Container | `bronze` | Raw CSV landing zone |
| Key Vault | `AdventureWorksData` | Stores GitHub authorization secret |
| Key Vault secret name | `github-auth-header-v2` | Bearer authorization header value; value is never documented |

Cost guardrail: this is an Azure for Students account. Existing resources are reused. No Databricks, Synapse, Power BI, new storage account, or other expensive service is created for this ingestion step.

---

## 3. Linked services

### Step 3.1 — `LS_KeyVault`

**Why:** Data Factory needs a secure connection to Azure Key Vault so it can read the GitHub authorization secret without the token being typed into pipeline code.

**Configuration:**

- Type: Azure Key Vault
- Key Vault: `AdventureWorksData`
- Authentication: System-assigned managed identity
- Key Vault access policy: Data Factory has secret **Get** and **List** permission

**Success check:** Test connection succeeds.

### Step 3.2 — GitHub API linked service

**Exact name:**

```text
LS_GitHub_API_HTTP_Linked_Service_Only_To_Find_Files_List_on_GitHub
```

**Why:** The GitHub API returns file metadata such as `name`, `path`, `size`, `sha`, and `type`. This is the automatic discovery door. It does not return CSV rows.

**Configuration:**

- Type: HTTP
- Base URL: `https://api.github.com/`
- Authentication type: Anonymous
- Auth header name: `Authorization`
- Auth header value source: Azure Key Vault linked service `LS_KeyVault`
- Secret name: `github-auth-header-v2`
- Secret version: Latest version

**Why Anonymous plus header?** ADF sends the real credential in the `Authorization` header. The token itself stays in Key Vault.

**Success check:** Dataset preview or Lookup output contains AdventureWorks file objects, not GitHub API root fields such as `current_user_url`.

### Step 3.3 — `LS_GitHub_Raw_HTTP`

**Why:** Raw GitHub returns the actual CSV file content. This is separate from the GitHub API, which returns JSON metadata.

**Verified live configuration:**

- Type: HTTP
- Expected Base URL: `https://raw.githubusercontent.com/PavanKumarYella16/Adventure-Works-Data/main/`
- Authentication type: Anonymous
- Auth header name: `Authorization`
- Auth header value source: `LS_KeyVault`, secret `github-auth-header-v2`, Latest version

**Important:** The Copy source expression must match this Base URL. Account, repository, and branch must not be duplicated.

**Success check:** Preview/download shows comma-separated CSV headers and rows.

### Step 3.4 — `LS_ADLS_Bronze`

**Why:** Data Factory needs a destination connection to the storage account.

**Configuration:**

- Type: Azure Data Lake Storage Gen2
- Storage account: `adventureworksstoragea`
- Authentication: System-assigned managed identity

**Success check:** Connection test succeeds and, more importantly, Copy can write a real file to `bronze`. Managed-identity write permission is only proven by an actual write.

---

## 4. Datasets and parameters

Parameter meaning: a parameter is an empty box in a reusable dataset template. The pipeline fills the box during each run.

### Step 4.1 — `DS_GitHub_FileList_JSON`

**Why:** This dataset tells Lookup where to ask GitHub for the current file list.

**Configuration:**

- Data store: HTTP
- Format: JSON
- Linked service: GitHub API linked service above
- Parameter: `relative_url`, type String, no default value
- Relative URL:

```text
@dataset().relative_url
```

- Import schema: None

**Value passed by Lookup:**

```text
repos/PavanKumarYella16/Adventure-Works-Data/contents/Adventure%20works%20Data?ref=main
```

`%20` is used because the folder name `Adventure works Data` contains spaces.

**Success check:** Output contains file objects with `name`, `path`, `size`, `sha`, and `type`.

### Step 4.2 — `DS_GitHub_Dynamic`

**Why:** One reusable CSV source dataset can download any current GitHub CSV file when the pipeline passes that file path.

**Configuration:**

- Format: DelimitedText / CSV
- Linked service: `LS_GitHub_Raw_HTTP`
- Parameter: `Parameter_Relative_Url`, type String
- Relative URL:

```text
@dataset().Parameter_Relative_Url
```

- Column delimiter: Comma
- Compression: No compression

**Success check:** For one file, preview shows real CSV columns and rows.

### Step 4.3 — `DS_Sink_Dynamic`

**Why:** One reusable ADLS sink dataset can write every CSV into the single `Adventure_Data` bronze folder with its real file name.

**Configuration:**

- Format: DelimitedText / CSV
- Linked service: `LS_ADLS_Bronze`
- Container: `bronze`
- Folder parameter: `P_Sink_Dynamic_Folders`
- File-name parameter: `Parameter_Sink_Dynamic_FileNames`
- File path pattern:

```text
bronze/@dataset().P_Sink_Dynamic_Folders/@dataset().Parameter_Sink_Dynamic_FileNames
```

- Column delimiter: Comma
- Compression: No compression

**Success check:** Bronze `Adventure_Data` contains all real-named CSV files with plausible sizes.

---

## 5. Pipeline activities

### Step 5.1 — Inventory before editing

**Why:** Reuse existing linked services, datasets, pipeline, ForEach, and Copy activity. Do not create duplicates or delete anything.

**Check:**

- exact pipeline name;
- linked-service names and Base URLs;
- dataset names, parameters, and expressions;
- whether Copy is inside `ForEachGitActivity`;
- first-row-as-header settings;
- unpublished changes.

**Result:** Completed; see Live build log in section 9.

### Step 5.2 — `LookUpGitActivity`

**Why:** Ask GitHub API which files exist in the data folder right now.

**Configuration:**

- Source dataset: `DS_GitHub_FileList_JSON`
- Dataset property `relative_url`:

```text
repos/PavanKumarYella16/Adventure-Works-Data/contents/Adventure%20works%20Data?ref=main
```

- First row only: unchecked
- Request method: `GET`
- Additional headers: empty
- Request body: empty
- Request timeout: `00:01:40`

**Why First row only is unchecked:** The pipeline needs the complete array of file objects, not only the first file.

**Success check:** Lookup output `value` is an array containing AdventureWorks CSV file objects. It must not contain API root fields such as `current_user_url`.

**Result:** Completed; see Live build log in section 9.

### Step 5.3 — `Filter_CSV_Files`

**Why:** The GitHub folder response may contain non-CSV items or folders. Filter keeps only real CSV files.

**Dependency:** LookUp On-success → Filter.

**Items expression:**

```text
@activity('LookUpGitActivity').output.value
```

**Condition expression:**

```text
@and(equals(item().type, 'file'), endsWith(toLower(item().name), '.csv'))
```

**Success check:** Filter output contains the current CSV files. At project start this was 10 files.

**Result:** Completed; see Live build log in section 9.

### Step 5.4 — `ForEachGitActivity`

**Why:** Copy must run once for each discovered CSV file.

**Dependency:** Filter On-success → ForEach.

**Configuration:**

- Sequential: ON
- Items expression:

```text
@activity('Filter_CSV_Files').output.value
```

**Why Sequential:** Files are processed one by one in list order, making monitoring and debugging easier.

**Success check:** ForEach iteration count equals Filter CSV count.

**Result:** Completed; see Live build log in section 9.

### Step 5.5 — Copy activity inside ForEach

**Why:** Download the current CSV from Raw GitHub and write it to bronze, overwriting the previous version.

**Source dataset:** `DS_GitHub_Dynamic`

If Raw linked-service Base URL is:

```text
https://raw.githubusercontent.com/PavanKumarYella16/Adventure-Works-Data/main/
```

then source parameter expression is:

```text
Parameter_Relative_Url = @replace(item().path, ' ', '%20')
```

**Sink dataset:** `DS_Sink_Dynamic`

```text
P_Sink_Dynamic_Folders = @'Adventure_Data'
Parameter_Sink_Dynamic_FileNames = @item().name
```

**Mapping:** Empty / no fixed schema, because the AdventureWorks CSV files have different columns and each file should be copied as-is.

**Header check:** Inspect first-row-as-header settings before running so CSV headers are not dropped or altered.

**Success check:** Every Copy iteration succeeds and files in `bronze/Adventure_Data` have plausible, different sizes.

**Result:** Completed; see Live build log in section 9.

### Step 5.6 — Validate

**Why:** ADF checks activity dependencies, dataset references, and expressions before publishing.

**Success check:** Validation reports no errors.

**Result:** Completed; see Live build log in section 9.

### Step 5.7 — Publish all

**Why:** Debug and scheduled runs must use the saved pipeline definition.

**Success check:** Publish completes without error and unpublished-change indicators clear.

**Result:** Completed; see Live build log in section 9.

### Step 5.8 — Debug run

**Why:** Prove the complete flow with real GitHub data while controlling student-credit use.

**Success checks:**

1. Lookup returns current file list, not API root JSON.
2. Filter returns only CSV files.
3. ForEach runs sequentially for each CSV.
4. Every Copy succeeds.
5. Bronze `Adventure_Data` contains all CSV files.
6. File sizes are plausible and not identical tiny JSON files.
7. Preview/download of `AdventureWorks_Calendar.csv` shows real comma-separated headers and rows.

**Result:** Completed; see Live build log in section 9.

---

## 6. Current known source files

At project start, the GitHub data folder contained:

1. `AdventureWorks_Calendar.csv`
2. `AdventureWorks_Customers.csv`
3. `AdventureWorks_Product_Categories.csv`
4. `AdventureWorks_Product_Subcategories.csv`
5. `AdventureWorks_Products.csv`
6. `AdventureWorks_Returns.csv`
7. `AdventureWorks_Sales_2015.csv`
8. `AdventureWorks_Sales_2016.csv`
9. `AdventureWorks_Sales_2017.csv`
10. `AdventureWorks_Territories.csv`

This list is documentation of the starting state only. The pipeline does not depend on it.

---

## 7. Security model

- GitHub repository remains private.
- GitHub token is stored as a Bearer authorization header in Azure Key Vault.
- Data Factory reads the secret through managed identity and Key Vault Get/List permission.
- ADLS access uses Data Factory managed identity rather than a copied storage account key.
- Secrets are never written in pipeline expressions, documentation, screenshots, or GitHub.

---

## 8. Troubleshooting notes

| Symptom | Likely meaning | Check |
|---|---|---|
| Lookup output contains `current_user_url` | ADF called only `https://api.github.com/` | `relative_url` value is empty or not saved |
| HTTP 401 / 403 | Authorization problem | Key Vault secret reference and GitHub token permission/expiry |
| HTTP 404 | Wrong URL/path | Base URL duplication, branch, `%20`, folder and file spelling |
| Lookup `BadRequest` with null message | ADF definition problem | Inspect exact pipeline/dataset code for empty strings such as `"requestTimeout": ""` |
| Sink authorization error | Managed identity may lack write permission | Exact Copy error and storage role assignment |
| Green tick but wrong data | Connection success does not prove correct content | Preview real file names, sizes, headers, and rows |

---

## 9. Live build log

The chronological live Azure step log will be added here after the browser build finishes. Each entry will record:

- step number;
- screen/object;
- why;
- exact setting or expression verified/entered;
- result and success evidence;
- error and correction, if any.

### Live log — 21 December 2026, 21:56–22:13 Europe/Berlin

1. **Azure sign-in** — Signed in through secure flow with MFA as Pavan Kumar Yella, Azure for Students. Password and one-time code are intentionally not documented. Portal showed `Adventure-Works-Project-Data-Factory`, `adventureworksstoragea`, and `AdventureWorksData`.
2. **Open Data Factory Studio** — Data Factory overview → Launch studio → Author. Why: inventory before changes. Result: Factory Resources loaded.
3. **Factory inventory** — Pipelines: 1, `Dynamic_Pipeline_GitHubToBronze`. Datasets initially: 3 only — `DS_Git_Parameters`, `DS_GitHub_Dynamic`, `DS_Sink_Dynamic`. `DS_GitHub_FileList_JSON` did not exist yet, so it needed creation. Other names were reused.
4. **Existing pipeline inventory** — Canvas/code showed exact activity spelling `LookUpGitActivity` → `ForEachGitActivity`; Copy `DynamicCopyActivity_All_Files_AtOneGo` inside ForEach; ForEach sequential; Lookup used manual `DS_Git_Parameters`; Copy expressions used `@item().Parameter_Relative_Url`, `@item().P_Sink_Dynamic_Folders`, and `@item().Parameter_Sink_Dynamic_FileNames`; sink `quoteAllText=true`; pipeline Array parameter `Parameter_Files` existed. No Filter activity existed.
5. **`DS_Git_Parameters` inventory** — JSON dataset, `LS_ADLS_Bronze`, container `parameters`, file `git.json`. This was the old manual list. It was left in place and not deleted, but pipeline no longer uses it.
6. **`DS_GitHub_Dynamic` inventory** — DelimitedText CSV, `LS_GitHub_Raw_HTTP`, Base URL `https://raw.githubusercontent.com/PavanKumarYella16/Adventure-Works-Data/main/`, Relative URL `@dataset().Parameter_Relative_Url`, First row as header checked, comma, no compression, UTF-8. Result: correct, unchanged.
7. **`DS_Sink_Dynamic` inventory** — DelimitedText CSV, `LS_ADLS_Bronze`, path `bronze/@dataset().P_Sink_Dynamic_Folders/@dataset().Parameter_Sink_Dynamic_FileNames`, First row as header checked, comma, no compression. Result: correct, unchanged. Source and sink both treat first row as header, so headers are preserved.
8. **Linked-services inventory** — Four linked services verified: `LS_ADLS_Bronze` to `adventureworksstoragea` with system-assigned managed identity; GitHub API HTTP linked service to `https://api.github.com/` with Anonymous auth and Authorization header from `LS_KeyVault` secret `github-auth-header-v2` Latest; `LS_GitHub_Raw_HTTP` to repo Raw Base URL with same Key Vault header; `LS_KeyVault` to `AdventureWorksData` with system-assigned managed identity. No secret or access-policy change was made.
9. **Create `DS_GitHub_FileList_JSON`** — Add new resource → Dataset → HTTP → JSON. Name `DS_GitHub_FileList_JSON`; linked service `LS_GitHub_API_HTTP_Linked_Service_Only_To_Find_Files_List_on_GitHub`. Result: dataset created, unpublished; dataset count became 4.
10. **Add dataset parameter** — Parameters → New: `relative_url`, String, no default. Why: Lookup passes folder path at run time.
11. **Bind Relative URL** — Connection Relative URL set to `@dataset().relative_url`; Base URL `https://api.github.com/`; compression None; encoding UTF-8. Result: field committed.
12. **Edit pipeline definition** — Preserved existing exact names and set: `LookUpGitActivity` Lookup with `DS_GitHub_FileList_JSON`, `relative_url=repos/PavanKumarYella16/Adventure-Works-Data/contents/Adventure%20works%20Data?ref=main`, First row only false, GET, timeout `00:01:40`, no extra headers/body; new `Filter_CSV_Files` depending on Lookup success, Items `@activity('LookUpGitActivity').output.value`, Condition `@and(equals(item().type, 'file'), endsWith(toLower(item().name), '.csv'))`; `ForEachGitActivity` depending on Filter success, Items `@activity('Filter_CSV_Files').output.value`, Sequential true; Copy inside ForEach with source `Parameter_Relative_Url=@replace(item().path, ' ', '%20')`, sink folder `@replace(item().name, '.csv', '')`, sink file `@item().name`, no fixed mapping. Manual `Parameter_Files` pipeline parameter was removed. Canvas showed Lookup → Filter → ForEach with Copy inside; Publish all showed 2 changes.
13. **Verify Lookup Settings in UI** — Source dataset, full `relative_url`, First row only unchecked, GET, empty headers/body, timeout `00:01:40` all verified.
14. **Lookup Preview data** — Preview returned GitHub file objects such as `AdventureWorks_Calendar.csv` with path `Adventure works Data/AdventureWorks_Calendar.csv` and type `file`. No `current_user_url` API-root response. Result: GitHub auth and relative URL work.
15. **Validate and publish** — Validation passed with no errors. Publish dialog listed edited `Dynamic_Pipeline_GitHubToBronze` and new `DS_GitHub_FileList_JSON`. Result: successfully published.
16. **First debug run error** — Lookup and Filter succeeded, but Copy failed with: `QuoteAllText cannot be set to false for Copy currently.` Cause: build edit had changed sink `quoteAllText` to false; original value was true. Remaining failing iterations were cancelled to avoid repeated purposeless runs.
17. **Correction** — Pipeline code changed `"quoteAllText": false` back to `"quoteAllText": true`. Publish all showed 1 change.
18. **Validate and publish correction** — Validation passed; only edited pipeline published successfully.
19. **Corrected debug run** — Pipeline status **Succeeded**. Run ID `e433707d-5f90-4b08-a979-f70780f08f50`. Output showed 13 items: Lookup succeeded, Filter succeeded, sequential ForEach succeeded, and 10 Copy activities succeeded. Integration runtime: AutoResolveIntegrationRuntime, France Central. Managed-identity bronze write works; no storage key or role change needed.
20. **Filter output verification** — `ItemsCount=10`, `Filtered=10`. Files were Calendar, Customers, Product_Categories, Product_Subcategories, Products, Returns, Sales_2015, Sales_2016, Sales_2017, and Territories CSVs, each type `file` under `Adventure works Data/`.
21. **Bronze layout verification** — Storage browser showed all 10 per-file folders in `bronze`: `AdventureWorks_Calendar`, `AdventureWorks_Customers`, `AdventureWorks_Product_Categories`, `AdventureWorks_Product_Subcategories`, `AdventureWorks_Products`, `AdventureWorks_Returns`, `AdventureWorks_Sales_2015`, `AdventureWorks_Sales_2016`, `AdventureWorks_Sales_2017`, `AdventureWorks_Territories`.
22. **Calendar CSV content verification** — `bronze/AdventureWorks_Calendar/AdventureWorks_Calendar.csv`, 9.72 KiB, modified 21/12/2026 22:07:59. Content header `Date`, followed by rows beginning `1/1/2015`, `1/2/2015`, `1/3/2015`. Real CSV data, not JSON.
23. **Customers size spot-check** — `AdventureWorks_Customers.csv`, 1.87 MiB, modified 21/12/2026 22:08:18, Block blob, Hot inferred. Plausible size matching GitHub source.

### Correction log — one bronze folder, 21 December 2026, 22:15–22:20 Europe/Berlin

Pavan corrected the layout: bronze should have one folder with all files inside, not multiple per-file folders.

1. **Confirm starting state** — Pipeline canvas showed Lookup → Filter → ForEach, previous run succeeded, no pending publish changes.
2. **Locate old sink expression** — Pipeline code showed `P_Sink_Dynamic_Folders=@replace(item().name, '.csv', '')` and `Parameter_Sink_Dynamic_FileNames=@item().name`.
3. **Change folder expression** — Replaced only folder expression with `@'Adventure_Data'`. File-name expression and automatic discovery settings stayed unchanged.
4. **Apply change** — Publish all showed 1 pending change.
5. **Validate** — Validation passed with no errors.
6. **Publish** — Edited pipeline published successfully.
7. **Debug run** — Pipeline succeeded, run ID `edb32d0e-6b3b-4880-beb3-f4a8b5b2efb6`; Lookup, Filter, sequential ForEach, and Copy iterations succeeded.
8. **Bronze refresh** — Bronze showed 11 items: new `Adventure_Data` plus 10 old per-file folders. Nothing deleted.
9. **Old folders still present** — `AdventureWorks_Calendar`, `AdventureWorks_Customers`, `AdventureWorks_Product_Categories`, `AdventureWorks_Product_Subcategories`, `AdventureWorks_Products`, `AdventureWorks_Returns`, `AdventureWorks_Sales_2015`, `AdventureWorks_Sales_2016`, `AdventureWorks_Sales_2017`, `AdventureWorks_Territories`.
10. **Verify one-folder contents** — `bronze/Adventure_Data` showed all 10 CSVs: Calendar 9.72 KiB, Customers 1.87 MiB, Product_Categories 83 B, Product_Subcategories 637 B, Products 56.76 KiB, Returns 33.78 KiB, Sales_2015 115.81 KiB, Sales_2016 1.03 MiB, Sales_2017 1.26 MiB, Territories 400 B.
11. **Content spot-check** — `bronze/Adventure_Data/AdventureWorks_Calendar.csv` header `Date`, rows from `1/1/2015`; real CSV confirmed.

### Cleanup log — delete old per-file folders, 21 December 2026, 22:22 Europe/Berlin

Pavan explicitly approved deleting the old 10 folders.

1. **Verify `Adventure_Data` before deletion** — Storage browser showed all 10 CSVs with expected sizes.
2. **Select only old folders** — Bronze root showed 11 items. Exactly 10 old `AdventureWorks_*` folders were selected; `Adventure_Data` was left unchecked.
3. **Confirm deletion** — Azure dialog asked to delete 10 items and contents, with restore available for 6 days. Confirmed OK.
4. **Deletion result** — Azure reported successfully deleted 10 items. Bronze root changed to 1 item: `Adventure_Data`.
5. **Refresh verification** — Bronze still showed only `Adventure_Data`; none of the old folders remained.
6. **Verify files after deletion** — `bronze/Adventure_Data` still showed all 10 CSVs with same sizes/timestamps.

### Schedule trigger log — 21 December 2026, 22:23–22:25 Europe/Berlin

Pavan chose a daily schedule trigger.

1. **Confirm starting state** — Pipeline showed Lookup → Filter → ForEach, Trigger count 0, no pending publish changes.
2. **Create trigger** — Add trigger → New/Edit → Choose trigger → New.
3. **Name/type/time zone/start** — Name `Daily_GitHub_To_Bronze`; Type Schedule; Time zone `(UTC+1:00) Amsterdam, Berlin, Bern, Rome, Stockholm, Vienna`; Start trigger on creation checked. UI start field showed UTC `12/22/2026, 5:00:00 AM`, labelled `Tue Dec 22 2026 06:00:00 GMT+0100`, meaning 22 December 2026 06:00 Berlin.
4. **Recurrence** — Every 1 Day(s).
5. **Execution time** — Advanced recurrence Hours 6, Minutes 0; UI showed Schedule execution times 06:00. No end date.
6. **Attach trigger** — Trigger Run Parameters said pipeline has no parameters; confirmed OK. Pipeline showed Trigger (1), Publish all 1 pending change.
7. **Validate** — Validation passed with no errors.
8. **Publish** — New trigger published successfully; no pending changes remained.
9. **Verify trigger list** — Manage → Triggers showed 1 item: `Daily_GitHub_To_Bronze`, Schedule, Status Started, Related 1.
10. **Verify details after publish** — Start 22 Dec 2026 06:00 Berlin, daily recurrence, Hours 6, Minutes 0, no end date, Status Started.

First/next run: **22 December 2026 at 06:00 Europe/Berlin**, then daily at 06:00 Berlin. Pipeline was not manually run when trigger was added.

### Unused-resource audit and cleanup log — 21 December 2026, 22:28–22:32 Europe/Berlin

Audit found only three Azure resources in the project resource group: Data Factory, storage account, and Key Vault. ADF had 1 pipeline, 4 datasets, 0 data flows, 0 Power Query, 1 trigger, 4 linked services, and AutoResolveIntegrationRuntime. Storage had containers `$logs`, `bronze`, and `parameters`. Key Vault had one enabled secret, `github-auth-header-v2`, no keys, and no certificates.

Verified unused items were dataset `DS_Git_Parameters`, file `parameters/git.json`, and then-empty `parameters` container. Pavan approved deleting all three.

1. Deleted `DS_Git_Parameters`; datasets dropped from 4 to 3.
2. Published dataset deletion successfully.
3. Deleted `parameters/git.json`; container became empty. Azure said file restorable for 6 days.
4. Deleted `parameters` container; containers became `$logs` and `bronze` only. Azure said container restorable within 7 days.
5. Verified `bronze/Adventure_Data` still contains all 10 CSVs.
6. Validated pipeline successfully without running it.
7. Verified trigger `Daily_GitHub_To_Bronze` still Started.
8. Verified all 4 linked services remain; `LS_ADLS_Bronze` Related dropped from 2 to 1 after unused dataset removal.

Final clean state: 1 pipeline, 3 used datasets, 4 linked services, 1 daily trigger, containers `$logs` + `bronze`, and `bronze/Adventure_Data` with 10 CSVs.

---

## 10. Next enhancements after ingestion is verified

1. Monitor first scheduled run and add failure alerts.
2. Add monitoring and failure alerts.
3. Save latest and dated GitHub file-list manifests in bronze.
4. Convert the current daily full refresh to incremental file-level ingestion: compare GitHub `sha` values with the saved manifest, copy only new CSV files and existing CSV files whose data has changed, and skip unchanged files. A changed CSV is still recopied as a whole file unless row-level change detection is added later.
5. Add cleanup logic for deleted/renamed GitHub files only with explicit approval.
6. Build silver/gold transformations.
7. Add architecture diagram and portfolio README.

### Whole-subscription unwanted-services audit — 21 December 2026, 22:34–22:35 Europe/Berlin

Audit only; nothing deleted, changed, or run.

- Visible subscriptions: 1, Azure for Students, Active.
- Resource groups: 1, `Resource_Group_Adventure_Works_Data_Engineering_Project`, France Central.
- All resources: exactly 3 — Data Factory `Adventure-Works-Project-Data-Factory`, Key Vault `AdventureWorksData`, storage `adventureworksstoragea`.
- No VM, Databricks, Synapse, SQL, App Service, AKS, Event Hubs, or other always-on/expensive service exists.
- ADF: 1 pipeline, 3 datasets, 4 linked services, 1 Started trigger, AutoResolveIntegrationRuntime.
- Storage containers: `$logs` and `bronze` only.
- Key Vault: one enabled secret `github-auth-header-v2`, no keys/certificates.
- December 2026 Cost Analysis: actual €0.11, forecast €0.21, budget none. By service: Data Factory €0.10, Storage <€0.01, Key Vault <€0.01, Bandwidth €0.00, SQL Database €0.00. Older December resource groups in cost history no longer exist in All resources.
- Unwanted active candidate: none. Optional improvement: create a cost budget/alert.
> Documentation v3.0 (25 Dec 2026): Current state is in docs/current-state.md. Main resource group ADW_Project; only Incremental_GitHub_To_Bronze with daily trigger; Databricks ADW_Project_Databricks inside ADW_Project; old Databricks RG deleted; DatsSet_List_Checking deleted; silver pending; original RG pending deletion after trigger check. Below is historical.

