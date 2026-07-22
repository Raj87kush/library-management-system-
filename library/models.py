from django.db import models
from django.contrib.auth.models import User
from datetime import timedelta

class Book(models.Model):
    title = models.CharField(max_length=200)
    author = models.CharField(max_length=100)
    isbn = models.CharField(max_length=13, unique=True)
    genre = models.CharField(max_length=50)
    available_copies = models.PositiveIntegerField(default=1)
    total_copies = models.PositiveIntegerField(default=1)
    description = models.TextField(blank=True, null=True)
    cover_image = models.URLField(blank=True, null=True)
    publication_year = models.IntegerField(blank=True, null=True)
    publisher = models.CharField(max_length=200, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.title

    class Meta:
        ordering = ['title']
    
    def average_rating(self):
        """Calculate average rating for this book"""
        reviews = self.bookreview_set.all()
        if reviews.exists():
            return round(sum(r.rating for r in reviews) / reviews.count(), 1)
        return 0
    
    def total_reviews(self):
        """Get total number of reviews"""
        return self.bookreview_set.count()
    
    def times_borrowed(self):
        """Get total times this book was borrowed"""
        return BorrowRecord.objects.filter(book=self).count()

class Member(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    name = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    phone = models.CharField(max_length=15)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name

    class Meta:
        ordering = ['name']

class LibrarySettings(models.Model):
    """Global library settings"""
    late_fee_per_day = models.DecimalField(max_digits=10, decimal_places=2, default=5.00)
    grace_period_days = models.IntegerField(default=5)
    max_borrow_days = models.IntegerField(default=14)
    
    class Meta:
        verbose_name = "Library Settings"
        verbose_name_plural = "Library Settings"
    
    def __str__(self):
        return "Library Settings"
    
    @classmethod
    def get_settings(cls):
        """Get or create library settings"""
        settings, created = cls.objects.get_or_create(pk=1)
        return settings

class BorrowRecord(models.Model):
    member = models.ForeignKey(Member, on_delete=models.CASCADE)
    book = models.ForeignKey(Book, on_delete=models.CASCADE)
    borrow_date = models.DateTimeField(auto_now_add=True)
    return_date = models.DateTimeField(null=True, blank=True)
    is_returned = models.BooleanField(default=False)
    due_date = models.DateTimeField()
    late_fee = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    late_fee_paid = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.member.name} - {self.book.title}"

    class Meta:
        ordering = ['-borrow_date']
    
    def calculate_late_fee(self):
        """Calculate late fee based on days overdue"""
        if not self.return_date:
            return 0.00
        
        settings = LibrarySettings.get_settings()
        
        # Calculate days overdue (after grace period)
        days_borrowed = (self.return_date - self.borrow_date).days
        grace_period = settings.grace_period_days
        
        if days_borrowed > grace_period:
            overdue_days = days_borrowed - grace_period
            late_fee = overdue_days * float(settings.late_fee_per_day)
            return round(late_fee, 2)
        
        return 0.00
    
    def get_days_overdue(self):
        """Get number of days overdue"""
        from django.utils import timezone
        if self.is_returned:
            days = (self.return_date - self.borrow_date).days
        else:
            days = (timezone.now() - self.borrow_date).days
        
        settings = LibrarySettings.get_settings()
        overdue = days - settings.grace_period_days
        return max(0, overdue)
    
    def is_overdue(self):
        """Check if book is overdue"""
        return self.get_days_overdue() > 0


class BookReview(models.Model):
    """Book reviews and ratings by members"""
    book = models.ForeignKey(Book, on_delete=models.CASCADE)
    member = models.ForeignKey(Member, on_delete=models.CASCADE)
    rating = models.IntegerField(choices=[(i, i) for i in range(1, 6)])  # 1-5 stars
    review_text = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        unique_together = ['book', 'member']
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.member.name} - {self.book.title} ({self.rating}★)"

class BookReservation(models.Model):
    """Reserve books that are currently unavailable"""
    book = models.ForeignKey(Book, on_delete=models.CASCADE)
    member = models.ForeignKey(Member, on_delete=models.CASCADE)
    reservation_date = models.DateTimeField(auto_now_add=True)
    is_fulfilled = models.BooleanField(default=False)
    fulfilled_date = models.DateTimeField(null=True, blank=True)
    is_cancelled = models.BooleanField(default=False)
    
    class Meta:
        ordering = ['reservation_date']
    
    def __str__(self):
        return f"{self.member.name} reserved {self.book.title}"
