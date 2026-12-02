from config import Settings


def test_neon_url_uses_pooler_and_ssl():
    url = Settings(
        database_url="postgresql://u:p@ep-cool-name-123456.us-east-2.aws.neon.tech/neondb"
    ).database_url
    assert url.startswith("postgresql+psycopg://")
    assert "ep-cool-name-123456-pooler.us-east-2.aws.neon.tech" in url
    assert "sslmode=require" in url


def test_sqlite_url_unchanged():
    assert Settings(database_url="sqlite:///medidash.db").database_url == "sqlite:///medidash.db"
