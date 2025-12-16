import os
from django.shortcuts import render, redirect
from django.contrib import messages
from .models import Book
from django.urls import reverse

LIB_PASSWORD = os.environ.get('LIB_PASSWORD', 'password')

def login_view(request):
    if request.method == 'POST':
        user = request.POST.get('username')
        passwd = request.POST.get('password')
        if user == 'Librarian' and passwd == LIB_PASSWORD:
            request.session['logged_in'] = True
            return redirect('dashboard')
        messages.error(request, 'Invalid credentials')
    return render(request, 'libraryapp/login.html')

def require_login(fn):
    def wrapper(request, *a, **kw):
        if not request.session.get('logged_in'):
            return redirect('login')
        return fn(request, *a, **kw)
    return wrapper

@require_login
def dashboard(request):
    return render(request, 'libraryapp/dashboard.html')

@require_login
def add_book(request):
    if request.method == 'POST':
        data = request.POST
        book = Book.objects.create(
            book_name=data.get('book_name'),
            book_id=data.get('book_id'),
            author=data.get('author'),
            student_name=data.get('student_name') or None,
            return_date=data.get('return_date') or None,
            cost=data.get('cost') or 0,
            number_of_copy=data.get('copies') or 1,
            returned=False,
        )
        messages.success(request, 'Book added')
        return redirect('dashboard')
    return render(request, 'libraryapp/add_book.html')

@require_login
def list_by_author(request):
    books = []
    author = ''
    if request.method == 'POST':
        author = request.POST.get('author')
        books = Book.objects.filter(author=author).values_list('book_name', flat=True)
    return render(request, 'libraryapp/list_by_author.html', {'books': books, 'author': author})

@require_login
def count_copies(request):
    copies = None
    book = ''
    if request.method == 'POST':
        book = request.POST.get('book_name')
        obj = Book.objects.filter(book_name=book).first()
        copies = obj.number_of_copy if obj else 0
    return render(request, 'libraryapp/count.html', {'copies': copies, 'book': book})

@require_login
def return_book(request):
    if request.method == 'POST':
        book_id = request.POST.get('book_id')
        obj = Book.objects.filter(book_id=book_id).first()
        if obj:
            obj.returned = True
            obj.save()
            messages.success(request, 'Book marked returned')
        else:
            messages.error(request, 'Book not found')
        return redirect('dashboard')
    return render(request, 'libraryapp/return.html')

@require_login
def not_returned(request):
    rows = Book.objects.filter(returned=False).values_list('book_name','book_id','author','student_name','return_date','cost','number_of_copy')
    return render(request, 'libraryapp/not_returned.html', {'rows': rows})

def logout_view(request):
    request.session.flush()
    return redirect('login')
