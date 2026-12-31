# CareerCompass — Flask Career Assistant

A responsive Flask starter project with registration, secure password hashing, login/logout,
SQLite persistence, a career-interest assessment, saved recommendations and a learning roadmap.

## Features
- Sign up and sign in with hashed passwords
- SQLite database created automatically on first run
- Protected dashboard and assessment pages
- Career recommendation engine (rule-based starter logic)
- Saved assessment history per user
- Responsive Bootstrap-based frontend

## Run locally
1. Install Python 3.10+.
2. Open a terminal in this folder.
3. Create and activate a virtual environment:
   - Windows: `py -m venv venv` then `venv\\Scripts\\activate`
   - macOS/Linux: `python3 -m venv venv` then `source venv/bin/activate`
4. Install packages: `pip install -r requirements.txt`
5. Start: `python app.py`
6. Open `http://127.0.0.1:5000`

The SQLite database is stored in Flask's instance folder as `career_assistant.db`.

## Important before deployment
- Set a strong random `SECRET_KEY` environment variable.
- Set `FLASK_DEBUG=0` and run with a production WSGI server such as Gunicorn.
- Use HTTPS and secure cookie settings in production.
- Add CSRF protection (e.g. Flask-WTF), email verification, password reset and rate limiting
  before exposing authentication publicly.
- Recommendations are educational guidance, not guaranteed job placement or professional advice.

## Project structure
```
career_assistant/
├── app.py
├── requirements.txt
├── README.md
├── templates/
└── static/
    ├── css/style.css
    └── js/main.js
```
