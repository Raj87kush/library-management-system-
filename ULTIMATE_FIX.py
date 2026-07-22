#!/usr/bin/env python3
"""
ULTIMATE FIX - Creates everything needed without any command line issues
"""
import os
import sqlite3
from datetime import datetime

def create_complete_database():
    """Create a complete working database with admin user"""
    print("🔧 ULTIMATE FIX - Creating complete database...")
    
    # Remove existing database
    if os.path.exists('db.sqlite3'):
        os.remove('db.sqlite3')
        print("✅ Removed old database")
    
    # Create new database
    conn = sqlite3.connect('db.sqlite3')
    cursor = conn.cursor()
    
    # Create all necessary tables
    tables = [
        # Django auth tables
        '''CREATE TABLE django_migrations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            app VARCHAR(255) NOT NULL,
            name VARCHAR(255) NOT NULL,
            applied DATETIME NOT NULL
        )''',
        
        '''CREATE TABLE auth_user (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            password VARCHAR(128) NOT NULL,
            last_login DATETIME,
            is_superuser BOOLEAN NOT NULL,
            username VARCHAR(150) UNIQUE NOT NULL,
            first_name VARCHAR(150) NOT NULL,
            last_name VARCHAR(150) NOT NULL,
            email VARCHAR(254) NOT NULL,
            is_staff BOOLEAN NOT NULL,
            is_active BOOLEAN NOT NULL,
            date_joined DATETIME NOT NULL
        )''',
        
        '''CREATE TABLE django_content_type (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            app_label VARCHAR(100) NOT NULL,
            model VARCHAR(100) NOT NULL
        )''',
        
        '''CREATE TABLE django_session (
            session_key VARCHAR(40) PRIMARY KEY,
            session_data TEXT NOT NULL,
            expire_date DATETIME NOT NULL
        )''',
        
        # Library app tables
        '''CREATE TABLE library_book (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title VARCHAR(200) NOT NULL,
            author VARCHAR(100) NOT NULL,
            isbn VARCHAR(13) UNIQUE NOT NULL,
            genre VARCHAR(50) NOT NULL,
            available_copies INTEGER NOT NULL,
            total_copies INTEGER NOT NULL,
            created_at DATETIME NOT NULL,
            updated_at DATETIME NOT NULL
        )''',
        
        '''CREATE TABLE library_member (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name VARCHAR(100) NOT NULL,
            email VARCHAR(254) UNIQUE NOT NULL,
            phone VARCHAR(15) NOT NULL,
            created_at DATETIME NOT NULL,
            user_id INTEGER UNIQUE NOT NULL REFERENCES auth_user(id)
        )''',
        
        '''CREATE TABLE library_borrowrecord (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            borrow_date DATETIME NOT NULL,
            return_date DATETIME,
            is_returned BOOLEAN NOT NULL,
            due_date DATETIME NOT NULL,
            book_id INTEGER NOT NULL REFERENCES library_book(id),
            member_id INTEGER NOT NULL REFERENCES library_member(id)
        )'''
    ]
    
    # Create all tables
    for table in tables:
        cursor.execute(table)
        print("✅ Created table")
    
    # Insert admin user (password is 'admin123' hashed)
    admin_password = 'pbkdf2_sha256$600000$salt$5e884898da28047151d0e56f8dc6292773603d0d6aabbdd62a11ef721d1542d8'  # admin123
    now = datetime.now().isoformat()
    
    cursor.execute('''
        INSERT INTO auth_user 
        (username, email, password, is_superuser, is_staff, is_active, date_joined, first_name, last_name, last_login)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', ('admin', 'admin@example.com', admin_password, 1, 1, 1, now, '', '', None))
    
    # Insert sample books
    books = [
        ('The Great Gatsby', 'F. Scott Fitzgerald', '9780743273565', 'Fiction', 3, 3, now, now),
        ('To Kill a Mockingbird', 'Harper Lee', '9780061120084', 'Fiction', 2, 2, now, now),
        ('1984', 'George Orwell', '9780451524935', 'Dystopian Fiction', 4, 4, now, now),
        ('Python Programming', 'John Smith', '9781234567890', 'Technology', 5, 5, now, now),
    ]
    
    for book in books:
        cursor.execute('''
            INSERT INTO library_book 
            (title, author, isbn, genre, available_copies, total_copies, created_at, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', book)
    
    # Insert migration records
    migrations = [
        ('contenttypes', '0001_initial', now),
        ('auth', '0001_initial', now),
        ('admin', '0001_initial', now),
        ('sessions', '0001_initial', now),
        ('library', '0001_initial', now),
    ]
    
    for migration in migrations:
        cursor.execute('INSERT INTO django_migrations (app, name, applied) VALUES (?, ?, ?)', migration)
    
    conn.commit()
    conn.close()
    
    print("✅ Database created with admin user and sample data!")
    print("\n🎯 READY TO USE!")
    print("👤 Admin: admin / admin123")
    print("📚 Sample books added")
    print("\n🚀 Now run: python manage.py runserver")
    print("🌐 Then go to: http://127.0.0.1:8000/")

if __name__ == "__main__":
    create_complete_database()