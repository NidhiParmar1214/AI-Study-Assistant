import requests, io, json, sys
base='"http://127.0.0.1:5000"'
s = requests.Session()
out = []
try:
    r = s.post(base+'/register', json={'email':'debugtest@example.com','password':'pass1234'})
    out.append(('register', r.status_code, r.text))
except Exception as e:
    out.append(('register-err', str(e)))
try:
    r = s.post(base+'/login', json={'email':'debugtest@example.com','password':'pass1234'})
    out.append(('login', r.status_code, r.text))
except Exception as e:
    out.append(('login-err', str(e)))
# upload a sample
try:
    f = io.BytesIO(b"Document about chemistry: atoms, molecules, bonding. Core topics: valence, electrons, reactions.")
    files={'pdf':('chem.txt', f, 'text/plain')}
    r = s.post(base+'/upload-file', files=files)
    out.append(('upload', r.status_code, r.text))
    fid = None
    try:
        fid = r.json().get('file_id')
    except Exception:
        fid = None
except Exception as e:
    out.append(('upload-err', str(e)))
# list files
try:
    r = s.get(base+'/files')
    out.append(('files', r.status_code, r.text))
except Exception as e:
    out.append(('files-err', str(e)))
# summary
try:
    url = base + '/summary' + ((('?file_id='+fid) if fid else ''))
    r = s.get(url)
    out.append(('summary', r.status_code, r.text))
except Exception as e:
    out.append(('summary-err', str(e)))
# mcq
try:
    url = base + '/mcq' + ((('?file_id='+fid) if fid else ''))
    r = s.get(url)
    out.append(('mcq', r.status_code, r.text))
except Exception as e:
    out.append(('mcq-err', str(e)))
# ask
try:
    r = s.post(base+'/ask', json={'question':'What are core topics?','file_id':fid,'use_rag':False})
    out.append(('ask', r.status_code, r.text))
except Exception as e:
    out.append(('ask-err', str(e)))
print(json.dumps(out, indent=2))
