# MySQL integration test environment

This procedure snapshots **DDL only** from the configured database into `schema.sql` and `schema.json`. No production rows are copied. The integration runner refuses to start unless `DB_NAME` is exactly `holokai_test` and the schema matches the captured columns, indexes and foreign keys.

The current application account has grants only on `holokai.*`; it cannot create an isolated database. An administrator must prepare the test schema once. Do not grant the test app account access to the production schema.

## Prepare the isolated schema (PowerShell)

Open an elevated MySQL session using an administrator account (`mysql -u root -p`) and run:

```sql
CREATE DATABASE holokai_test CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci;
CREATE USER 'holokai_test_api'@'127.0.0.1' IDENTIFIED BY 'enter-a-new-random-password-here';
GRANT ALL PRIVILEGES ON holokai_test.* TO 'holokai_test_api'@'127.0.0.1';
```

Enter a fresh local-only password at the SQL prompt. Then, in PowerShell from the repository root, import the DDL snapshot:

```powershell
Get-Content -Raw .\API\tests\mysql\schema.sql | mysql.exe -u root -p holokai_test
Copy-Item .\API\.env.mysql-test.example .\API\.env.mysql-test
notepad .\API\.env.mysql-test
```

Set only the dedicated test account credentials and a random test-only `SECRET_KEY`. Do not copy production `.env` values. The test account must have no grants on `holokai.*`.

## Run

```powershell
Set-Location .\API
.\.venv\Scripts\python.exe .\mysql_integration.py
```

The run creates uniquely labelled `QA_...` records only inside `holokai_test`; it checks them through the HTTP API and direct SQL, then starts a separate API process and confirms persisted reads after the restart. It intentionally retains QA rows so the results can be inspected. Passwords and access tokens are generated in memory and never printed.

## Restore the test environment

If the test schema needs a clean reset, first verify the selected database name is exactly `holokai_test`, then log in as MySQL administrator and run:

```sql
DROP DATABASE holokai_test;
CREATE DATABASE holokai_test CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci;
```

Re-import `schema.sql` and rerun the `GRANT` statement if needed. This reset procedure is scoped to the isolated test schema; never replace the name with `holokai`.
