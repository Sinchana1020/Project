from django.urls import path
from .views import *

urlpatterns = [
    path('', home, name='users-home'),
    path('register/', RegisterView.as_view(), name='users-register'),
    path('profile/', profile, name='users-profile'),
    path('checkwebsite/', checkwebsite, name='checkwebsite'),
    path('checkurl/', checkurl, name='checkurl'),
    path('feedback/', feedback, name='feedback'),
]
