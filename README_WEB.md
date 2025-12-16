# Library Management System — Web UI

This repository now includes a simple Flask web UI (`app.py`) that provides a friendly interface for the librarian to manage books.

Quick setup (Windows):

1. Create and activate a virtual environment:

```powershell
python -m venv venv
venv\Scripts\activate
```

2. Install dependencies:

```powershell
pip install -r requirements.txt
```

3. Configure environment variables (example):

```powershell
setx DB_HOST "localhost"
setx DB_USER "root"
setx DB_PASS "your_db_password"
setx DB_NAME "library"
setx LIB_PASSWORD "your_librarian_password"
setx FLASK_SECRET "a_secret_key"
```

4. Run the web app:

```powershell
python app.py
```

Open http://127.0.0.1:5000 in your browser. Login as `Librarian` with the password you set in `LIB_PASSWORD`.

Notes:
- The web UI uses parameterized SQL queries and a connection pool.
- The original console script `library_Managment_System.py` is left unchanged for compatibility.
- Update your database schema to include a `books` table compatible with the fields used in `app.py`.
