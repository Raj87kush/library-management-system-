from django.contrib import admin
from django.urls import path, include
from django.contrib.auth import views as auth_views
from library import views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/', include('library.urls')),
    path('', views.dashboard, name='dashboard'),
    path('login/', auth_views.LoginView.as_view(template_name='registration/login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
    path('signup/', views.signup_view, name='signup'),
    path('books/', views.books_page, name='books_page'),
    path('members/', views.members_page, name='members_page'),
    path('borrow/', views.borrow_page, name='borrow_page'),
    path('popular/', views.popular_books_page, name='popular_books_page'),
]