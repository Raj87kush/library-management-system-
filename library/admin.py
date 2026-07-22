from django.contrib import admin
from django.utils.html import format_html
from django.db.models import Sum, Count, Q
from django.utils import timezone
from .models import Book, Member, BorrowRecord, LibrarySettings, BookReview, BookReservation

@admin.register(Book)
class BookAdmin(admin.ModelAdmin):
    list_display = ['title', 'author', 'isbn', 'genre', 'available_copies', 'total_copies', 'rating_display', 'times_borrowed', 'availability_status']
    list_filter = ['genre', 'author', 'publication_year']
    search_fields = ['title', 'author', 'isbn']
    ordering = ['title']
    list_per_page = 20
    
    def availability_status(self, obj):
        if obj.available_copies > 0:
            return format_html(
                '<span style="color: green; font-weight: bold;">✓ Available</span>'
            )
        return format_html(
            '<span style="color: red; font-weight: bold;">✗ Not Available</span>'
        )
    availability_status.short_description = 'Status'
    
    def rating_display(self, obj):
        rating = obj.average_rating()
        if rating > 0:
            stars = '⭐' * int(rating)
            return format_html(
                '<span style="color: #ffc107;">{} ({:.1f})</span>',
                stars, rating
            )
        return format_html('<span style="color: gray;">No ratings</span>')
    rating_display.short_description = 'Rating'

@admin.register(Member)
class MemberAdmin(admin.ModelAdmin):
    list_display = ['name', 'email', 'phone', 'created_at', 'active_borrows', 'total_late_fees']
    search_fields = ['name', 'email', 'phone']
    ordering = ['name']
    list_per_page = 20
    
    def active_borrows(self, obj):
        count = BorrowRecord.objects.filter(member=obj, is_returned=False).count()
        if count > 0:
            return format_html(
                '<span style="background-color: #ffc107; color: white; padding: 3px 10px; border-radius: 10px;">{}</span>',
                count
            )
        return format_html('<span style="color: gray;">0</span>')
    active_borrows.short_description = 'Active Borrows'
    
    def total_late_fees(self, obj):
        total = BorrowRecord.objects.filter(
            member=obj, 
            late_fee__gt=0
        ).aggregate(total=Sum('late_fee'))['total'] or 0
        
        unpaid = BorrowRecord.objects.filter(
            member=obj, 
            late_fee__gt=0,
            late_fee_paid=False
        ).aggregate(total=Sum('late_fee'))['total'] or 0
        
        if unpaid > 0:
            return format_html(
                '<span style="color: red; font-weight: bold;">${:.2f} (${:.2f} unpaid)</span>',
                total, unpaid
            )
        elif total > 0:
            return format_html(
                '<span style="color: green;">${:.2f} (all paid)</span>',
                total
            )
        return format_html('<span style="color: gray;">$0.00</span>')
    total_late_fees.short_description = 'Late Fees'

@admin.register(BorrowRecord)
class BorrowRecordAdmin(admin.ModelAdmin):
    list_display = ['member', 'book', 'borrow_date', 'due_date', 'return_date', 'days_overdue', 'late_fee_display', 'payment_status', 'status_badge']
    list_filter = ['is_returned', 'late_fee_paid', 'borrow_date', 'due_date']
    search_fields = ['member__name', 'book__title']
    ordering = ['-borrow_date']
    list_per_page = 20
    readonly_fields = ['borrow_date', 'calculated_late_fee']
    
    fieldsets = (
        ('Borrow Information', {
            'fields': ('member', 'book', 'borrow_date', 'due_date')
        }),
        ('Return Information', {
            'fields': ('is_returned', 'return_date')
        }),
        ('Late Fee Information', {
            'fields': ('calculated_late_fee', 'late_fee', 'late_fee_paid'),
            'description': 'Late fees are calculated automatically based on library settings.'
        }),
    )
    
    def calculated_late_fee(self, obj):
        if obj.return_date:
            fee = obj.calculate_late_fee()
            return format_html(
                '<span style="font-size: 16px; font-weight: bold; color: #dc3545;">${:.2f}</span>',
                fee
            )
        return "Not returned yet"
    calculated_late_fee.short_description = 'Calculated Late Fee'
    
    def days_overdue(self, obj):
        days = obj.get_days_overdue()
        if days > 0:
            return format_html(
                '<span style="background-color: #dc3545; color: white; padding: 3px 10px; border-radius: 10px; font-weight: bold;">{} days</span>',
                days
            )
        return format_html('<span style="color: green;">On time</span>')
    days_overdue.short_description = 'Days Overdue'
    
    def late_fee_display(self, obj):
        if obj.late_fee > 0:
            return format_html(
                '<span style="font-size: 14px; font-weight: bold; color: #dc3545;">${:.2f}</span>',
                obj.late_fee
            )
        return format_html('<span style="color: gray;">$0.00</span>')
    late_fee_display.short_description = 'Late Fee'
    
    def payment_status(self, obj):
        if obj.late_fee > 0:
            if obj.late_fee_paid:
                return format_html(
                    '<span style="background-color: #28a745; color: white; padding: 3px 10px; border-radius: 10px;">✓ Paid</span>'
                )
            return format_html(
                '<span style="background-color: #dc3545; color: white; padding: 3px 10px; border-radius: 10px;">✗ Unpaid</span>'
            )
        return format_html('<span style="color: gray;">N/A</span>')
    payment_status.short_description = 'Payment'
    
    def status_badge(self, obj):
        if obj.is_returned:
            return format_html(
                '<span style="background-color: #28a745; color: white; padding: 5px 15px; border-radius: 15px; font-weight: bold;">Returned</span>'
            )
        elif obj.is_overdue():
            return format_html(
                '<span style="background-color: #dc3545; color: white; padding: 5px 15px; border-radius: 15px; font-weight: bold;">Overdue</span>'
            )
        return format_html(
            '<span style="background-color: #ffc107; color: white; padding: 5px 15px; border-radius: 15px; font-weight: bold;">Borrowed</span>'
        )
    status_badge.short_description = 'Status'
    
    actions = ['mark_as_paid', 'calculate_late_fees']
    
    def mark_as_paid(self, request, queryset):
        updated = queryset.update(late_fee_paid=True)
        self.message_user(request, f'{updated} late fee(s) marked as paid.')
    mark_as_paid.short_description = 'Mark selected late fees as paid'
    
    def calculate_late_fees(self, request, queryset):
        count = 0
        for record in queryset:
            if record.return_date:
                fee = record.calculate_late_fee()
                record.late_fee = fee
                record.save()
                count += 1
        self.message_user(request, f'Calculated late fees for {count} record(s).')
    calculate_late_fees.short_description = 'Calculate late fees for selected records'

@admin.register(LibrarySettings)
class LibrarySettingsAdmin(admin.ModelAdmin):
    list_display = ['late_fee_per_day', 'grace_period_days', 'max_borrow_days']
    
    fieldsets = (
        ('Late Fee Settings', {
            'fields': ('late_fee_per_day', 'grace_period_days'),
            'description': 'Configure late fee charges and grace period.'
        }),
        ('Borrow Settings', {
            'fields': ('max_borrow_days',),
            'description': 'Maximum number of days a book can be borrowed.'
        }),
    )
    
    def has_add_permission(self, request):
        # Only allow one settings object
        return not LibrarySettings.objects.exists()
    
    def has_delete_permission(self, request, obj=None):
        # Don't allow deletion of settings
        return False

# Customize admin site
admin.site.site_header = "Library Management System Admin"
admin.site.site_title = "Library Admin"
admin.site.index_title = "Welcome to Library Management System"


@admin.register(BookReview)
class BookReviewAdmin(admin.ModelAdmin):
    list_display = ['book', 'member', 'rating_stars', 'review_preview', 'created_at']
    list_filter = ['rating', 'created_at']
    search_fields = ['book__title', 'member__name', 'review_text']
    ordering = ['-created_at']
    list_per_page = 20
    
    def rating_stars(self, obj):
        stars = '⭐' * obj.rating
        return format_html('<span style="color: #ffc107; font-size: 16px;">{}</span>', stars)
    rating_stars.short_description = 'Rating'
    
    def review_preview(self, obj):
        if obj.review_text:
            preview = obj.review_text[:50] + '...' if len(obj.review_text) > 50 else obj.review_text
            return preview
        return format_html('<span style="color: gray;">No review text</span>')
    review_preview.short_description = 'Review'

@admin.register(BookReservation)
class BookReservationAdmin(admin.ModelAdmin):
    list_display = ['book', 'member', 'reservation_date', 'status_badge', 'fulfilled_date']
    list_filter = ['is_fulfilled', 'is_cancelled', 'reservation_date']
    search_fields = ['book__title', 'member__name']
    ordering = ['-reservation_date']
    list_per_page = 20
    actions = ['mark_as_fulfilled', 'cancel_reservations']
    
    def status_badge(self, obj):
        if obj.is_cancelled:
            return format_html(
                '<span style="background-color: #6c757d; color: white; padding: 5px 15px; border-radius: 15px;">Cancelled</span>'
            )
        elif obj.is_fulfilled:
            return format_html(
                '<span style="background-color: #28a745; color: white; padding: 5px 15px; border-radius: 15px;">Fulfilled</span>'
            )
        return format_html(
            '<span style="background-color: #ffc107; color: white; padding: 5px 15px; border-radius: 15px;">Pending</span>'
        )
    status_badge.short_description = 'Status'
    
    def mark_as_fulfilled(self, request, queryset):
        from django.utils import timezone
        updated = queryset.update(is_fulfilled=True, fulfilled_date=timezone.now())
        self.message_user(request, f'{updated} reservation(s) marked as fulfilled.')
    mark_as_fulfilled.short_description = 'Mark selected as fulfilled'
    
    def cancel_reservations(self, request, queryset):
        updated = queryset.update(is_cancelled=True)
        self.message_user(request, f'{updated} reservation(s) cancelled.')
    cancel_reservations.short_description = 'Cancel selected reservations'
