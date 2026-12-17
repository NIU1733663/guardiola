import pytest

from app import create_app


@pytest.fixture
def app(tmp_path):
    app = create_app(
        {
            "TESTING": True,
            "SECRET_KEY": "test",
            "DATABASE": str(tmp_path / "guardiola.sqlite"),
        }
    )
    yield app


@pytest.fixture
def client(app):
    return app.test_client()
