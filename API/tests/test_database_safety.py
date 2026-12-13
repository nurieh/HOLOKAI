import unittest
import os
import tempfile
from pathlib import Path
from unittest.mock import patch

from app.core.database_safety import validate_database_settings
from mysql_test_config import assert_selected_test_database, load_test_environment


class DatabaseSafetyTests(unittest.TestCase):
    def test_test_environment_rejects_production_database_before_engine_creation(self):
        with self.assertRaisesRegex(RuntimeError, "DB_NAME=holokai_test"):
            validate_database_settings({
                "APP_ENV": "test",
                "DB_NAME": "holokai",
                "DB_USER": "holokai_test_api",
            })

    def test_test_environment_requires_dedicated_account(self):
        with self.assertRaisesRegex(RuntimeError, "usuario dedicado"):
            validate_database_settings({
                "APP_ENV": "test",
                "DB_NAME": "holokai_test",
                "DB_USER": "holokai_api",
            })

    def test_server_database_is_checked_before_write_runner_continues(self):
        class FakeResult:
            def scalar_one_or_none(self):
                return "holokai"

        class FakeConnection:
            def execute(self, _statement):
                return FakeResult()

        with self.assertRaisesRegex(RuntimeError, "base distinta"):
            assert_selected_test_database(FakeConnection())

    def test_test_environment_does_not_inherit_missing_credentials_from_process(self):
        with tempfile.TemporaryDirectory() as temporary_directory:
            env_file = Path(temporary_directory) / ".env.mysql-test"
            env_file.write_text(
                "APP_ENV=test\nDB_NAME=holokai_test\nDB_USER=holokai_test_api\n",
                encoding="utf-8",
            )
            with patch("mysql_test_config.TEST_ENV", env_file), patch.dict(
                os.environ,
                {
                    "SECRET_KEY": "process-secret",
                    "DB_PASSWORD": "process-password",
                    "DB_HOST": "localhost",
                    "DB_PORT": "3306",
                },
                clear=False,
            ):
                with self.assertRaisesRegex(RuntimeError, "SECRET_KEY, DB_PASSWORD"):
                    load_test_environment()


if __name__ == "__main__":
    unittest.main()
