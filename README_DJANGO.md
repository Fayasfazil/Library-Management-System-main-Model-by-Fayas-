Django-based Library Management

This workspace now contains a Django project providing a Tailwind-styled web UI.

Quick start (Windows):

1. Create virtual environment and install dependencies:

```powershell
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

2. If you want to use MySQL, set these env vars (otherwise sqlite will be used):

```powershell
setx DB_NAME "library"
setx DB_USER "root"
setx DB_PASS "your_password"
setx DB_HOST "localhost"
```

3. Set librarian password and Django secret:

```powershell
setx LIB_PASSWORD "your_librarian_password"
setx DJANGO_SECRET "a_secret_key"
```

4. Run migrations and start server:

```powershell
python manage.py migrate
python manage.py runserver
```

Open http://127.0.0.1:8000 and login as `Librarian` with the password from `LIB_PASSWORD`.
