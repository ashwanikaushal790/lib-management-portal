from django.contrib import admin
from .models import Book, Loan


@admin.register(Book)
class BookAdmin(admin.ModelAdmin):
    list_display = ('title', 'author', 'isbn', 'quantity', 'price', 'status', 'created_at')
    list_filter = ('status', 'created_at', 'author')
    search_fields = ('title', 'author', 'isbn')
    readonly_fields = ('created_at', 'updated_at')


@admin.register(Loan)
class LoanAdmin(admin.ModelAdmin):
    list_display = ('user', 'book', 'borrow_date', 'return_date', 'status', 'created_at')
    list_filter = ('status', 'borrow_date', 'return_date')
    search_fields = ('user__email', 'book__title', 'book__isbn')
    readonly_fields = ('created_at', 'updated_at')
    raw_id_fields = ('user', 'book')

