#!/usr/bin/env python3
"""
Update database to add late fee functionality
"""
import os
import django
import sys

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'library_management.settings')
django.setup()

from library.models import LibrarySettings

print("🔧 Updating Database for Late Fee System...")
print("=" * 60)

try:
    # Create library settings
    settings, created = LibrarySettings.objects.get_or_create(
        pk=1,
        defaults={
            'late_fee_per_day': 5.00,
            'grace_period_days': 5,
            'max_borrow_days': 14
        }
    )
    
    if created:
        print("✅ Library settings created!")
        print(f"   - Late fee per day: ${settings.late_fee_per_day}")
        print(f"   - Grace period: {settings.grace_period_days} days")
        print(f"   - Max borrow days: {settings.max_borrow_days} days")
    else:
        print("✅ Library settings already exist!")
        print(f"   - Late fee per day: ${settings.late_fee_per_day}")
        print(f"   - Grace period: {settings.grace_period_days} days")
    
    print("\n🎉 Database updated successfully!")
    print("\n📋 Late Fee System:")
    print(f"   • Books can be borrowed for up to {settings.max_borrow_days} days")
    print(f"   • Grace period: {settings.grace_period_days} days (no fee)")
    print(f"   • After grace period: ${settings.late_fee_per_day} per day")
    print(f"   • Example: 10 days late = ${(10 - settings.grace_period_days) * float(settings.late_fee_per_day):.2f}")
    
    print("\n🔧 Next Steps:")
    print("   1. Run: python manage.py makemigrations")
    print("   2. Run: python manage.py migrate")
    print("   3. Restart server: python manage.py runserver")
    print("   4. Check admin panel: http://127.0.0.1:8000/admin/")
    
except Exception as e:
    print(f"❌ Error: {e}")
    sys.exit(1)