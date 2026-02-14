from django.conf import settings
from django.db import models

# Optional: Party model
class Party(models.Model):
    name = models.CharField(max_length=100)
    symbol = models.ImageField(upload_to='party_symbols/')

    def __str__(self):
        return self.name


class Constituency(models.Model):
    name = models.CharField(max_length=100)

    def __str__(self):
        return self.name


class Voter(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    aadhar_number = models.CharField(max_length=12, unique=True)
    constituency = models.ForeignKey(Constituency, on_delete=models.SET_NULL, null=True)
    has_voted = models.BooleanField(default=False)

    def __str__(self):
        return self.user.get_full_name()


class Candidate(models.Model):
    name = models.CharField(max_length=100)
    party = models.ForeignKey(Party, on_delete=models.CASCADE)
    constituency = models.ForeignKey(Constituency, on_delete=models.CASCADE)
    symbol_url = models.URLField(blank=True)

    def __str__(self):
        return f"{self.name} ({self.party.name})"


class Vote(models.Model):
    voter = models.OneToOneField(Voter, on_delete=models.CASCADE)
    candidate = models.ForeignKey(Candidate, on_delete=models.CASCADE)
    timestamp = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Vote by {self.voter.user.username} for {self.candidate.name}"
