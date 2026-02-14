from django.urls import path
from . import views

urlpatterns = [
    path('candidates/', views.candidate_list, name='candidate_list'),
    path('vote/', views.vote_now, name='vote_now'),
    path('results/', views.results, name='results'),
]

