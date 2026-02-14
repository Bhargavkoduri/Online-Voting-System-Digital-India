from django.conf import settings
from django.db import models


class Party(models.Model):
    """Political party model"""
    name = models.CharField(max_length=100, unique=True)
    symbol = models.ImageField(upload_to='party_symbols/', blank=True, null=True)
    symbol_url = models.URLField(blank=True, help_text="URL to party symbol image")
    
    def __str__(self):
        return self.name


class Candidate(models.Model):
    """Candidate model for elections"""
    name = models.CharField(max_length=100)
    party = models.ForeignKey(Party, on_delete=models.CASCADE, related_name='candidates')
    photo = models.ImageField(upload_to='candidate_photos/', blank=True, null=True)
    symbol_url = models.URLField(blank=True, help_text="URL to candidate/party symbol")
    
    class Meta:
        ordering = ['name']
    
    def __str__(self):
        return f"{self.name} ({self.party.name})"
    
    def get_vote_count(self):
        """Get total votes for this candidate"""
        return self.votes.count()


class Vote(models.Model):
    """Vote model - one vote per user"""
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='votes')
    candidate = models.ForeignKey(Candidate, on_delete=models.CASCADE, related_name='votes')
    timestamp = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ['user', 'candidate']  # Prevent duplicate votes
        ordering = ['-timestamp']
    
    def __str__(self):
        return f"Vote by {self.user.username} for {self.candidate.name}"
