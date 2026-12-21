# Complete Step-by-Step Guide: Automatic GitHub CSV Ingestion with Azure Data Factory

**Goal:** Every day, Azure Data Factory automatically finds current CSV files in a private GitHub folder, downloads each file, and writes the latest version to ADLS Gen2 bronze.

**Final flow:**

```text
Daily trigger
→ Lookup asks GitHub API for current file list
→ Filter keeps CSV files
→ ForEach loops one file at a time
→ Copy downloads Raw CSV
→ bronze/Adventure_Data/<file-name>.csv
```

> Security rule: never put GitHub token, password, storage key, or connection string in this document, pipeline code, screenshots, README, or GitHub. Token belongs only in Azure Key Vault.

---

## 0. Values used in current project

| Item | Exact value |
|---|---|
| Azure subscription | Azure for Students |
| Region | France Central |
| Resource group | `Resource_Group_Adventure_Works_Data_Engineering_Project` |
| Data Factory | `Adventure-Works-Project-Data-Factory` |
| Storage account | `adventureworksstoragea` |
| Key Vault | `AdventureWorksData` |
| Key Vault secret name | `github-auth-header-v2` |
| GitHub owner | `PavanKumarYella16` |
| GitHub repository | `Adventure-Works-Data` |
| Repository visibility | Private |
| Branch | `main` |
| GitHub data folder | `Adventure works Data` |
| Bronze container | `bronze` |
| Bronze folder | `Adventure_Data` |
| Pipeline | `Dynamic_Pipeline_GitHubToBronze` |
| Trigger | `Daily_GitHub_To_Bronze` |
| Trigger time | Every day 06:00 Europe/Berlin |

For a replica/dev copy, keep ADF internal names the same if possible, but Azure resource names must be new. Example:

```text
Resource group: RG_AdventureWorks_Dev
Data Factory: Adventure-Works-Data-Factory-Dev
Storage account: adventureworksdev<unique-number>
Key Vault: AdventureWorksDataDev
Secret name: github-auth-header
```

Storage account, Key Vault, and Data Factory names must be globally unique where Azure requires it.

---

## 1. Prepare GitHub first

### Why first?

ADF needs a source folder and read permission. Without GitHub token, private repository files cannot be listed or downloaded.

### Step 1.1 — Confirm repository structure

Repository:

```text
PavanKumarYella16/Adventure-Works-Data
Branch: main
Folder: Adventure works Data
```

CSV files are directly inside that folder. Current pipeline reads top-level files only; it does not recursively read subfolders.

### Step 1.2 — Create fine-grained GitHub token

In GitHub:

1. Open profile picture → **Settings**.
2. Open **Developer settings**.
3. Open **Personal access tokens → Fine-grained tokens**.
4. Click **Generate new token**.
5. Token name example: `ADF-AdventureWorks-ReadOnly`.
6. Expiration: choose a controlled period, for example 90 days.
7. Repository access: **Only select repositories**.
8. Select only `Adventure-Works-Data`.
9. Repository permissions:
   - **Contents: Read-only**
   - Metadata is normally included automatically.
10. Generate token and copy it immediately.

Do not share token in chat or screenshot.

### Success check

Token exists and has read-only access only to the required repository.

---

## 2. Create Azure resource group

### Why?

Resource group is one box containing all project resources. It makes cost checking, cleanup, and replication easier.

### Steps

1. Azure Portal → search **Resource groups**.
2. Click **Create**.
3. Subscription: **Azure for Students**.
4. Resource group name: use current or replica name.
5. Region: **France Central**.
6. Review + create → Create.

### Success check

Resource group exists and is empty before adding resources.

---

## 3. Create ADLS Gen2 storage account

### Why?

Storage account is destination data lake. Bronze container stores raw CSV files exactly as received.

### Steps

1. Azure Portal → search **Storage accounts**.
2. Click **Create**.
3. Basics:
   - Subscription: Azure for Students
   - Resource group: project resource group
   - Storage account name: globally unique, lowercase letters/numbers only
   - Region: France Central
   - Performance: Standard
   - Redundancy: Locally-redundant storage (LRS) for low-cost practice
4. Advanced:
   - **Enable hierarchical namespace: checked** — this makes it ADLS Gen2.
   - Access tier: Hot
5. Networking/security: use defaults suitable for practice; do not expose anonymous public blob access.
6. Review + create → Create.

### Success check

Storage account opens and shows Data Lake Storage features/containers.

---

## 4. Create bronze container

### Why?

Container is top-level folder area in storage. `bronze` means raw landing zone.

### Steps

1. Open storage account.
2. Left menu → **Containers** or Storage browser → Blob containers.
3. Click **+ Container**.
4. Name:

```text
bronze
```

5. Public access level: **Private**.
6. Create.

Do not manually create `Adventure_Data` folder. ADF Copy creates folder path when writing first file.

### Success check

Containers list shows `bronze`, Private, Available. Azure may also show system `$logs` later; keep it.

---

## 5. Create Azure Key Vault

### Why?

Key Vault is safe box for GitHub authorization secret. ADF reads secret at runtime; token is not stored in pipeline.

### Steps

1. Azure Portal → search **Key vaults**.
2. Click **Create**.
3. Basics:
   - Subscription: Azure for Students
   - Resource group: project resource group
   - Key vault name: globally unique
   - Region: France Central
   - Pricing tier: Standard
4. Access configuration:
   - Current project uses **Vault access policy**.
   - For a new production design, Azure RBAC is also possible, but then permissions differ. Do not mix instructions.
5. Networking: default for practice.
6. Review + create → Create.

### Success check

Key Vault exists. No secret yet.

---

## 6. Create Data Factory

### Why?

Data Factory is manager/orchestrator. It runs Lookup, Filter, ForEach, Copy, and schedule trigger.

### Steps

1. Azure Portal → search **Data factories**.
2. Click **Create**.
3. Basics:
   - Subscription: Azure for Students
   - Resource group: project resource group
   - Name: globally unique
   - Region: France Central
   - Version: V2
4. Git configuration: Configure later for first build, or connect Git if portfolio version control is ready.
5. Networking: default public endpoint for practice.
6. Review + create → Create.
7. Open Data Factory → **Launch studio**.

### Important identity note

Creating Data Factory also creates its system-assigned managed identity. This identity needs permission to Key Vault and storage.

### Success check

Data Factory Studio opens. Author page shows Pipelines, Datasets, Data flows, etc.

---

## 7. Give Data Factory permission to Key Vault

### Why?

ADF must read GitHub secret from Key Vault. Permission must exist before linked-service test can fully work.

### Steps — Vault access policy model

1. Open Key Vault.
2. Left menu → **Access policies**.
3. Click **Create**.
4. Secret permissions:
   - **Get**
   - **List**
5. Key permissions: none needed.
6. Certificate permissions: none needed.
7. Principal: select the Data Factory managed identity/application with Data Factory name.
8. Review + create → Create.

### Success check

Access policies list shows Data Factory with Secret permissions **Get, List**.

Do not remove your own admin access policy; you need it to manage secrets.

---

## 8. Give Data Factory permission to write bronze

### Why?

Linked service connection test is not enough. ADF identity needs data-plane write permission to upload/overwrite CSV files.

### Recommended role

Assign **Storage Blob Data Contributor** to Data Factory managed identity at storage-account or bronze-container scope.

### Steps

1. Open storage account, or open `bronze` container.
2. Left menu → **Access control (IAM)**.
3. Click **Add → Add role assignment**.
4. Role: **Storage Blob Data Contributor**.
5. Assign access to: **Managed identity**.
6. Select Data Factory managed identity.
7. Review + assign.

Wait a few minutes for permission propagation if first Copy fails with authorization error.

### Success check

Role assignment exists. Real proof is successful Copy writing a file.

> Current project already proved managed-identity bronze write works. Do not change its working permission without checking existing assignments first.

---

## 9. Save GitHub authorization secret in Key Vault

### Why?

GitHub expects header:

```text
Authorization: Bearer <token>
```

ADF linked service will read complete header value from Key Vault.

### Steps

1. Open Key Vault → **Secrets**.
2. Click **Generate/Import**.
3. Upload options: Manual.
4. Name for current project:

```text
github-auth-header-v2
```

For a fresh replica, `github-auth-header` is fine.

5. Secret value format:

```text
Bearer <paste GitHub token here>
```

Example shape only:

```text
Bearer github_pat_xxxxxxxxxxxxxxxxxxxx
```

6. Content type: leave blank or `text/plain`.
7. Enabled: Yes.
8. Create.

### Why `Bearer`?

`Bearer` tells GitHub the following value is an access token. Token alone may return 401 Unauthorized.

### Success check

Secrets list shows secret name and Enabled status. Never screenshot secret value.

---

## 10. Create linked services in ADF

Open Data Factory Studio → **Manage → Linked services → + New**.

Create in this order:

1. `LS_KeyVault`
2. GitHub API linked service
3. `LS_GitHub_Raw_HTTP`
4. `LS_ADLS_Bronze`

Why this order? GitHub linked services need `LS_KeyVault` to reference secret.

---

### Step 10.1 — `LS_KeyVault`

**Why:** Address-book entry telling ADF where safe box is.

Settings:

| Field | Value |
|---|---|
| Type | Azure Key Vault |
| Name | `LS_KeyVault` |
| Azure subscription | Azure for Students |
| Azure Key Vault | `AdventureWorksData` or replica vault |
| Authentication | System-assigned managed identity |

Click **Test connection**, then **Create**.

**Success:** Connection successful.

---

### Step 10.2 — GitHub API linked service

Current exact name:

```text
LS_GitHub_API_HTTP_Linked_Service_Only_To_Find_Files_List_on_GitHub
```

For replica, shorter name is acceptable:

```text
LS_GitHub_API_HTTP
```

But if replicating exactly, use current long name so expressions/documentation match.

**Why:** GitHub API returns file metadata: `name`, `path`, `size`, `sha`, `type`. It answers: “Which files exist now?” It does not return CSV rows.

Settings:

| Field | Value |
|---|---|
| Type | HTTP |
| Name | exact name above |
| Connect via integration runtime | AutoResolveIntegrationRuntime |
| Base URL | `https://api.github.com/` |
| Authentication type | Anonymous |
| Auth header name | `Authorization` |
| Auth header value | Azure Key Vault |
| Key Vault linked service | `LS_KeyVault` |
| Secret name | `github-auth-header-v2` |
| Secret version | Latest version |
| Server certificate validation | Enabled/default |

Why Anonymous? Real credential is sent separately in Authorization header from Key Vault.

Click **Test connection**, then **Create**.

**Success:** Connection successful. Later Lookup preview must show file objects, not `current_user_url`.

---

### Step 10.3 — `LS_GitHub_Raw_HTTP`

**Why:** Raw GitHub returns actual CSV content/rows. This is second GitHub door.

Settings:

| Field | Value |
|---|---|
| Type | HTTP |
| Name | `LS_GitHub_Raw_HTTP` |
| Connect via integration runtime | AutoResolveIntegrationRuntime |
| Base URL | `https://raw.githubusercontent.com/PavanKumarYella16/Adventure-Works-Data/main/` |
| Authentication type | Anonymous |
| Auth header name | `Authorization` |
| Auth header value | Azure Key Vault |
| Key Vault linked service | `LS_KeyVault` |
| Secret name | `github-auth-header-v2` |
| Secret version | Latest version |

Important: Base URL already contains owner/repository/branch. Copy source relative path must contain only folder/file path, otherwise URL duplicates and returns 404.

Click **Test connection**, then **Create**.

**Success:** Connection successful. Later CSV preview shows headers/rows.

---

### Step 10.4 — `LS_ADLS_Bronze`

**Why:** Destination connection to ADLS Gen2 storage.

Settings:

| Field | Value |
|---|---|
| Type | Azure Data Lake Storage Gen2 |
| Name | `LS_ADLS_Bronze` |
| Connect via integration runtime | AutoResolveIntegrationRuntime |
| Authentication type | System-assigned managed identity |
| Azure subscription | Azure for Students |
| Storage account name | `adventureworksstoragea` or replica storage |

Click **Test connection**, then **Create**.

**Success:** Connection successful. Write permission is proven later by Copy.

### Publish linked services

Click **Publish all** after creating linked services.

---

## 11. Create datasets

Dataset = reusable template describing data location/format. Parameter = empty box filled during pipeline run.

Create in this order:

1. `DS_GitHub_FileList_JSON`
2. `DS_GitHub_Dynamic`
3. `DS_Sink_Dynamic`

---

### Step 11.1 — `DS_GitHub_FileList_JSON`

**Why:** Lookup uses this dataset to ask GitHub API for current folder contents.

Create path:

```text
Author → Datasets → + → New dataset → HTTP → JSON
```

Settings:

| Field | Value |
|---|---|
| Name | `DS_GitHub_FileList_JSON` |
| Linked service | GitHub API linked service |
| Import schema | None |
| Compression type | None |
| Encoding | UTF-8 |

Parameters tab → New:

| Parameter | Type | Default value |
|---|---|---|
| `relative_url` | String | empty |

Connection tab:

| Field | Value |
|---|---|
| Base URL | `https://api.github.com/` from linked service |
| Relative URL | `@dataset().relative_url` |

Do not type folder path as default parameter value in final design. Lookup passes it during run.

**Success:** Dataset exists with one String parameter. Preview may be unavailable until parameter value is supplied/published; that alone is not failure.

---

### Step 11.2 — `DS_GitHub_Dynamic`

**Why:** One reusable CSV source template downloads any discovered GitHub CSV file.

Create path:

```text
Author → Datasets → + → New dataset → HTTP → DelimitedText
```

Settings:

| Field | Value |
|---|---|
| Name | `DS_GitHub_Dynamic` |
| Linked service | `LS_GitHub_Raw_HTTP` |
| Import schema | None |
| First row as header | Checked |
| Column delimiter | Comma `,` |
| Row delimiter | Auto/default |
| Quote character | Double quote `"` |
| Escape character | Backslash `\` |
| Compression type | None |
| Encoding | UTF-8 |

Parameters tab → New:

| Parameter | Type | Default value |
|---|---|---|
| `Parameter_Relative_Url` | String | empty |

Connection tab:

| Field | Value |
|---|---|
| Base URL | `https://raw.githubusercontent.com/PavanKumarYella16/Adventure-Works-Data/main/` |
| Relative URL | `@dataset().Parameter_Relative_Url` |

**Success:** Dataset exists. When previewing with a sample value such as `Adventure%20works%20Data/AdventureWorks_Calendar.csv`, preview should show CSV header/rows.

---

### Step 11.3 — `DS_Sink_Dynamic`

**Why:** One reusable destination template writes every CSV to same bronze folder with real file name.

Create path:

```text
Author → Datasets → + → New dataset → Azure Data Lake Storage Gen2 → DelimitedText
```

Settings:

| Field | Value |
|---|---|
| Name | `DS_Sink_Dynamic` |
| Linked service | `LS_ADLS_Bronze` |
| Import schema | None |
| First row as header | Checked |
| Column delimiter | Comma `,` |
| Row delimiter | Auto/default |
| Quote character | Double quote `"` |
| Escape character | Backslash `\` |
| Compression type | None |
| Encoding | UTF-8 |

Parameters tab → New two parameters:

| Parameter | Type | Default value | Meaning |
|---|---|---|---|
| `P_Sink_Dynamic_Folders` | String | empty | Bronze folder name |
| `Parameter_Sink_Dynamic_FileNames` | String | empty | CSV file name |

Connection/file path:

| Field | Value |
|---|---|
| File system/container | `bronze` |
| Directory | `@dataset().P_Sink_Dynamic_Folders` |
| File | `@dataset().Parameter_Sink_Dynamic_FileNames` |

Full path pattern:

```text
bronze/@dataset().P_Sink_Dynamic_Folders/@dataset().Parameter_Sink_Dynamic_FileNames
```

**Success:** Dataset exists with two String parameters.

### Publish datasets

Click **Publish all**.

---

## 12. Create pipeline

### Why?

Pipeline connects activities in correct order and passes values between them.

Create:

```text
Author → Pipelines → + → New pipeline
Name: Dynamic_Pipeline_GitHubToBronze
```

Pipeline parameters: **none**. Do not add manual `Parameter_Files`; that would break automatic discovery goal.

Add activities in this order:

1. Lookup
2. Filter
3. ForEach
4. Copy inside ForEach

Connect success arrows:

```text
LookUpGitActivity → Filter_CSV_Files → ForEachGitActivity
                                      └─ Copy inside
```

---

## 13. Configure Lookup activity

### Why first?

Lookup asks GitHub: “Which files are in data folder right now?” Every run gets fresh list.

Drag **Lookup** activity to canvas.

General tab:

| Field | Value |
|---|---|
| Name | `LookUpGitActivity` |
| Description | List current files in private GitHub data folder |
| Timeout | Default or `0.00:01:40` |
| Retry | 0 for learning; small retry can be added later |
| Secure output | Off unless sensitive metadata must be hidden |
| Secure input | Off |

Settings tab:

| Field | Value |
|---|---|
| Source dataset | `DS_GitHub_FileList_JSON` |
| First row only | Unchecked |
| Request method | `GET` |
| Additional headers | Empty |
| Request body | Empty |
| Request timeout | `00:01:40` |

Dataset properties:

| Dataset parameter | Value to pass |
|---|---|
| `relative_url` | `repos/PavanKumarYella16/Adventure-Works-Data/contents/Adventure%20works%20Data?ref=main` |

Full final URL ADF calls:

```text
https://api.github.com/repos/PavanKumarYella16/Adventure-Works-Data/contents/Adventure%20works%20Data?ref=main
```

Why `%20`? Folder name contains spaces; URL cannot safely contain literal spaces.

Why First row only unchecked? Pipeline needs complete array of file objects.

### Success check

Preview/debug Lookup output contains objects like:

```json
{
  "name": "AdventureWorks_Calendar.csv",
  "path": "Adventure works Data/AdventureWorks_Calendar.csv",
  "type": "file",
  "size": 9952,
  "sha": "..."
}
```

It must not contain `current_user_url`. If it does, `relative_url` value is empty/not passed.

---

## 14. Configure Filter activity

### Why?

GitHub folder may contain README, folders, or non-CSV files. Filter keeps only real CSV files.

Drag **Filter** activity. Connect Lookup success arrow to Filter.

General:

| Field | Value |
|---|---|
| Name | `Filter_CSV_Files` |

Settings:

Items:

```text
@activity('LookUpGitActivity').output.value
```

Condition:

```text
@and(equals(item().type, 'file'), endsWith(toLower(item().name), '.csv'))
```

Meaning:
- `item()` = current GitHub object being checked
- `item().type = file` removes folders
- name ending `.csv` keeps CSV only
- `toLower` also accepts `.CSV`

### Success check

Filter output count equals current CSV count. At start: 10.

---

## 15. Configure ForEach activity

### Why?

Copy must run once per discovered CSV file.

Drag **ForEach** activity. Connect Filter success arrow to ForEach.

General:

| Field | Value |
|---|---|
| Name | `ForEachGitActivity` |

Settings:

| Field | Value |
|---|---|
| Sequential | Checked / ON |
| Batch count | Not used when Sequential is ON |
| Items | `@activity('Filter_CSV_Files').output.value` |

Why Sequential? One file at a time, in list order. Easier monitoring/debugging and predictable credit use.

Inside ForEach, `item()` means current file object. Important keys:

| Key | Example | Used for |
|---|---|---|
| `item().name` | `AdventureWorks_Calendar.csv` | Bronze file name |
| `item().path` | `Adventure works Data/AdventureWorks_Calendar.csv` | Raw GitHub source path |
| `item().type` | `file` | Filter condition |
| `item().size` | `9952` | Verification/monitoring |
| `item().sha` | GitHub version hash | Future unchanged-file skipping |

### Success check

ForEach iteration count equals Filter CSV count.

---

## 16. Configure Copy activity inside ForEach

### Why?

Copy downloads actual CSV rows from Raw GitHub and writes latest file to bronze. Same file name overwrites previous bronze version.

Open ForEach activity → add **Copy data** inside it.

General:

| Field | Value |
|---|---|
| Name | `DynamicCopyActivity_All_Files_AtOneGo` |
| Timeout | Default |
| Retry | 0 for learning; later consider 1–2 for temporary network failures |

### Source tab

| Field | Value |
|---|---|
| Source dataset | `DS_GitHub_Dynamic` |
| Request method | `GET` |
| Additional headers | Empty |
| Request timeout | Default or `00:01:40` |

Dataset property:

| Dataset parameter | Expression |
|---|---|
| `Parameter_Relative_Url` | `@replace(item().path, ' ', '%20')` |

Example during Calendar iteration:

```text
item().path = Adventure works Data/AdventureWorks_Calendar.csv
Parameter_Relative_Url = Adventure%20works%20Data/AdventureWorks_Calendar.csv
Final Raw URL = https://raw.githubusercontent.com/PavanKumarYella16/Adventure-Works-Data/main/Adventure%20works%20Data/AdventureWorks_Calendar.csv
```

### Sink tab

| Field | Value |
|---|---|
| Sink dataset | `DS_Sink_Dynamic` |
| Copy behavior | None/default; do not flatten hierarchy |
| Quote all text | `true` |
| File extension | Preserve existing current value; do not change without testing |

Dataset properties:

| Dataset parameter | Expression |
|---|---|
| `P_Sink_Dynamic_Folders` | `@'Adventure_Data'` |
| `Parameter_Sink_Dynamic_FileNames` | `@item().name` |

Example output:

```text
bronze/Adventure_Data/AdventureWorks_Calendar.csv
```

### Mapping tab

Leave mapping empty/no fixed schema.

Why? Each AdventureWorks CSV has different columns. Fixed mapping for Calendar would break Customers/Sales files. Copy should move each file as-is.

### Settings tab

| Field | Recommended value |
|---|---|
| Data integration unit | Auto |
| Parallel copies | Auto/default |
| Fault tolerance | Default/off for first build |
| Enable staging | Off |
| Logging | Off for first build; enable later only if needed |

Important: sink `quoteAllText` must stay `true` in current design. Setting it `false` caused Copy error: `QuoteAllText cannot be set to false for Copy currently.`

### Success check

Each Copy iteration succeeds. Bronze files have different plausible sizes, not identical tiny JSON files.

---

## 17. Validate pipeline

### Why?

Validation checks missing datasets, wrong expressions, broken dependencies, and unpublished references before run.

Steps:

1. Open pipeline.
2. Click **Validate**.
3. Fix every error before publishing.
4. Confirm canvas:

```text
LookUpGitActivity → Filter_CSV_Files → ForEachGitActivity
                                      └─ DynamicCopyActivity_All_Files_AtOneGo
```

### Success check

Message: pipeline validated with no errors.

---

## 18. Publish all

### Why?

Debug/scheduled runs use published definition. Unpublished changes can confuse testing.

Steps:

1. Click **Publish all**.
2. Review changed linked services/datasets/pipeline.
3. Click **Publish**.
4. Wait for success notification.

### Success check

No pending-change indicator remains.

---

## 19. Debug run and verify real data

### Why?

Green tick alone is not enough. Morning failure proved pipeline can succeed while copying wrong JSON.

Steps:

1. Pipeline → **Debug**.
2. Wait for completion.
3. Open run output/monitoring details.
4. Verify:
   - Lookup succeeded and returned file objects.
   - Filter count equals CSV count.
   - ForEach succeeded.
   - Every Copy iteration succeeded.
5. Open storage account → Containers → `bronze`.
6. Confirm bronze root contains `Adventure_Data`.
7. Open `Adventure_Data`; confirm all CSV files exist.
8. Check sizes are plausible and different.
9. Open/download `AdventureWorks_Calendar.csv`.
10. Confirm header `Date` and rows beginning `1/1/2015`, `1/2/2015`, etc.

Current starting files:

```text
AdventureWorks_Calendar.csv
AdventureWorks_Customers.csv
AdventureWorks_Product_Categories.csv
AdventureWorks_Product_Subcategories.csv
AdventureWorks_Products.csv
AdventureWorks_Returns.csv
AdventureWorks_Sales_2015.csv
AdventureWorks_Sales_2016.csv
AdventureWorks_Sales_2017.csv
AdventureWorks_Territories.csv
```

This list is only verification reference. Pipeline does not depend on it.

### Success check

10/10 CSVs copied at project start, real CSV content verified.

---

## 20. Test automatic discovery and update behavior

### New file test

1. Add a new small CSV to GitHub data folder.
2. Run pipeline manually or wait for trigger.
3. Confirm new file appears in `bronze/Adventure_Data` without editing ADF.

### Updated file test

1. Change a row in existing GitHub CSV.
2. Run pipeline.
3. Confirm bronze file content/size/timestamp updates.

### Deleted/renamed file limitation

Current pipeline does not delete old bronze file when GitHub file is deleted/renamed. It only adds new files and overwrites existing names. Cleanup logic is future enhancement and deletion must be approved carefully.

---

## 21. Add daily schedule trigger

### Why last?

Trigger should be added only after manual debug run and data verification succeed. Otherwise automation repeats a broken process daily and uses credits.

Steps:

1. Open pipeline.
2. Click **Add trigger → New/Edit**.
3. Choose trigger → **New**.
4. Settings:

| Field | Value |
|---|---|
| Name | `Daily_GitHub_To_Bronze` |
| Type | Schedule |
| Start date | Next desired run date |
| Time zone | `(UTC+1:00) Amsterdam, Berlin, Bern, Rome, Stockholm, Vienna` |
| Recurrence | Every 1 Day(s) |
| Advanced recurrence Hours | `6` |
| Advanced recurrence Minutes | `0` |
| Schedule execution time | `06:00` |
| End date | None/unchecked |
| Start trigger on creation | Checked for main project |

5. Confirm trigger run parameters: pipeline has no parameters.
6. Validate pipeline.
7. Publish all.
8. Manage → Triggers → confirm status **Started** and Related = 1.

For dev replica, create trigger only if needed and keep it **Stopped** to avoid duplicate daily runs/cost.

### Success check

Trigger Started, daily 06:00 Europe/Berlin, attached to correct pipeline.

---

## 22. Cost and credit guardrails

Daily run uses small credits for:
- trigger/activity orchestration;
- Lookup/Filter/ForEach runs;
- 10 Copy data-movement activities;
- tiny storage/Key Vault operations.

Current small-file estimate: under €1/month. Cost rises if files become large, file count grows, retries repeat, or expensive services are added.

Recommended:
- Create monthly budget alert, for example €5.
- Do not create Databricks/Synapse/VM for ingestion step.
- Keep dev trigger stopped.
- Check Cost Analysis by service/resource after first scheduled runs.
- Monitor failed runs; repeated retries can waste credits.

---

## 23. Final clean inventory

After successful build, project should contain:

### Azure resources

```text
1 resource group
1 Data Factory
1 storage account
1 Key Vault
```

### ADF objects

```text
1 pipeline: Dynamic_Pipeline_GitHubToBronze
3 datasets:
  DS_GitHub_FileList_JSON
  DS_GitHub_Dynamic
  DS_Sink_Dynamic
4 linked services:
  LS_KeyVault
  LS_GitHub_API_HTTP_Linked_Service_Only_To_Find_Files_List_on_GitHub
  LS_GitHub_Raw_HTTP
  LS_ADLS_Bronze
1 trigger: Daily_GitHub_To_Bronze
1 integration runtime: AutoResolveIntegrationRuntime
0 data flows
0 manual git.json
0 Parameter_Files manual list
```

### Storage

```text
$logs
bronze/
  Adventure_Data/
    10 CSV files at project start
```

### Key Vault

```text
1 enabled secret: github-auth-header-v2
0 keys
0 certificates
Data Factory access policy: Secret Get, List
Owner/admin access policy retained
```

---

## 24. Troubleshooting checklist

| Symptom | Meaning | Check/fix |
|---|---|---|
| Lookup output has `current_user_url` | ADF called GitHub API root only | `relative_url` value empty/not passed |
| Lookup returns one file only | First row only checked | Uncheck First row only |
| Lookup dataset not available | Wrong dataset type | Use HTTP + JSON, not REST dataset |
| HTTP 401/403 | Authorization problem | Secret name, Bearer prefix, token permission/expiry, Key Vault Get/List |
| HTTP 404 | Wrong URL/path | Base URL duplication, branch, folder spelling, `%20`, file path |
| Lookup BadRequest, message null | ADF definition problem | Inspect code for empty strings like `"requestTimeout": ""`; check headers use `:` not `=` |
| Filter count 0 | Condition/items wrong | Lookup output `.value`, `item().type`, `.csv` condition |
| ForEach does not loop | Items expression wrong | Use Filter output `.value` |
| Copy source 404 | Raw URL wrong | Raw Base URL + `@replace(item().path, ' ', '%20')`; do not duplicate owner/repo/branch |
| Copy sink authorization error | ADF identity cannot write | Storage Blob Data Contributor role and propagation wait |
| Copy schema/mapping error | Fixed schema does not fit all CSVs | Remove fixed mapping/schema; keep first-row-as-header consistent |
| `QuoteAllText cannot be set to false` | Sink setting changed | Set `quoteAllText=true`, validate, publish, rerun |
| Green tick but wrong data | Activity finished, content wrong | Preview file names, sizes, headers, rows |
| New GitHub file not copied | Trigger not run or file outside top-level folder | Check trigger status, folder location, `.csv` extension |
| Updated GitHub file not changed in bronze | Run failed or wrong destination | Check pipeline run, Copy output, bronze timestamp/content |
| Deleted GitHub file still in bronze | Known limitation | Add approved cleanup logic later |

---

## 25. Replication order summary

Use this exact order when building again:

```text
1. GitHub repo/folder/token
2. Resource group
3. ADLS Gen2 storage account
4. bronze container
5. Key Vault
6. Data Factory
7. Key Vault permission for ADF identity
8. Storage write permission for ADF identity
9. Key Vault secret: Bearer <token>
10. LS_KeyVault
11. GitHub API linked service
12. LS_GitHub_Raw_HTTP
13. LS_ADLS_Bronze
14. Publish linked services
15. DS_GitHub_FileList_JSON + relative_url parameter
16. DS_GitHub_Dynamic + Parameter_Relative_Url parameter
17. DS_Sink_Dynamic + folder/file-name parameters
18. Publish datasets
19. Pipeline Dynamic_Pipeline_GitHubToBronze
20. LookUpGitActivity with exact relative_url value
21. Filter_CSV_Files with Items + Condition expressions
22. ForEachGitActivity Sequential + Filter output Items
23. Copy inside ForEach with source/sink expressions
24. Validate
25. Publish all
26. Debug run
27. Verify Lookup/Filter/Copy outputs
28. Verify bronze folder, file count, sizes, CSV content
29. Test new/updated GitHub file behavior
30. Add daily trigger
31. Publish trigger and verify Started
32. Audit unused resources/cost
33. Add budget alert/monitoring
```

---

## 26. Future enhancements, in sensible order

1. Monitor first scheduled runs.
2. Add failure alert email.
3. Add cost budget alert.
4. Save latest + dated GitHub file-list manifest in bronze.
5. Compare GitHub `sha` to skip unchanged files.
6. Add safe cleanup for deleted/renamed GitHub files only with explicit approval.
7. Create silver layer transformations.
8. Create gold modeled tables.
9. Add Databricks/Synapse/Power BI only after ingestion is stable and cost is understood.
10. Add Git integration/CI-CD and portfolio README architecture diagram.
