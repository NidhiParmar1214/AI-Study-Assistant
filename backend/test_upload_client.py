import requests, io, sys
try:
    r = requests.get('http://127.0.0.1:5000/', timeout=5)
    print('ROOT', r.status_code, r.text[:200])
except Exception as e:
    print('ROOT_EXC', repr(e))

try:
    files={'pdf':('test.txt', io.BytesIO(b'hello world'))}
    r = requests.post('http://127.0.0.1:5000/upload-file', files=files, timeout=10)
    print('UPLOAD', r.status_code)
    print('BODY', r.text)
except Exception as e:
    print('UPLOAD_EXC', repr(e))
    sys.exit(1)

try:
    o = requests.options('http://127.0.0.1:5000/upload-file', timeout=5)
    print('OPTIONS', o.status_code, o.headers.get('Allow'))
except Exception as e:
    print('OPTIONS_EXC', repr(e))
