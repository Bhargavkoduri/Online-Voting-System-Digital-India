from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('register-face/', views.register_face, name='register_face'),
    path('save-face/', views.save_face_encoding, name='save_face_encoding'),
    path('verify-face/', views.verify_face, name='verify_face'),
    path('check-face/', views.check_face_match, name='check_face_match'),
]

