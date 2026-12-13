# MySQL integration test environment

This procedure snapshots **DDL only** from the configured database into `schema.sql` and `schema.json`. No production rows are copied. The integration runner refuses to start unless `DB_NAME` is exactly `holokai_test` and the schema matches the captured columns, indexes and foreign keys.

The current application account has grants only on `holokai.*`; it cannot create an isolated database. An administrator must prepare the test schema once. Do not grant the test app account access to the production schema. No database or permissions are changed by the repository scripts.

## Prepare the isolated schema (PowerShell)

Open an elevated MySQL session using an administrator account (`mysql -u root -p`). Choose a new test-only password locally; enter the same value in both account entries and in `.env.mysql-test`. Do not send it in chat or save it in the repository:

```sql
CREATE DATABASE IF NOT EXISTS holokai_test CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci;
CREATE USER IF NOT EXISTS 'holokai_test_api'@'localhost' IDENTIFIED BY 'REPLACE_WITH_LOCAL_TEST_PASSWORD';
ALTER USER 'holokai_test_api'@'localhost' IDENTIFIED BY 'REPLACE_WITH_LOCAL_TEST_PASSWORD';
REVOKE ALL PRIVILEGES, GRANT OPTION FROM 'holokai_test_api'@'localhost';
GRANT ALL PRIVILEGES ON holokai_test.* TO 'holokai_test_api'@'localhost';
CREATE USER IF NOT EXISTS 'holokai_test_api'@'127.0.0.1' IDENTIFIED BY 'REPLACE_WITH_LOCAL_TEST_PASSWORD';
ALTER USER 'holokai_test_api'@'127.0.0.1' IDENTIFIED BY 'REPLACE_WITH_LOCAL_TEST_PASSWORD';
REVOKE ALL PRIVILEGES, GRANT OPTION FROM 'holokai_test_api'@'127.0.0.1';
GRANT ALL PRIVILEGES ON holokai_test.* TO 'holokai_test_api'@'127.0.0.1';
SHOW GRANTS FOR 'holokai_test_api'@'localhost';
SHOW GRANTS FOR 'holokai_test_api'@'127.0.0.1';
```

The statements reset direct grants on these dedicated local test accounts, then limit them to `holokai_test.*`. Inspect the `SHOW GRANTS` output and confirm neither account has global privileges or access to `holokai.*`. Then, in PowerShell from the repository root, import the DDL snapshot:

```powershell
Get-Content -Raw .\API\tests\mysql\schema.sql | mysql.exe -u root -p holokai_test
Copy-Item .\API\.env.mysql-test.example .\API\.env.mysql-test
notepad .\API\.env.mysql-test
```

Set `APP_ENV=test`, only the dedicated test account credentials, and a random test-only `SECRET_KEY`. Do not copy production `.env` values. The test account must have no grants on `holokai.*`. The API refuses test mode unless both `DB_NAME=holokai_test` and `DB_USER=holokai_test_api`; seed/bootstrap additionally verify the server's selected database before writing.

You can inspect the test account's grants with the read-only statement in `show_test_user_grants.sql` (adjust the host only if the MySQL account was intentionally created with a different host).

## Run

```powershell
Set-Location .\API
.\.venv\Scripts\python.exe .\mysql_integration.py
```

After the isolated database and environment file exist, `seed_demo_data.py` can create the demo dataset (29 products, 5 events, 6 results and 12 orders). `bootstrap_admin.py` creates the first admin only inside this test DB. The integration runner creates uniquely labelled `QA_...` records in `holokai_test`; it checks them through the HTTP API and direct SQL, then starts a separate API process and confirms persisted reads after restart. It intentionally retains QA rows so results can be inspected. Passwords and access tokens are generated in memory and never printed. These write commands have not been run while the isolated credentials are unavailable.

## Restore the test environment

If the test schema needs a clean reset, first verify the selected database name is exactly `holokai_test`, then log in as MySQL administrator and run:

```sql
DROP DATABASE holokai_test;
CREATE DATABASE holokai_test CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci;
```

Re-import `schema.sql` and rerun the `GRANT` statement if needed. This reset procedure is scoped to the isolated test schema; never replace the name with `holokai`.
