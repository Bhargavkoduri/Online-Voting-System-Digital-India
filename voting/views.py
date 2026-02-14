from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Count
from .models import Candidate, Vote, Party
from .forms import VoteForm


@login_required
def candidate_list(request):
    """Display list of all candidates"""
    candidates = Candidate.objects.all().select_related('party').order_by('name')
    
    # Check if user has already voted
    has_voted = Vote.objects.filter(user=request.user).exists()
    
    return render(request, 'voting/candidate_list.html', {
        'candidates': candidates,
        'has_voted': has_voted
    })


@login_required
def vote_now(request):
    """Voting page with radio buttons"""
    # Check face verification
    if not request.session.get('face_verified', False):
        messages.warning(request, 'Please verify your face before voting.')
        return redirect('verify_face')
    
    # Check if user has already voted
    existing_vote = Vote.objects.filter(user=request.user).first()
    if existing_vote:
        messages.warning(request, 'You have already voted!')
        return redirect('voting:results')
    
    if request.method == 'POST':
        candidate_id = request.POST.get('candidate')
        if candidate_id:
            try:
                candidate = Candidate.objects.get(id=candidate_id)
                # Check if user already voted
                if Vote.objects.filter(user=request.user).exists():
                    messages.warning(request, 'You have already voted!')
                    return redirect('voting:results')
                # Create vote
                Vote.objects.create(user=request.user, candidate=candidate)
                # Clear face verification from session after voting
                request.session.pop('face_verified', None)
                messages.success(request, f'Your vote for {candidate.name} has been recorded!')
                return redirect('voting:results')
            except Candidate.DoesNotExist:
                messages.error(request, 'Invalid candidate selected.')
        else:
            messages.error(request, 'Please select a candidate.')
    
    candidates = Candidate.objects.all().select_related('party').order_by('name')
    return render(request, 'voting/vote_now.html', {
        'candidates': candidates
    })


def results(request):
    """Results page showing vote counts and winner"""
    candidates = Candidate.objects.annotate(
        vote_count=Count('votes')
    ).order_by('-vote_count')
    
    total_votes = Vote.objects.count()
    
    # Determine winner
    winner = None
    if candidates.exists():
        max_votes = candidates.first().vote_count
        if max_votes > 0:
            winner = candidates.first()
    
    return render(request, 'voting/results.html', {
        'candidates': candidates,
        'total_votes': total_votes,
        'winner': winner
    })
