from src.database import normalize_database_url


def test_postgresql_url_uses_installed_psycopg2_driver():
    assert normalize_database_url(
        "postgresql://user:password@localhost/taskflow"
    ) == "postgresql+psycopg2://user:password@localhost/taskflow"


def test_psycopg_url_uses_installed_psycopg2_driver():
    assert normalize_database_url(
        "postgresql+psycopg://user:password@localhost/taskflow"
    ) == "postgresql+psycopg2://user:password@localhost/taskflow"
