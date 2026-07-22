from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register(r'books', views.BookViewSet)
router.register(r'members', views.MemberViewSet)
router.register(r'borrow-records', views.BorrowRecordViewSet)
router.register(r'reviews', views.BookReviewViewSet)
router.register(r'reservations', views.BookReservationViewSet)

urlpatterns = [
    # API URLs
    path('', include(router.urls)),
    path('borrow/', views.borrow_book, name='api_borrow_book'),
    path('return/', views.return_book, name='api_return_book'),
    path('popular-books/', views.popular_books, name='api_popular_books'),
    path('dashboard-stats/', views.dashboard_stats, name='api_dashboard_stats'),
    path('reserve/', views.reserve_book, name='api_reserve_book'),
]