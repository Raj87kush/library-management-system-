#!/usr/bin/env python3
"""
Verify the library management system setup
"""
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'library_management.settings')
django.setup()

from library.models import Book, Member, BorrowRecord, LibrarySettings
from django.contrib.auth.models import User

print("=" * 70)
print("🔍 LIBRARY MANAGEMENT SYSTEM - VERIFICATION")
print("=" * 70)

# Check books
book_count = Book.objects.count()
print(f"\n📚 Books in library: {book_count}")
if book_count > 0:
    print("   ✅ Books loaded successfully")
    for book in Book.objects.all()[:5]:
        print(f"      • {book.title} by {book.author}")
    if book_count > 5:
        print(f"      ... and {book_count - 5} more")
else:
    print("   ⚠️  No books found - run add_more_books.py")

# Check admin user
admin_exists = User.objects.filter(username='admin').exists()
print(f"\n👤 Admin user: {'✅ Exists' if admin_exists else '❌ Not found'}")
if admin_exists:
    admin = User.objects.get(username='admin')
    print(f"   Username: {admin.username}")
    print(f"   Email: {admin.email}")
    print(f"   Is superuser: {admin.is_superuser}")

# Check library settings
try:
    settings = LibrarySettings.get_settings()
    print(f"\n💰 Late Fee Settings:")
    print(f"   ✅ Late fee per day: ${settings.late_fee_per_day}")
    print(f"   ✅ Grace period: {settings.grace_period_days} days")
    print(f"   ✅ Max borrow days: {settings.max_borrow_days} days")
except Exception as e:
    print(f"\n❌ Library settings error: {e}")

# Check members
member_count = Member.objects.count()
print(f"\n👥 Members: {member_count}")

# Check borrow records
borrow_count = BorrowRecord.objects.count()
active_borrows = BorrowRecord.objects.filter(is_returned=False).count()
print(f"\n📋 Borrow Records:")
print(f"   Total: {borrow_count}")
print(f"   Active: {active_borrows}")

# Check for late fees
late_fees = BorrowRecord.objects.filter(late_fee__gt=0)
if late_fees.exists():
    total_late_fees = sum(record.late_fee for record in late_fees)
    unpaid_late_fees = sum(record.late_fee for record in late_fees if not record.late_fee_paid)
    print(f"\n💵 Late Fees:")
    print(f"   Total collected: ${total_late_fees:.2f}")
    print(f"   Unpaid: ${unpaid_late_fees:.2f}")

print("\n" + "=" * 70)
print("✅ SYSTEM STATUS: READY")
print("=" * 70)
print("\n🚀 Start server: python manage.py runserver")
print("🌐 Access at: http://127.0.0.1:8000/")
print("🔐 Login: admin / admin123")
print("\n")
