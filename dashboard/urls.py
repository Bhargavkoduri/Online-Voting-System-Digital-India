from django.urls import path
from . import views

urlpatterns = [
    path('', views.admin_dashboard, name='admin_dashboard'),
    path('live-votes/', views.live_votes_api, name='live_votes_api'),
    path('candidates/', views.manage_candidates, name='manage_candidates'),
    path('candidates/add/', views.add_candidate, name='add_candidate'),
    path('candidates/<int:candidate_id>/edit/', views.edit_candidate, name='edit_candidate'),
    path('candidates/<int:candidate_id>/delete/', views.delete_candidate, name='delete_candidate'),
    path('voters/', views.view_voters, name='view_voters'),
    path('parties/', views.manage_parties, name='manage_parties'),
    path('parties/add/', views.add_party, name='add_party'),
]

