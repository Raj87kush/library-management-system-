# 📚 Library Management System

A beautiful, modern Library Management System built with Django, Django REST Framework, and Bootstrap with automatic late fee calculation.

## 🚀 Quick Start

### 1. Start Server
```bash
python manage.py runserver
```

### 2. Open Browser
Go to: **http://127.0.0.1:8000/**

### 3. Login
- **Username:** admin
- **Password:** admin123

---

## ✨ Features

- 📊 **Dashboard** - Beautiful statistics with gradient cards
- 📚 **Books Management** - Add, edit, delete, search books (10 books included)
- 👥 **Members Management** - Manage library members
- 🔄 **Borrow/Return** - Track book transactions with due dates
- 💰 **Late Fee System** - Automatic calculation with 5-day grace period ($5/day)
- � **Paymentr Tracking** - Track paid/unpaid late fees
- 🎨 **Beautiful UI** - Gradient backgrounds and smooth animations
- ⚙️ **Enhanced Admin Panel** - Advanced management with late fee features at /admin/

---

## � Late Fee System

### How It Works
- **Grace Period:** First 5 days - no charges
- **Late Fee:** $5.00 per day after grace period
- **Automatic Calculation:** Fees calculated on book return
- **Payment Tracking:** Track paid/unpaid status

### Example
- Borrow Date: Day 1
- Return Date: Day 12
- Days Borrowed: 12 days
- Overdue Days: 12 - 5 = 7 days
- **Late Fee: 7 × $5.00 = $35.00**

### Admin Features
- View all late fees with payment status
- Mark fees as paid with bulk actions
- Color-coded badges (red=unpaid, green=paid)
- Configure late fee settings

---

## 📦 Requirements

```bash
pip install -r requirements.txt
```

Required packages:
- Django 4.2.7
- djangorestframework 3.14.0
- django-cors-headers 4.3.1
- python-dateutil 2.8.2

---

## 📁 Project Structure

```
library-management-system/
├── library_management/     # Django project settings
├── library/               # Main app (models, views, APIs)
├── templates/            # HTML templates
├── static/              # Static files
├── db.sqlite3          # Database
├── manage.py           # Django management
├── ULTIMATE_FIX.py    # Database setup script
└── requirements.txt   # Dependencies
```

---

## 🎯 Usage

### Add Books
1. Go to Books page
2. Click "Add Book"
3. Fill in details and save

### Add Members
1. Go to Members page
2. Click "Add Member"
3. Enter name, email, phone

### Borrow Books
1. Go to Borrow/Return page
2. Click "Borrow Book"
3. Select member and book
4. Set due date

### Return Books
1. Go to Borrow/Return page
2. Find the borrowed book
3. Click "Return" button
4. Late fee automatically calculated if overdue

### Manage Late Fees (Admin)
1. Go to Admin Panel: http://127.0.0.1:8000/admin/
2. Click "Borrow records"
3. View late fees and payment status
4. Use bulk actions to mark fees as paid

---

## 🔧 Maintenance

### Create Admin User
```bash
python create_admin.py
```

### Update Late Fee Settings
```bash
python update_database_late_fee.py
```

### Add More Books
```bash
python add_more_books.py
```

### Access Admin Panel
Go to: **http://127.0.0.1:8000/admin/**

---

## 🎨 Design Features

- Beautiful gradient backgrounds on all pages
- Smooth animations and hover effects
- Responsive design for all devices
- Color-coded statistics and badges
- Modern card layouts
- Professional appearance
- Late fee indicators with payment status

---

## 📋 Database Status

✅ All migrations applied  
✅ 10 books in library  
✅ Admin user created (admin/admin123)  
✅ Late fee system configured  
✅ Library settings ready ($5/day, 5 days grace)  

---

## 📖 Additional Documentation

See **SETUP_COMPLETE.md** for detailed information about:
- Complete feature list
- Late fee calculation logic
- Admin panel features
- Testing scenarios
- API endpoints

---

## 📞 Support

If you encounter any issues:
1. Make sure server is running
2. Check URL: http://127.0.0.1:8000/
3. Clear browser cache (Ctrl+F5)
4. Try different browser

---

**Enjoy your beautiful Library Management System!** 🎉