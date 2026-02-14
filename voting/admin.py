from django.contrib import admin
from .models import Party, Candidate, Vote


@admin.register(Party)
class PartyAdmin(admin.ModelAdmin):
    list_display = ['name', 'symbol_url']
    search_fields = ['name']


@admin.register(Candidate)
class CandidateAdmin(admin.ModelAdmin):
    list_display = ['name', 'party', 'get_vote_count']
    list_filter = ['party']
    search_fields = ['name', 'party__name']
    
    def get_vote_count(self, obj):
        return obj.get_vote_count()
    get_vote_count.short_description = 'Votes'


@admin.register(Vote)
class VoteAdmin(admin.ModelAdmin):
    list_display = ['user', 'candidate', 'timestamp']
    list_filter = ['timestamp', 'candidate__party']
    search_fields = ['user__username', 'candidate__name']
    readonly_fields = ['timestamp']
