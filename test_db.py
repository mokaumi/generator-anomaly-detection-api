from database import test_engine


def test_database_connection():
    with test_engine.connect() as connection:
        assert connection is not None