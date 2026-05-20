import io
import mongomock

import ml_service
import app as app_module
from app import create_app


def test_integration_with_mongomock(monkeypatch, tmp_path):
    # configure upload folder
    monkeypatch.setenv('UPLOAD_FOLDER', str(tmp_path))

    # Prepare a mongomock users collection
    users = mongomock.MongoClient()["ai_study_assistant"]["users"]

    # Fake PdfReader used by the app
    class Page:
        def __init__(self, text):
            self._t = text

        def extract_text(self):
            return self._t

    class FakeReader:
        def __init__(self, path):
            self.pages = [Page('Integration test content.')]

    monkeypatch.setattr(app_module, 'PdfReader', FakeReader)

    captured = {}

    def fake_add_text(t):
        captured['text'] = t

    monkeypatch.setattr(ml_service, 'replace_text_for', lambda file_id, text, filename=None, owner=None: fake_add_text(text))
    monkeypatch.setattr(app_module.ml, 'replace_text_for', lambda file_id, text, filename=None, owner=None: fake_add_text(text))

    app = create_app(users_collection=users)
    app.testing = True
    client = app.test_client()

    # register
    r = client.post('/register', json={'email': 'int@x.com', 'password': 'pw'})
    assert r.status_code == 200
    assert users.find_one({'email': 'int@x.com'}) is not None

    # login
    r = client.post('/login', json={'email': 'int@x.com', 'password': 'pw'})
    assert r.status_code == 200

    # upload PDF
    data = {'pdf': (io.BytesIO(b'%PDF-1.4 fake'), 'int.pdf')}
    r = client.post('/upload-file', data=data, content_type='multipart/form-data')
    assert r.status_code == 200
    assert 'text' in captured
