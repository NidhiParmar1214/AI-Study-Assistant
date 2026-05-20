import bcrypt
import pytest

from app import create_app


class InMemoryUsers:
    def __init__(self):
        self._data = {}
        self._last = None

    def find_one(self, query):
        return self._data.get(query.get("email"))

    def insert_one(self, doc):
        self._data[doc["email"]] = doc
        self._last = doc


@pytest.fixture
def client():
    users = InMemoryUsers()
    app = create_app(config={}, users_collection=users)
    app.testing = True
    with app.test_client() as client:
        yield client, users


def test_register_success(client):
    client_obj, users = client
    res = client_obj.post('/register', json={'email': 'a@b.com', 'password': 'pass'})
    assert res.status_code == 200
    assert users._last is not None
    assert users._last['email'] == 'a@b.com'
    assert bcrypt.checkpw('pass'.encode('utf-8'), users._last['password'])


def test_register_existing(client):
    client_obj, users = client
    users.insert_one({'email': 'a@b.com', 'password': b'hashed'})
    res = client_obj.post('/register', json={'email': 'a@b.com', 'password': 'pass'})
    assert res.status_code == 409


def test_login_success(client):
    client_obj, users = client
    hashed = bcrypt.hashpw('pass'.encode('utf-8'), bcrypt.gensalt())
    users.insert_one({'email': 'a@b.com', 'password': hashed})
    res = client_obj.post('/login', json={'email': 'a@b.com', 'password': 'pass'})
    assert res.status_code == 200


def test_login_wrong_password(client):
    client_obj, users = client
    hashed = bcrypt.hashpw('other'.encode('utf-8'), bcrypt.gensalt())
    users.insert_one({'email': 'a@b.com', 'password': hashed})
    res = client_obj.post('/login', json={'email': 'a@b.com', 'password': 'pass'})
    assert res.status_code == 401
