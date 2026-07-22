#!/usr/bin/env python3
"""
Create admin superuser for the library management system
"""
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'library_management.settings')
django.setup()

from django.contrib.auth.models import User

print("🔐 Creating Admin Superuser...")
print("=" * 60)

try:
    # Check if admin already exists
    if User.objects.filter(username='admin').exists():
        print("⚠️  Admin user already exists!")
        admin = User.objects.get(username='admin')
        print(f"   Username: {admin.username}")
        print(f"   Email: {admin.email}")
    else:
        # Create admin user
        admin = User.objects.create_superuser(
            username='admin',
            email='admin@library.com',
            password='admin123'
        )
        print("✅ Admin superuser created successfully!")
        print(f"   Username: admin")
        print(f"   Password: admin123")
        print(f"   Email: admin@library.com")
    
    print("\n🎉 Setup Complete!")
    print("\n📋 Access Details:")
    print("   • Admin Panel: http://127.0.0.1:8000/admin/")
    print("   • Username: admin")
    print("   • Password: admin123")
    print("\n🚀 Start the server with: python manage.py runserver")
    
except Exception as e:
    print(f"❌ Error: {e}")
    import traceback
    traceback.print_exc()
