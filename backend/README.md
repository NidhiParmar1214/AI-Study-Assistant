# AI Study Assistant — Backend

Local development

1. Create and activate a virtualenv

```bash
python -m venv .venv
source .venv/bin/activate  # or .venv\Scripts\Activate.ps1 on Windows
```

2. Install requirements and run

```bash
python -m pip install -r requirements.txt
python app.py
```

Production

- Use `wsgi.py` with Gunicorn:

```bash
gunicorn -w 4 -b 0.0.0.0:5000 wsgi:app
```

Docker

```bash
docker build -t ai-study-backend .
docker run -p 5000:5000 --env-file .env ai-study-backend
```

Notes

- Put your `MONGO_URL` in environment variables or a `.env` file.
- For Windows, use `run.bat`.

OCR support

- If you want OCR for images (extract text from images), install system Tesseract and set `TESSERACT_CMD` if it's not on PATH.
- Python packages: `pytesseract` and `Pillow` are optional and included in `requirements.txt`.

