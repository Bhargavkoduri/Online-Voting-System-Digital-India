from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from django.db.models import Count, Q
from django.http import JsonResponse
from django.utils import timezone
from datetime import timedelta
from accounts.models import User
from voting.models import Candidate, Vote, Party


def is_admin(user):
    """Check if user is admin"""
    return user.is_authenticated and user.is_admin()


@login_required
@user_passes_test(is_admin)
def admin_dashboard(request):
    """Admin dashboard with statistics and live votes"""
    total_voters = User.objects.filter(role=User.Roles.VOTER).count()
    total_candidates = Candidate.objects.count()
    total_votes = Vote.objects.count()
    
    # Calculate turnout (voters who have voted)
    voters_who_voted = Vote.objects.values('user').distinct().count()
    turnout_percentage = (voters_who_voted / total_voters * 100) if total_voters > 0 else 0
    
    # Votes by candidate with percentages
    candidate_votes = Candidate.objects.annotate(
        vote_count=Count('votes')
    ).order_by('-vote_count')
    
    # Calculate percentages for each candidate
    for candidate in candidate_votes:
        candidate.vote_percentage = (candidate.vote_count / total_votes * 100) if total_votes > 0 else 0
    
    # Votes by party
    party_votes = Party.objects.annotate(
        vote_count=Count('candidates__votes')
    ).order_by('-vote_count')
    
    # Recent votes (last 10) for live tracking
    recent_votes = Vote.objects.select_related('user', 'candidate', 'candidate__party').order_by('-timestamp')[:10]
    
    # Votes in last hour
    one_hour_ago = timezone.now() - timedelta(hours=1)
    votes_last_hour = Vote.objects.filter(timestamp__gte=one_hour_ago).count()
    
    context = {
        'total_voters': total_voters,
        'total_candidates': total_candidates,
        'total_votes': total_votes,
        'voters_who_voted': voters_who_voted,
        'turnout_percentage': round(turnout_percentage, 2),
        'candidate_votes': candidate_votes,
        'party_votes': party_votes,
        'recent_votes': recent_votes,
        'votes_last_hour': votes_last_hour,
    }
    
    return render(request, 'dashboard/admin_dashboard.html', context)


@login_required
@user_passes_test(is_admin)
def live_votes_api(request):
    """API endpoint for live vote updates (AJAX)"""
    total_votes = Vote.objects.count()
    recent_votes = Vote.objects.select_related('user', 'candidate', 'candidate__party').order_by('-timestamp')[:10]
    
    # Get vote counts per candidate
    candidate_votes = Candidate.objects.annotate(
        vote_count=Count('votes')
    ).order_by('-vote_count')
    
    votes_data = []
    for candidate in candidate_votes:
        percentage = (candidate.vote_count / total_votes * 100) if total_votes > 0 else 0
        votes_data.append({
            'id': candidate.id,
            'name': candidate.name,
            'party': candidate.party.name,
            'votes': candidate.vote_count,
            'percentage': round(percentage, 1)
        })
    
    recent_votes_data = []
    for vote in recent_votes:
        recent_votes_data.append({
            'voter': vote.user.username,
            'candidate': vote.candidate.name,
            'party': vote.candidate.party.name,
            'time': vote.timestamp.strftime('%H:%M:%S')
        })
    
    return JsonResponse({
        'total_votes': total_votes,
        'candidates': votes_data,
        'recent_votes': recent_votes_data
    })


@login_required
@user_passes_test(is_admin)
def manage_candidates(request):
    """Add/Edit/Delete candidates"""
    candidates = Candidate.objects.all().select_related('party').order_by('name')
    parties = Party.objects.all().order_by('name')
    
    return render(request, 'dashboard/manage_candidates.html', {
        'candidates': candidates,
        'parties': parties
    })


@login_required
@user_passes_test(is_admin)
def add_candidate(request):
    """Add new candidate"""
    if request.method == 'POST':
        name = request.POST.get('name')
        party_id = request.POST.get('party')
        symbol_url = request.POST.get('symbol_url', '')
        
        if name and party_id:
            party = get_object_or_404(Party, id=party_id)
            Candidate.objects.create(
                name=name,
                party=party,
                symbol_url=symbol_url
            )
            messages.success(request, f'Candidate {name} added successfully!')
            return redirect('dashboard:manage_candidates')
        else:
            messages.error(request, 'Please fill all required fields.')
    
    parties = Party.objects.all().order_by('name')
    return render(request, 'dashboard/add_candidate.html', {'parties': parties})


@login_required
@user_passes_test(is_admin)
def edit_candidate(request, candidate_id):
    """Edit existing candidate"""
    candidate = get_object_or_404(Candidate, id=candidate_id)
    
    if request.method == 'POST':
        candidate.name = request.POST.get('name', candidate.name)
        party_id = request.POST.get('party')
        candidate.symbol_url = request.POST.get('symbol_url', candidate.symbol_url)
        
        if party_id:
            candidate.party = get_object_or_404(Party, id=party_id)
        
        candidate.save()
        messages.success(request, f'Candidate {candidate.name} updated successfully!')
        return redirect('dashboard:manage_candidates')
    
    parties = Party.objects.all().order_by('name')
    return render(request, 'dashboard/edit_candidate.html', {
        'candidate': candidate,
        'parties': parties
    })


@login_required
@user_passes_test(is_admin)
def delete_candidate(request, candidate_id):
    """Delete candidate"""
    candidate = get_object_or_404(Candidate, id=candidate_id)
    
    if request.method == 'POST':
        candidate_name = candidate.name
        candidate.delete()
        messages.success(request, f'Candidate {candidate_name} deleted successfully!')
        return redirect('dashboard:manage_candidates')
    
    return render(request, 'dashboard/delete_candidate.html', {'candidate': candidate})


@login_required
@user_passes_test(is_admin)
def view_voters(request):
    """View all registered voters"""
    voters = User.objects.filter(role=User.Roles.VOTER).order_by('username')
    
    # Add vote status for each voter
    for voter in voters:
        vote = Vote.objects.filter(user=voter).first()
        voter.has_voted = vote is not None
        if vote:
            voter.voted_for = vote.candidate.name
            voter.vote_time = vote.timestamp
    
    return render(request, 'dashboard/view_voters.html', {'voters': voters})


@login_required
@user_passes_test(is_admin)
def manage_parties(request):
    """Add/Edit/Delete parties"""
    parties = Party.objects.all().order_by('name')
    return render(request, 'dashboard/manage_parties.html', {'parties': parties})


@login_required
@user_passes_test(is_admin)
def add_party(request):
    """Add new party"""
    if request.method == 'POST':
        name = request.POST.get('name')
        symbol_url = request.POST.get('symbol_url', '')
        
        if name:
            Party.objects.create(name=name, symbol_url=symbol_url)
            messages.success(request, f'Party {name} added successfully!')
            return redirect('dashboard:manage_parties')
        else:
            messages.error(request, 'Please provide a party name.')
    
    return render(request, 'dashboard/add_party.html')
