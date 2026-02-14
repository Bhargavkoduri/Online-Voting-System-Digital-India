from django.urls import path
from .views import vote_now

urlpatterns = [
    path('vote-now/', vote_now, name='vote_now'),
]
