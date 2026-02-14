from django.shortcuts import render
from .models import Candidate  # Make sure this model exists and is imported

# Main page view
def main_page(request):
    return render(request, 'main.html')

# Register view
def register(request):
    return render(request, 'register.html')

# Login view
def login_view(request):
    return render(request, 'login.html')

# Vote Now view
def vote_now(request):
    # Ensure user is authenticated and has a related 'voter' object
    if not request.user.is_authenticated:
        return render(request, 'login.html', {'error': 'Please log in to vote.'})

    try:
        voter = request.user.voter  # Assumes a OneToOne relationship
    except AttributeError:
        return render(request, 'error.html', {'message': 'Voter profile not found.'})

    candidates = Candidate.objects.filter(constituency=voter.constituency)
    return render(request, 'vote_now.html', {
        'voter': voter,
        'candidates': candidates
    })
