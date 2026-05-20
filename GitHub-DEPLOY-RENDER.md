# Deploy to GitHub + Render (recommended)

This project is a Flask app that already includes a **Procfile** (Render-friendly) and a **Dockerfile**.

## 1) Prepare a GitHub repo
1. In `AI-Study-Assistant/` create a git repo:
   - `git init`
   - `git add .`
   - `git commit -m "Initial commit"`
2. Create a new repo on GitHub and push:
   - `git branch -M main`
   - `git remote add origin <YOUR_GITHUB_URL>`
   - `git push -u origin main`

## 2) Add/verify required files for Render
- Ensure these exist and are committed:
  - `backend/app.py`
  - `backend/requirements.txt`
  - `backend/Procfile` (already exists)
  - `backend/wsgi.py`
  - `frontend/*`

## 3) Render service setup (Web Service)
1. Go to Render → **New +** → **Web Service**
2. Connect GitHub repo
3. Build command:
   - Use Render’s default for Python or set explicitly:
     - `pip install -r backend/requirements.txt`
4. Start command:
   - Let Render read `backend/Procfile` automatically.
5. Environment variables (important):
   - `OPENAI_API_KEY` (optional; only needed for `/ask` best answers)
   - `SECRET_KEY` (any random string)
   - (optional) `OPENAI_MODEL` (default used in code)
6. Instance/region:
   - 1 instance is fine to start.

## 4) Fix production frontend API URL
Your current frontend uses hard-coded:
- `http://127.0.0.1:5000`

For production, change it to use the same origin, e.g. `const API = "";` or derive it from `window.location`.

**Action needed:** update `frontend/index.html` to use a production-safe API base.

Example replacement:
```js
const API = ""; // same origin
```
Then fetch endpoints become `/upload-file`, `/mcq`, etc.

## 5) Deploy and test
After Render deploy finishes:
- Open the service URL in browser
- Upload a PDF
- Click **MCQs** and verify MCQs come from uploaded content

## 6) Notes / gotchas
- Upload folder is `backend/uploads` by default. Render filesystem is ephemeral; for production you may want persistent storage if you need to keep uploads.
- If you want only local TF-IDF (no OpenAI), set `OPENAI_API_KEY` empty/not set.


