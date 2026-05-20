import requests
import io

base = 'http://127.0.0.1:5000'

# upload a small sample
f = io.BytesIO(b"This is a sample document about engineering. It explains concepts in software engineering, algorithms, and data structures. Core topics include complexity, design patterns, and testing. The document provides examples and summaries.")
files = {'pdf': ('sample.txt', f, 'text/plain')}
print('Uploading...')
r = requests.post(base + '/upload-file', files=files)
print('UPLOAD', r.status_code, r.text[:200])

print('SUMMARY')
r = requests.get(base + '/summary')
print(r.status_code, r.text[:600])

print('MCQ')
r = requests.get(base + '/mcq')
print(r.status_code, r.text[:1000])

print('ASK')
r = requests.post(base + '/ask', json={'question': 'What are core topics?'})
print(r.status_code, r.text[:600])
print('ASK detailed')
r = requests.post(base + '/ask', json={'question': 'What are core topics related to software engineering and testing?'})
print(r.status_code, r.text[:600])
