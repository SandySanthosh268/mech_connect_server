from django.urls import path
from . import views

urlpatterns = [
    path('auth/register/', views.RegisterView.as_view(), name='register'),
    path('auth/login/', views.LoginView.as_view(), name='login'),
    path('users/me/', views.ProfileView.as_view(), name='profile'),
    path('customers/profile/', views.CustomerProfileUpdateView.as_view(), name='customer-profile'),
]
