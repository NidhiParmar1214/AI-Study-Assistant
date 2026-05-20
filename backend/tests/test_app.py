import pytest

from app import create_app


class DummyUsers:
    def find_one(self, q):
        return None

    def insert_one(self, doc):
        self._last = doc


@pytest.fixture
def client(tmp_path):
    app = create_app(config={}, users_collection=DummyUsers())
    # inject a dummy users collection so tests don't touch real DB
    app.testing = True
    with app.test_client() as client:
        yield client


def test_home(client):
    res = client.get('/')
    assert res.status_code == 200
    assert b"Backend is running" in res.data or b"AI Study Assistant" in res.data
