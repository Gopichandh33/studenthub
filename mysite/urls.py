
"""
URL configuration for mysite project.
"""

from django.contrib import admin
from django.contrib.auth.views import LoginView, LogoutView
from django.urls import include, path
from students import views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('students.urls')),
    path(
        'accounts/login/',
        LoginView.as_view(template_name='registration/login.html'),
        name='login',
    ),
    path('accounts/signup/', views.signup, name='signup'),
    path('accounts/logout/', LogoutView.as_view(), name='logout'),
]
