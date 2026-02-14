from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('accounts.urls')),  # Home, Register, Login, Logout
    path('voting/', include(('voting.urls', 'voting'), namespace='voting')),  # Candidates, Vote, Results
    path('dashboard/', include(('dashboard.urls', 'dashboard'), namespace='dashboard')),  # Admin Dashboard
]
