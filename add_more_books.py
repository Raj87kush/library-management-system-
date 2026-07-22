#!/usr/bin/env python3
"""
Add 10 more books to the library database
"""
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'library_management.settings')
django.setup()

from library.models import Book
from datetime import datetime

# List of 10 additional books
new_books = [
    {
        'title': 'Harry Potter and the Philosopher\'s Stone',
        'author': 'J.K. Rowling',
        'isbn': '9780747532699',
        'genre': 'Fantasy',
        'total_copies': 5,
        'available_copies': 5
    },
    {
        'title': 'The Hobbit',
        'author': 'J.R.R. Tolkien',
        'isbn': '9780547928227',
        'genre': 'Fantasy',
        'total_copies': 4,
        'available_copies': 4
    },
    {
        'title': 'The Da Vinci Code',
        'author': 'Dan Brown',
        'isbn': '9780307474278',
        'genre': 'Mystery',
        'total_copies': 3,
        'available_copies': 3
    },
    {
        'title': 'The Alchemist',
        'author': 'Paulo Coelho',
        'isbn': '9780062315007',
        'genre': 'Fiction',
        'total_copies': 4,
        'available_copies': 4
    },
    {
        'title': 'Clean Code',
        'author': 'Robert C. Martin',
        'isbn': '9780132350884',
        'genre': 'Technology',
        'total_copies': 3,
        'available_copies': 3
    },
    {
        'title': 'The Pragmatic Programmer',
        'author': 'Andrew Hunt',
        'isbn': '9780135957059',
        'genre': 'Technology',
        'total_copies': 3,
        'available_copies': 3
    },
    {
        'title': 'Sapiens: A Brief History of Humankind',
        'author': 'Yuval Noah Harari',
        'isbn': '9780062316097',
        'genre': 'Non-Fiction',
        'total_copies': 4,
        'available_copies': 4
    },
    {
        'title': 'Atomic Habits',
        'author': 'James Clear',
        'isbn': '9780735211292',
        'genre': 'Self-Help',
        'total_copies': 5,
        'available_copies': 5
    },
    {
        'title': 'The Lord of the Rings',
        'author': 'J.R.R. Tolkien',
        'isbn': '9780544003415',
        'genre': 'Fantasy',
        'total_copies': 3,
        'available_copies': 3
    },
    {
        'title': 'Introduction to Algorithms',
        'author': 'Thomas H. Cormen',
        'isbn': '9780262033848',
        'genre': 'Technology',
        'total_copies': 2,
        'available_copies': 2
    }
]

print("📚 Adding 10 More Books to Library...")
print("=" * 60)

added_count = 0
skipped_count = 0

for book_data in new_books:
    try:
        # Check if book already exists
        if Book.objects.filter(isbn=book_data['isbn']).exists():
            print(f"⏭️  Skipped: {book_data['title']} (already exists)")
            skipped_count += 1
        else:
            # Add timestamps
            now = datetime.now()
            book_data['created_at'] = now
            book_data['updated_at'] = now
            
            # Create the book
            Book.objects.create(**book_data)
            print(f"✅ Added: {book_data['title']} by {book_data['author']}")
            added_count += 1
    except Exception as e:
        print(f"❌ Error adding {book_data['title']}: {e}")

print("\n" + "=" * 60)
print(f"🎉 Summary:")
print(f"   ✅ Books added: {added_count}")
print(f"   ⏭️  Books skipped: {skipped_count}")
print(f"   📚 Total books in library: {Book.objects.count()}")
print("\n🌐 Refresh your browser to see the new books!")
print("📍 http://127.0.0.1:8000/books/")
