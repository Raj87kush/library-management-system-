#!/usr/bin/env python3
"""
Add sample data for new features (reviews, reservations, book details)
"""
import os
import django
import random

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'library_management.settings')
django.setup()

from library.models import Book, Member, BookReview, BookReservation
from django.contrib.auth.models import User

print("=" * 70)
print("🎨 Adding Sample Data for New Features")
print("=" * 70)

# Update books with descriptions and cover images
book_updates = [
    {
        "title": "Harry Potter and the Philosopher's Stone",
        "description": "A young wizard discovers his magical heritage and begins his education at Hogwarts School of Witchcraft and Wizardry.",
        "publication_year": 1997,
        "publisher": "Bloomsbury"
    },
    {
        "title": "The Hobbit",
        "description": "Bilbo Baggins embarks on an unexpected journey to help dwarves reclaim their mountain home from the dragon Smaug.",
        "publication_year": 1937,
        "publisher": "George Allen & Unwin"
    },
    {
        "title": "Clean Code",
        "description": "A handbook of agile software craftsmanship teaching how to write code that is easy to read, understand, and maintain.",
        "publication_year": 2008,
        "publisher": "Prentice Hall"
    },
    {
        "title": "The Alchemist",
        "description": "A shepherd boy's journey to find treasure teaches him about following dreams and listening to his heart.",
        "publication_year": 1988,
        "publisher": "HarperCollins"
    },
    {
        "title": "Sapiens: A Brief History of Humankind",
        "description": "An exploration of how Homo sapiens came to dominate the world through cognitive, agricultural, and scientific revolutions.",
        "publication_year": 2011,
        "publisher": "Harper"
    }
]

print("\n📚 Updating book details...")
updated_count = 0
for book_data in book_updates:
    try:
        book = Book.objects.get(title=book_data['title'])
        book.description = book_data['description']
        book.publication_year = book_data['publication_year']
        book.publisher = book_data['publisher']
        book.save()
        updated_count += 1
        print(f"   ✅ Updated: {book.title}")
    except Book.DoesNotExist:
        print(f"   ⚠️  Book not found: {book_data['title']}")

print(f"\n✅ Updated {updated_count} books with details")

# Create sample members if they don't exist
print("\n👥 Creating sample members...")
sample_members = [
    {"name": "John Doe", "email": "john@example.com", "phone": "1234567890"},
    {"name": "Jane Smith", "email": "jane@example.com", "phone": "0987654321"},
    {"name": "Bob Wilson", "email": "bob@example.com", "phone": "5555555555"},
]

member_count = 0
for member_data in sample_members:
    if not Member.objects.filter(email=member_data['email']).exists():
        # Create user
        username = member_data['email'].split('@')[0]
        user = User.objects.create_user(
            username=username,
            email=member_data['email'],
            password='password123'
        )
        # Create member
        member = Member.objects.create(
            user=user,
            name=member_data['name'],
            email=member_data['email'],
            phone=member_data['phone']
        )
        member_count += 1
        print(f"   ✅ Created member: {member.name}")

print(f"\n✅ Created {member_count} new members")

# Add sample reviews
print("\n⭐ Adding sample book reviews...")
reviews_data = [
    {"book_title": "Harry Potter and the Philosopher's Stone", "rating": 5, "review": "Absolutely magical! A perfect start to an incredible series."},
    {"book_title": "The Hobbit", "rating": 5, "review": "A timeless adventure that captivates readers of all ages."},
    {"book_title": "Clean Code", "rating": 4, "review": "Essential reading for any serious programmer. Very practical advice."},
    {"book_title": "The Alchemist", "rating": 5, "review": "Inspiring and thought-provoking. A must-read for everyone."},
    {"book_title": "Sapiens: A Brief History of Humankind", "rating": 5, "review": "Mind-blowing perspective on human history. Highly recommended!"},
]

review_count = 0
members = list(Member.objects.all())
if members:
    for review_data in reviews_data:
        try:
            book = Book.objects.get(title=review_data['book_title'])
            member = random.choice(members)
            
            # Check if review already exists
            if not BookReview.objects.filter(book=book, member=member).exists():
                review = BookReview.objects.create(
                    book=book,
                    member=member,
                    rating=review_data['rating'],
                    review_text=review_data['review']
                )
                review_count += 1
                print(f"   ✅ Added review for: {book.title} ({review_data['rating']}⭐)")
        except Book.DoesNotExist:
            print(f"   ⚠️  Book not found: {review_data['book_title']}")

print(f"\n✅ Added {review_count} book reviews")

# Add sample reservations
print("\n🔖 Adding sample reservations...")
reservation_count = 0
if members:
    # Get books with 0 available copies
    unavailable_books = Book.objects.filter(available_copies=0)
    
    if unavailable_books.exists():
        for book in unavailable_books[:3]:  # Reserve up to 3 books
            member = random.choice(members)
            if not BookReservation.objects.filter(
                book=book, 
                member=member, 
                is_fulfilled=False,
                is_cancelled=False
            ).exists():
                reservation = BookReservation.objects.create(
                    book=book,
                    member=member
                )
                reservation_count += 1
                print(f"   ✅ Reserved: {book.title} for {member.name}")
    else:
        print("   ℹ️  No unavailable books to reserve")

print(f"\n✅ Added {reservation_count} reservations")

# Summary
print("\n" + "=" * 70)
print("📊 SUMMARY")
print("=" * 70)
print(f"✅ Books updated: {updated_count}")
print(f"✅ Members created: {member_count}")
print(f"✅ Reviews added: {review_count}")
print(f"✅ Reservations added: {reservation_count}")
print("\n🎉 Sample data added successfully!")
print("\n💡 Next steps:")
print("   1. Visit http://127.0.0.1:8000/popular/ to see popular books")
print("   2. Check Admin Panel → Book Reviews to see ratings")
print("   3. Check Admin Panel → Book Reservations")
print("   4. Dashboard now shows review and reservation stats")
print("\n")
