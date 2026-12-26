# 09 — Interview Questions and Answers
## ADW Azure Data Engineering Project

> **How to use this file**
> - Read one question at a time.
> - Say the answer in your own words.
> - Short sentences are good.
> - Do not say a thing is done if it is not done.
> - Honest answers build trust.

> **Important truth rule**
> - Bronze ingestion is proven.
> - Silver cleaning is **not** done yet.
> - Gold layer is **not** done yet.
> - PySpark transformation is **not** done yet.
> - Test and prod environments are **not** done yet.
> - Failure alert email delivery is **not** proven yet.
> - Row-level incremental load is **not** done yet.

---

## 1. Project Overview

### Q1. Tell me about your project.
**Answer:**
- My project is an Azure Data Engineering project.
- I use AdventureWorks sample data.
- The source files are CSV files.
- The CSV files are in a private GitHub repository.
- Azure Data Factory copies the files to Azure Data Lake Storage Gen2.
- The files go to the bronze layer.
- I also added incremental load, validation, retry, and alerts.
- I set up Databricks and Unity Catalog for the next step.
- Silver cleaning is my next step. It is not done yet.

### Q2. Why did you build this project?
**Answer:**
- I want to learn real Data Engineering work.
- I want to learn ADF, ADLS, Key Vault, Databricks, and Git.
- I do not want only theory.
- I want one full flow, step by step.
- I also want a portfolio project for job interviews.

### Q3. What is the full flow in simple words?
**Answer:**
1. GitHub has CSV files.
2. ADF asks GitHub: "What files are there?"
3. ADF keeps only CSV files.
4. ADF checks which files are new or changed.
5. ADF copies only those files.
6. Files land in ADLS bronze.
7. ADF checks the result.
8. A daily trigger runs the pipeline.
9. An alert tells me success or failure.

### Q4. What is proven and what is not proven?
**Answer:**
- **Proven:** ADF copies all 10 CSV files to bronze.
- **Proven:** A second run with no change copies 0 files.
- **Proven:** Validation checks bronze metadata.
- **Proven:** Success alert email arrived.
- **Proven:** Databricks can list bronze files.
- **Not proven:** Silver cleaning and silver write.
- **Not proven:** Gold tables and Power BI report.
- **Not proven:** Failure alert email delivery.
- **Not proven:** Test and prod environments.

### Q5. What tools do you use?
**Answer:**
- Azure Data Factory for ingestion.
- ADLS Gen2 for storage.
- Azure Key Vault for secrets.
- Azure Databricks with Unity Catalog for the next step.
- GitHub for source data and portfolio code.
- Azure DevOps Git for ADF version control.
- SQL and Python for daily practice.
- VS Code and Neon PostgreSQL for local practice.

### Q6. What was the hardest part?
**Answer:**
- ADF expressions were hard at first.
- I was copy-pasting without understanding.
- Then I learned to check the expected output first.
- I learned which parts I can select in the builder.
- I learned which small logic I must write myself.
- Now I can explain each part.

---

## 2. ADF — Lookup, Filter, ForEach, Copy

### Q7. What does the Lookup activity do?
**Answer:**
- Lookup asks GitHub for the file list.
- It calls the GitHub API.
- GitHub returns file names and file details.
- Lookup does not copy files.
- Lookup only reads information.

### Q8. What does the Filter activity do?
**Answer:**
- Filter takes the file list from Lookup.
- It keeps only CSV files.
- It removes other files.
- Example: it keeps `Customers.csv`.
- It removes a README file.

### Q9. What does the ForEach activity do?
**Answer:**
- ForEach is a loop.
- It takes one file at a time.
- For each file, it runs the Copy activity.
- If there are 10 files, the loop runs 10 times.
- This is better than 10 separate Copy activities.

### Q10. What does the Copy activity do?
**Answer:**
- Copy moves data from source to sink.
- Source is GitHub.
- Sink is ADLS bronze.
- Copy downloads the CSV file.
- Copy writes the file to bronze.

### Q11. Why is your pipeline dynamic?
**Answer:**
- I do not write each file name by hand.
- ADF finds files automatically.
- If a new CSV file comes, ADF finds it.
- I do not need to change the pipeline.
- This is like real work. New files come every day.

### Q12. What is a dataset and a linked service?
**Answer:**
- A linked service is the connection.
- Example: connection to GitHub or to ADLS.
- A dataset is the data shape and location.
- Example: this folder, this file type.
- Linked service says "where to connect".
- Dataset says "what data to read or write".

### Q13. GitHub API vs GitHub Raw — what is the difference?
**Answer:**
- GitHub API gives information about files.
- Example: file name, size, and SHA value.
- I use the API in Lookup to list files.
- GitHub Raw gives the real file content.
- I use Raw in Copy to download the CSV.
- Simple rule: API = list and details. Raw = real data.

### Q14. Why do you need both API and Raw?
**Answer:**
- First, I need to know what files exist.
- The API tells me that.
- Next, I need the real CSV data.
- Raw gives me that.
- One step finds files. The next step copies files.

---

## 3. ADF Expressions

### Q15. How do you write an ADF expression?
**Answer:**
1. First, I write the expected output.
2. Example: I want `Customers.csv`.
3. Next, I check the input.
4. Example input is one item from ForEach.
5. Next, I select pieces in the expression builder.
6. Last, I add small manual logic if needed.
7. Then I test with one real file example.

### Q16. What can you select in the expression builder?
**Answer:**
- I can select pipeline parameters.
- I can select activity outputs.
- Example: output of Lookup or Filter.
- I can select the ForEach item.
- I can select functions like `concat` or `endsWith`.
- Selecting is safer than typing everything.

### Q17. What logic must you write manually?
**Answer:**
- Sometimes I must write a small condition.
- Example: keep a file only if the name ends with `.csv`.
- Sometimes I must join text pieces.
- Example: folder name + file name.
- The builder gives me pieces.
- I join the pieces with small logic.

### Q18. Is manual expression logic normal in real work?
**Answer:**
- Yes, it is normal.
- The builder cannot guess my business rule.
- I must tell ADF my rule.
- Example rule: "Only CSV files."
- In an interview I say: "I select what I can, and I write only the small rule myself."

---

## 4. Incremental Load, Validation, Partial Failure

### Q19. What is incremental load?
**Answer:**
- Incremental load copies only new or changed files.
- It does not copy all files every time.
- This saves time.
- This saves cost.
- This is important with big data.

### Q20. How does your SHA manifest work?
**Answer:**
- Each GitHub file has a SHA value.
- SHA is like a fingerprint of the file.
- If the file changes, the SHA changes.
- I save file name and SHA in a manifest.
- Next run, I compare new SHA with old SHA.
- Same SHA means no change. I skip the file.
- New or different SHA means copy the file.

### Q21. How did you test incremental load?
**Answer:**
- First run copied the files.
- Second run had no file changes.
- Second run copied 0 files.
- That proved the skip logic works.
- This is file-level incremental load.
- Row-level incremental load is not done yet.

### Q22. What validation do you do?
**Answer:**
- I check bronze metadata after copy.
- I check file count.
- I check file names.
- I check that files are present in bronze.
- Validation helps me catch a missing file early.
- It does not yet check every row inside the file.

### Q23. What is partial failure?
**Answer:**
- Partial failure means some files succeed and some files fail.
- Example: 9 files copy well. 1 file fails.
- The pipeline must not hide the failed file.
- I need an error count.
- I need to retry only the failed part if possible.

### Q24. How do you handle retry?
**Answer:**
- I set retry on the Copy activity.
- If copy fails for a short network problem, ADF tries again.
- Retry helps with temporary problems.
- Retry does not fix a wrong password or wrong path.
- After retry, I check logs and the error count.

---

## 5. Trigger, Alerts, Monitoring

### Q25. What is a trigger?
**Answer:**
- A trigger starts the pipeline automatically.
- My trigger runs daily.
- It runs in the morning, Europe/Berlin time.
- I do not need to click Run every day.
- Automatic run is like real production work.

### Q26. What alerts did you set up?
**Answer:**
- I set up Azure Monitor alerts.
- One alert is for pipeline success.
- One alert is for pipeline failure.
- Success alert email arrived. That is proven.
- Failure alert email delivery is not proven yet.
- I say this honestly in an interview.

### Q27. Why was the success alert late?
**Answer:**
- The email came after about one hour.
- Azure Monitor can take time to check metrics.
- Alert delay is possible.
- I must not expect an instant email.
- For urgent work, I also check ADF Monitor directly.

### Q28. How do you monitor a pipeline run?
**Answer:**
- I open ADF Monitor.
- I check pipeline status: succeeded or failed.
- I check each activity status.
- I check input and output of each activity.
- I read the error message if it failed.
- I check files in bronze to confirm the result.

---

## 6. Key Vault, Managed Identity, Security

### Q29. Why do you use Key Vault?
**Answer:**
- Key Vault stores secrets safely.
- Example: my GitHub token.
- I do not write the token in the pipeline.
- I do not write the token in GitHub code.
- ADF reads the secret from Key Vault at run time.

### Q30. What is managed identity?
**Answer:**
- Managed identity is an Azure identity for a service.
- ADF has its own identity.
- I give ADF permission to read Key Vault.
- I give ADF permission to write to ADLS.
- No password is needed in code.
- This is safer than a shared key in code.

### Q31. How do you keep secrets safe?
**Answer:**
- No secrets in code.
- No secrets in screenshots.
- No secrets in documents.
- No secrets in chat.
- Secrets stay in Key Vault.
- Public GitHub repo has only sanitized config.
- Sanitized means secrets are removed.

### Q32. What is least privilege?
**Answer:**
- Give only the permission that is needed.
- ADF needs to read one secret. Give only that.
- Databricks needs bronze and silver access. Give only that.
- Do not give full admin access to everything.
- Less permission means less risk.

---

## 7. ADLS Medallion and Databricks

### Q33. What is ADLS Gen2?
**Answer:**
- ADLS Gen2 is Azure Data Lake Storage.
- It stores files in containers and folders.
- It is good for big data files.
- I use containers for bronze and silver.
- Databricks and ADF can both use it.

### Q34. What is bronze, silver, and gold?
**Answer:**
- **Bronze:** raw data, as it came from source.
- **Silver:** cleaned and trusted data.
- **Gold:** business-ready data for reports.
- Data moves bronze → silver → gold.
- Each layer has better quality.

### Q35. What is done in your medallion layers?
**Answer:**
- Bronze ingestion is done and proven.
- Silver container is created.
- Silver cleaning is not done yet.
- Silver write is not done yet.
- Gold layer is not done yet.
- I do not claim silver or gold as done.

### Q36. What Databricks setup did you do?
**Answer:**
- I created a Databricks workspace.
- I created an Access Connector for Azure Databricks.
- I created external locations for bronze and silver.
- Unity Catalog controls access to those locations.
- A notebook listed all bronze files.
- That proved Databricks can see bronze.

### Q37. What is Unity Catalog?
**Answer:**
- Unity Catalog is the governance layer in Databricks.
- It controls who can access data.
- It manages external locations.
- It helps with security and audit.
- It is the modern way to connect Databricks to ADLS.

### Q38. Did you do PySpark transformation?
**Answer:**
- No, not yet.
- Setup is done. File listing is done.
- Customers cleaning is not done.
- Silver write with PySpark is not done.
- That is my next step.
- I will read bronze, clean data, and write silver.

### Q39. Why use Databricks for silver?
**Answer:**
- Databricks is good for big data processing.
- PySpark can clean and transform many rows.
- It works well with ADLS and Unity Catalog.
- ADF is good for ingestion and orchestration.
- Databricks is good for transformation.
- Each tool does its best job.

---

## 8. Medallion vs CI/CD, DevOps Git, IaC

### Q40. Medallion vs CI/CD — what is the difference?
**Answer:**
- Medallion is about data quality layers.
- Bronze, silver, gold are data layers.
- CI/CD is about code and environments.
- Dev, test, prod are environments.
- They are two different journeys.
- Do not mix them.

### Q41. Give a concrete example.
**Answer:**
- A Customers file lands in bronze. That is medallion.
- I change pipeline code in dev. That is CI/CD.
- I test the change. Then I deploy to prod.
- Bronze is not dev.
- Silver is not test.
- Gold is not prod.

### Q42. How do you use Git with ADF?
**Answer:**
- ADF connects to Azure DevOps Git.
- Pipeline changes are committed to Git.
- Commit means save a version with a message.
- I commit before publish or deploy.
- I can see history of changes.
- Git is my safety net.

### Q43. What is rollout and rollback?
**Answer:**
- Rollout means deploy a new version.
- Rollback means go back to an old good version.
- I tag known-good versions.
- If new version breaks, I revert the commit.
- Then I republish the previous version.
- Test and prod rollout is not done yet in my project.

### Q44. What is Infrastructure as Code and Bicep?
**Answer:**
- Infrastructure as Code means resources in code files.
- Bicep is an Azure language for this.
- Code can create storage, Key Vault, or ADF.
- This is repeatable and reviewable.
- Manual clicking is hard to repeat.
- I am learning Bicep. Full IaC deploy is a next step.

### Q45. Why connect everything to Git?
**Answer:**
- ADF config in Git.
- Databricks notebooks in Git.
- Docs and scripts in Git.
- I can review changes.
- I can roll back bad changes.
- I can show my work in a portfolio.

---

## 9. Cost and Storage Versioning

### Q46. How do you control cost?
**Answer:**
- I use an Azure for Students account.
- Credits are limited.
- I check cost before I create resources.
- I use small or serverless compute.
- I use auto-terminate for Databricks.
- I set a budget and cost alerts.
- I delete or stop what I do not need.

### Q47. What is a budget alert?
**Answer:**
- A budget sets a cost limit.
- Azure sends an alert near the limit.
- Example: alert at 50%, 80%, 100%.
- It helps me avoid surprise cost.
- It does not stop resources by itself.
- I must still act on the alert.

### Q48. What are storage versioning limits?
**Answer:**
- Blob versioning keeps old versions of a file.
- It helps if a file is overwritten by mistake.
- But versions use extra storage and cost.
- Versioning is not a full backup plan.
- It does not replace Git for code.
- It does not replace a good manifest for incremental load.

---

## 10. SQL, Python, Local Tools

### Q49. SQL Problem 01 — how do you find duplicates?
**Answer:**
- I group by the key columns.
- I count rows in each group.
- I keep groups with count more than 1.
- Example idea: `GROUP BY customer_id HAVING COUNT(*) > 1`.
- Duplicates can break reports.
- I must check duplicates before silver write.

### Q50. SQL Problem 02 — how do you handle NULL values?
**Answer:**
- NULL means missing value. It is not zero. It is not empty text.
- I check with `IS NULL`, not `= NULL`.
- I count NULLs per column.
- Then I decide: keep, fill, or reject the row.
- The decision depends on business rules.
- I do not delete NULL rows without a reason.

### Q51. Python Task 01 — how do you count rows in a CSV?
**Answer:**
- I open the CSV file in Python.
- I use the `csv` module or simple file reading.
- I skip the header row.
- I count the data rows.
- I print the count.
- This is a small check before loading data.

### Q52. Why do you practice SQL and Python daily?
**Answer:**
- SQL and Python are core Data Engineering skills.
- I solve one real problem each day.
- Basic first, then intermediate, then expert.
- For SQL, I want a hint on mistake, not the full query.
- After correct answer, I learn optimization and interview points.

### Q53. What is Neon PostgreSQL in your practice?
**Answer:**
- Neon is a cloud PostgreSQL database.
- I practice SQL there in the browser.
- I do not need a heavy local database install.
- I create tables and run queries.
- It is for learning, not for my Azure pipeline.

### Q54. How do you use VS Code locally?
**Answer:**
- I write Python scripts in VS Code.
- I write SQL and notes in VS Code.
- I use Git from VS Code.
- Local practice is fast and cheap.
- Azure is for the real pipeline.
- Both together help me learn.

---

## 11. Data Quality and What Next

### Q55. What data quality checks do you know?
**Answer:**
- File count check.
- Row count check.
- Duplicate check.
- NULL check.
- Schema check: correct columns and types.
- Freshness check: data is not too old.
- I do file and metadata checks now.
- Row-level quality checks are next, in silver.

### Q56. What will you do next in this project?
**Answer:**
1. Clean Customers data in Databricks with PySpark.
2. Write cleaned data to silver.
3. Add row-level data quality checks.
4. Build gold tables for reporting.
5. Connect Power BI to gold.
6. Add Bicep IaC.
7. Add test and prod environments with CI/CD.
8. Prove failure alert delivery.

### Q57. How will you clean Customers data?
**Answer:**
- First, read Customers CSV from bronze.
- Check columns and data types.
- Check duplicates and NULLs.
- Trim spaces and fix date formats.
- Reject or flag bad rows.
- Write clean data to silver.
- This is planned. It is not done yet.

### Q58. Why should we hire you as a junior Data Engineer?
**Answer:**
- I built a real pipeline, not only theory.
- I can explain why each piece exists.
- I am honest about what is not done.
- I learn step by step and I document my work.
- I practice SQL, Python, and German daily.
- I want to grow to 2–3 years of experience level with real work.

---

## Quick Revision — One Line Each

- Lookup = list files from GitHub API.
- Filter = keep only CSV files.
- ForEach = loop one file at a time.
- Copy = download Raw file to bronze.
- SHA = fingerprint. Same SHA = skip.
- Manifest = saved list of file name + SHA.
- Validation = check bronze after copy.
- Retry = try again for temporary failure.
- Trigger = automatic daily start.
- Key Vault = safe place for secrets.
- Managed identity = Azure identity, no password in code.
- Bronze = raw. Silver = clean. Gold = report-ready.
- Medallion ≠ CI/CD. Layers ≠ environments.
- Rollback = go back to last good Git version.
- Honest limit: silver, gold, PySpark transform, test/prod — not done yet.

---

*Editable source. Update this file when a next step is proven. Do not move a "not done" item to "done" without a test result.*
