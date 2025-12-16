from django.contrib import admin
from .models import Book

@admin.register(Book)
class BookAdmin(admin.ModelAdmin):
    list_display = ('book_name','book_id','author','student_name','return_date','number_of_copy','returned')
    search_fields = ('book_name','author','book_id','student_name')
