from django.db import models

class Book(models.Model):
    book_name = models.CharField(max_length=255)
    book_id = models.CharField(max_length=100, unique=True)
    author = models.CharField(max_length=255)
    student_name = models.CharField(max_length=255, blank=True, null=True)
    return_date = models.DateField(blank=True, null=True)
    cost = models.DecimalField(max_digits=8, decimal_places=2, default=0)
    number_of_copy = models.IntegerField(default=1)
    returned = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.book_name} ({self.book_id})"
