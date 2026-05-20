import io
import pytest
import ml_service
import app as app_module
from app import create_app


def test_upload_pdf_success(tmp_path, monkeypatch):
    # set upload folder to temp dir
    monkeypatch.setenv('UPLOAD_FOLDER', str(tmp_path))

    # Fake PdfReader to avoid dependency on a real PDF
    class Page:
        def __init__(self, text):
            self._t = text

        def extract_text(self):
            return self._t

    class FakeReader:
        def __init__(self, path):
            self.pages = [Page('Hello world.')]

    monkeypatch.setattr(app_module, 'PdfReader', FakeReader)

    captured = {}

    def fake_add_text(t):
        captured['text'] = t

    monkeypatch.setattr(ml_service, 'replace_text_for', lambda file_id, text, filename=None, owner=None: fake_add_text(text))
    monkeypatch.setattr(app_module.ml, 'replace_text_for', lambda file_id, text, filename=None, owner=None: fake_add_text(text))

    app = create_app()
    app.testing = True
    client = app.test_client()

    with client.session_transaction() as sess:
        sess['user'] = 'test@x.com'

    data = {
        'pdf': (io.BytesIO(b'%PDF-1.4 fake'), 'test.pdf')
    }

    res = client.post('/upload-file', data=data, content_type='multipart/form-data')
    assert res.status_code == 200
    msg = res.get_json().get('message', '')
    assert 'uploaded' in msg.lower()
    assert 'text' in captured
