#!/usr/bin/env python3
"""
Test if the Django server is accessible
"""
import urllib.request
import urllib.error
import time

print("🧪 Testing server connection...")
print("=" * 60)

# Wait a moment for server to be ready
time.sleep(2)

try:
    # Try to access the server
    response = urllib.request.urlopen('http://127.0.0.1:8000/', timeout=5)
    status_code = response.getcode()
    
    if status_code == 200:
        print("✅ Server is running and accessible!")
        print(f"   Status Code: {status_code}")
        print(f"   URL: http://127.0.0.1:8000/")
        print("\n🎉 SUCCESS! Your library system is ready to use.")
    else:
        print(f"⚠️  Server responded with status code: {status_code}")
        
except urllib.error.URLError as e:
    print("❌ Server is not accessible")
    print(f"   Error: {e}")
    print("\n💡 Make sure the server is running:")
    print("   python manage.py runserver")
    
except Exception as e:
    print(f"❌ Unexpected error: {e}")

print("=" * 60)
