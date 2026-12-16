"""Shared test setup. pytest loads this file automatically.

`fresh_database` gives every test its OWN empty database file, so one test
can never change the result of another. To use it, just add `fresh_database`
as a parameter of your test function:

    def test_something(fresh_database):
        ...
"""

import pytest

from app import config, database


@pytest.fixture
def fresh_database(tmp_path, monkeypatch):
    # monkeypatch temporarily changes config.DB_PATH for this one test and
    # puts the old value back afterwards. tmp_path is a throw-away folder.
    monkeypatch.setattr(config, "DB_PATH", str(tmp_path / "test.db"))
    database.create_tables()
