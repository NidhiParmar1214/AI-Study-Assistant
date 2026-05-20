from app import create_app

app = create_app()

# For gunicorn: `gunicorn -w 4 -b 0.0.0.0:5000 wsgi:app`
