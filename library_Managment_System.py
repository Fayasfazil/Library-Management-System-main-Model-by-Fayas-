import os
import mysql.connector as MC
import sqlite3
from contextlib import closing

# Configuration via environment variables (safer than hardcoding)
DB_HOST = os.environ.get('DB_HOST', 'localhost')
DB_USER = os.environ.get('DB_USER', 'root')
DB_PASS = os.environ.get('DB_PASS', '')
DB_NAME = os.environ.get('DB_NAME', 'library')
# Librarian password (default 'password' — override with env var LIB_PASS)
LIB_PASS = os.environ.get('LIB_PASS', 'password')


def get_connection():
    """Try to connect to MySQL; on failure, fall back to a local SQLite DB.

    Returns a tuple (conn, placeholder) where `placeholder` is the param
    placeholder string to use in queries: '%s' for MySQL, '?' for SQLite.
    """
    try:
        conn = MC.connect(host=DB_HOST, user=DB_USER, password=DB_PASS, database=DB_NAME)
        return conn, '%s'
    except Exception:
        # fallback to sqlite
        dbfile = os.path.join(os.path.dirname(__file__), 'library.db')
        conn = sqlite3.connect(dbfile)
        # ensure table exists with a compatible schema
        with closing(conn.cursor()) as cur:
            cur.execute(
                '''CREATE TABLE IF NOT EXISTS books (
                   book_name TEXT,
                   book_id TEXT PRIMARY KEY,
                   author TEXT,
                   student_name TEXT,
                   return_date TEXT,
                   cost INTEGER,
                   number_of_copy INTEGER,
                   returned TEXT
                )'''
            )
            conn.commit()
        return conn, '?'


def add_record(conn, placeholder):
    cur = conn.cursor()
    book_name = input("Enter the book name: ").strip()
    book_id = input("Enter the book id: ").strip()
    author = input("Enter the author name: ").strip()
    student_name = input("Enter the student name: ").strip() or None
    return_date = input("Enter the return date (YYYY-MM-DD) or leave blank: ").strip() or None
    try:
        cost = int(input("Enter the cost of book: ").strip())
    except ValueError:
        cost = 0
    try:
        number_of_copy = int(input("Enter the number of copy: ").strip())
    except ValueError:
        number_of_copy = 1
    returned = 'NO'
    placeholders = ','.join([placeholder] * 8)
    sql = ("INSERT INTO books (book_name, book_id, author, student_name, return_date, cost, number_of_copy, returned) "
           f"VALUES ({placeholders})")
    cur.execute(sql, (book_name, book_id, author, student_name, return_date, cost, number_of_copy, returned))
    conn.commit()
    cur.close()
    print("Record successfully added")


def list_by_author(conn, placeholder):
    author_name = input("Enter the author name: ").strip()
    cur = conn.cursor()
    sql = f"SELECT book_name FROM books WHERE author={placeholder}"
    cur.execute(sql, (author_name,))
    rows = cur.fetchall()
    if rows:
        print(f"Books by {author_name}:")
        for r in rows:
            # row may be tuple (sqlite/mysql) -> first column is book_name
            print('-', r[0])
    else:
        print("No books found for", author_name)
    cur.close()


def count_copies(conn, placeholder):
    book_name = input("Enter the name of the book: ").strip()
    cur = conn.cursor()
    sql = f"SELECT number_of_copy FROM books WHERE book_name={placeholder}"
    cur.execute(sql, (book_name,))
    row = cur.fetchone()
    if row:
        print("Number of copy of", book_name, "is", row[0])
    else:
        print("Book not found")
    cur.close()


def return_book(conn, placeholder):
    book_id = input("Enter the book id to mark returned: ").strip()
    cur = conn.cursor()
    sql = f"UPDATE books SET returned={placeholder} WHERE book_id={placeholder}"
    cur.execute(sql, ('YES', book_id))
    conn.commit()
    if cur.rowcount:
        print("The Book is successfully returned")
    else:
        print("Book id not found")
    cur.close()


def not_returned(conn, placeholder):
    cur = conn.cursor()
    cur.execute("SELECT book_name, book_id, author, student_name, return_date FROM books WHERE returned='NO'")
    rows = cur.fetchall()
    if rows:
        print("Details of the books not returned:")
        for r in rows:
            print(r)
    else:
        print("No unreturned books found")
    cur.close()


def main():
    try:
        conn, placeholder = get_connection()
    except Exception as e:
        print("Could not establish any database connection:", e)
        return

    try:
        while True:
            user_id = input("Enter the user name: ").strip()
            passwd = input("Enter the password: ").strip()
            if user_id == 'Librarian' and passwd == LIB_PASS:
                print("\nChoose an operation:")
                print("1 - Add record")
                print("2 - Get list of books by author")
                print("3 - View the count of a book")
                print("4 - Return book")
                print("5 - View not returned books")
                print("6 - Exit")
                try:
                    choice = int(input("Enter what you want to do: ").strip())
                except ValueError:
                    print("Invalid choice")
                    continue

                if choice == 1:
                    add_record(conn, placeholder)
                elif choice == 2:
                    list_by_author(conn, placeholder)
                elif choice == 3:
                    count_copies(conn, placeholder)
                elif choice == 4:
                    return_book(conn, placeholder)
                elif choice == 5:
                    not_returned(conn, placeholder)
                elif choice == 6:
                    print("Thank You!!!")
                    break
                else:
                    print("Unknown option")
            else:
                if user_id != 'Librarian':
                    print("Enter the correct user id")
                else:
                    print("Recheck the password")
    finally:
        try:
            conn.close()
        except Exception:
            pass


if __name__ == '__main__':
    main()
