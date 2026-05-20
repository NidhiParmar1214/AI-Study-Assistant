import requests
import io

f = io.BytesIO(b"Hello world from test upload")
files = {'pdf': ('test.txt', f, 'text/plain')}
try:
    r = requests.post('http://127.0.0.1:5000/upload-file', files=files, timeout=10)
    print('STATUS', r.status_code)
    print('BODY', r.text)
except Exception as e:
    print('ERR', e)
