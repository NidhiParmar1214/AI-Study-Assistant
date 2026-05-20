@echo off
set FLASK_APP=app:create_app
set FLASK_ENV=development
python -m pip install -r requirements.txt
python app.py
