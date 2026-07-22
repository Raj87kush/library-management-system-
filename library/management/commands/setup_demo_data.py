from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from library.models import Book, Member, BorrowRecord
from datetime import datetime, timedelta

class Command(BaseCommand):
    help = 'Create demo data for the library management system'

    def handle(self, *args, **options):
        # Create superuser if it doesn't exist
        if not User.objects.filter(username='admin').exists():
            User.objects.create_superuser('admin', 'admin@example.com', 'admin123')
            self.stdout.write(self.style.SUCCESS('Superuser created: username=admin, password=admin123'))

        # Create sample books
        books_data = [
            {
                'title': 'The Great Gatsby',
                'author': 'F. Scott Fitzgerald',
                'isbn': '9780743273565',
                'genre': 'Fiction',
                'total_copies': 3,
                'available_copies': 3
            },
            {
                'title': 'To Kill a Mockingbird',
                'author': 'Harper Lee',
                'isbn': '9780061120084',
                'genre': 'Fiction',
                'total_copies': 2,
                'available_copies': 2
            },
            {
                'title': '1984',
                'author': 'George Orwell',
                'isbn': '9780451524935',
                'genre': 'Dystopian Fiction',
                'total_copies': 4,
                'available_copies': 3
            },
            {
                'title': 'Pride and Prejudice',
                'author': 'Jane Austen',
                'isbn': '9780141439518',
                'genre': 'Romance',
                'total_copies': 2,
                'available_copies': 2
            },
            {
                'title': 'Python Programming',
                'author': 'John Smith',
                'isbn': '9781234567890',
                'genre': 'Technology',
                'total_copies': 5,
                'available_copies': 5
            }
        ]

        for book_data in books_data:
            if not Book.objects.filter(isbn=book_data['isbn']).exists():
                Book.objects.create(**book_data)
                self.stdout.write(f"Created book: {book_data['title']}")

        # Create sample users and members
        users_data = [
            {'username': 'john_doe', 'email': 'john@example.com', 'name': 'John Doe', 'phone': '+1234567890'},
            {'username': 'jane_smith', 'email': 'jane@example.com', 'name': 'Jane Smith', 'phone': '+1234567891'},
            {'username': 'bob_wilson', 'email': 'bob@example.com', 'name': 'Bob Wilson', 'phone': '+1234567892'},
        ]

        for user_data in users_data:
            if not User.objects.filter(username=user_data['username']).exists():
                user = User.objects.create_user(
                    username=user_data['username'],
                    email=user_data['email'],
                    password='password123'
                )
                Member.objects.create(
                    user=user,
                    name=user_data['name'],
                    email=user_data['email'],
                    phone=user_data['phone']
                )
                self.stdout.write(f"Created user and member: {user_data['name']}")

        self.stdout.write(self.style.SUCCESS('\nDemo data created successfully!'))
        self.stdout.write('Login credentials:')
        self.stdout.write('Admin: username=admin, password=admin123')
        self.stdout.write('Users: username=john_doe/jane_smith/bob_wilson, password=password123')
        self.stdout.write('\nServer is running at: http://127.0.0.1:8000/')
        self.stdout.write('Admin panel: http://127.0.0.1:8000/admin/')