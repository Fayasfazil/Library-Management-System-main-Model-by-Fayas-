import os
import sqlite3
import mysql.connector as MC
from mysql.connector import pooling
from flask import Flask, render_template, request, redirect, url_for, flash, session, jsonify, g
from dotenv import load_dotenv
from contextlib import closing

# Load environment variables
load_dotenv()

app = Flask(__name__)
app.secret_key = os.environ.get('FLASK_SECRET', 'dev-secret-key-change-me')

# Database Configuration
DB_HOST = os.environ.get('DB_HOST', 'localhost')
DB_USER = os.environ.get('DB_USER', 'root')
DB_PASS = os.environ.get('DB_PASS', '')
DB_NAME = os.environ.get('DB_NAME', 'library')
USE_SQLITE = os.environ.get('USE_SQLITE', 'True').lower() in ('true', '1', 'yes')

# Librarian Password
LIB_PASSWORD = os.environ.get('LIB_PASSWORD', 'password')

def get_db_connection():
    """
    Returns a database connection and a param placeholder.
    Tries MySQL first (unless USE_SQLITE is forced), then falls back to SQLite.
    Returns: (conn, placeholder_string)
    """
    # Check if we already have a connection for this request (Flask g object)
    if 'db_conn' in g:
        return g.db_conn, g.db_placeholder

    conn = None
    placeholder = '?'

    # Try MySQL if configured and not explicitly disabled
    if not USE_SQLITE and DB_HOST and DB_USER:
        try:
            conn = MC.connect(
                host=DB_HOST,
                user=DB_USER,
                password=DB_PASS,
                database=DB_NAME
            )
            placeholder = '%s'
        except Exception as e:
            print(f"MySQL Connection failed: {e}. Falling back to SQLite.")
            conn = None

    # Fallback to SQLite
    if conn is None:
        db_path = os.path.join(os.path.dirname(__file__), 'library.db')
        conn = sqlite3.connect(db_path)
        conn.row_factory = sqlite3.Row  # Access columns by name
        placeholder = '?'
        
        # Ensure schema exists for SQLite
        with closing(conn.cursor()) as cur:
            cur.execute('''CREATE TABLE IF NOT EXISTS books (
                book_name TEXT,
                book_id TEXT PRIMARY KEY,
                author TEXT,
                student_name TEXT,
                return_date TEXT,
                cost INTEGER,
                number_of_copy INTEGER,
                returned TEXT
            )''')
            conn.commit()

    g.db_conn = conn
    g.db_placeholder = placeholder
    return conn, placeholder

@app.teardown_appcontext
def close_db_connection(exception):
    conn = g.pop('db_conn', None)
    if conn is not None:
        conn.close()

# --- Helper Functions ---

def query_db(query, args=(), one=False):
    conn, placeholder = get_db_connection()
    
    # Fix placeholder if necessary (simple replacement for compatibility)
    if placeholder == '?' and '%s' in query:
        query = query.replace('%s', '?')
    elif placeholder == '%s' and '?' in query:
        query = query.replace('?', '%s')
        
    cur = conn.cursor()
    try:
        cur.execute(query, args)
        rv = cur.fetchall()
        conn.commit()
    except Exception as e:
        print(f"Database Error: {e}")
        return None
    finally:
        cur.close()
    
    return (rv[0] if rv else None) if one else rv

def modify_db(query, args=()):
    conn, placeholder = get_db_connection()
    # Normalize placeholders
    if placeholder == '?' and '%s' in query:
        query = query.replace('%s', '?')
    elif placeholder == '%s' and '?' in query:
        query = query.replace('?', '%s')
        
    cur = conn.cursor()
    try:
        cur.execute(query, args)
        conn.commit()
        return cur.rowcount
    except Exception as e:
        print(f"Database Modification Error: {e}")
        return 0
    finally:
        cur.close()

# --- Routes ---

@app.route('/')
def index():
    if session.get('logged_in'):
        return redirect(url_for('dashboard'))
    return redirect(url_for('login'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        user = request.form.get('username')
        passwd = request.form.get('password')
        
        if user == 'Librarian' and passwd == LIB_PASSWORD:
            session['logged_in'] = True
            session['user'] = user
            flash('Welcome back, Librarian!', 'success')
            return redirect(url_for('dashboard'))
        else:
            flash('Invalid username or password.', 'danger')
            
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    flash('You have been logged out.', 'info')
    return redirect(url_for('login'))

@app.route('/dashboard')
def dashboard():
    if not session.get('logged_in'):
        return redirect(url_for('login'))
    return render_template('dashboard.html')

@app.route('/add', methods=['GET', 'POST'])
def add_book():
    if not session.get('logged_in'):
        return redirect(url_for('login'))
        
    if request.method == 'POST':
        try:
            data = {
                'book_name': request.form.get('book_name'),
                'book_id': request.form.get('book_id'),
                'author': request.form.get('author'),
                'student_name': request.form.get('student_name'),
                'return_date': request.form.get('return_date'),
                'cost': int(request.form.get('cost', 0)),
                'copies': int(request.form.get('copies', 1))
            }
            
            sql = ("INSERT INTO books (book_name, book_id, author, student_name, return_date, cost, number_of_copy, returned) "
                   "VALUES (%s, %s, %s, %s, %s, %s, %s, 'NO')")
            
            modify_db(sql, (
                data['book_name'], data['book_id'], data['author'], 
                data['student_name'], data['return_date'], 
                data['cost'], data['copies']
            ))
            
            flash('Book added successfully!', 'success')
            return redirect(url_for('dashboard'))
            
        except Exception as e:
            flash(f'Error adding book: {str(e)}', 'danger')
            
    return render_template('add_book.html')

@app.route('/author', methods=['GET', 'POST'])
def by_author():
    if not session.get('logged_in'): return redirect(url_for('login'))
    
    books = []
    author = ''
    if request.method == 'POST':
        author = request.form.get('author')
        # Handle both dict-like rows (sqlite) and tuples (mysql)
        rows = query_db("SELECT book_name FROM books WHERE author=%s", (author,))
        if rows:
            books = [r[0] for r in rows]
            
    return render_template('list_by_author.html', books=books, current_author=author)

@app.route('/count', methods=['GET', 'POST'])
def count_copies():
    if not session.get('logged_in'): return redirect(url_for('login'))
    
    copies = None
    book = ''
    if request.method == 'POST':
        book = request.form.get('book_name')
        row = query_db("SELECT number_of_copy FROM books WHERE book_name=%s", (book,), one=True)
        if row:
            copies = row[0]
        else:
            copies = 0
            
    return render_template('count.html', copies=copies, book=book)

@app.route('/return', methods=['GET', 'POST'])
def return_book():
    if not session.get('logged_in'): return redirect(url_for('login'))
    
    if request.method == 'POST':
        book_id = request.form.get('book_id')
        rows_affected = modify_db("UPDATE books SET returned='YES' WHERE book_id=%s", (book_id,))
        
        if rows_affected:
            flash(f'Book {book_id} marked as returned.', 'success')
        else:
            flash(f'Book {book_id} not found or already returned.', 'warning')
            
        return redirect(url_for('dashboard'))
        
    return render_template('return.html')

@app.route('/not_returned')
def not_returned():
    if not session.get('logged_in'): return redirect(url_for('login'))
    
    # Normalize rows to dictionaries for template
    rows = query_db("SELECT book_name, book_id, author, student_name, return_date, cost, number_of_copy FROM books WHERE returned='NO'")
    books = []
    if rows:
        for r in rows:
            # Handle row factory vs tuple
            if isinstance(r, tuple):
                books.append({
                    'book_name': r[0], 'book_id': r[1], 'author': r[2],
                    'student_name': r[3], 'return_date': r[4], 
                    'cost': r[5], 'copies': r[6]
                })
            else:
                books.append(r) # It's already dict-like if sqlite3.Row
                
    return render_template('not_returned.html', rows=books)

# --- API Endpoints (Optional) ---
@app.route('/api/status')
def api_status():
    return jsonify({'status': 'running', 'database': 'sqlite' if g.get('db_placeholder') == '?' else 'mysql'})

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
