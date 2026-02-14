from django import forms
from .models import Candidate, Vote


class VoteForm(forms.Form):
    """Voting form with radio buttons for candidates"""
    candidate = forms.ModelChoiceField(
        queryset=Candidate.objects.all(),
        widget=forms.RadioSelect(attrs={'class': 'form-check-input'}),
        empty_label=None,
        required=True
    )
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['candidate'].queryset = Candidate.objects.all().order_by('name')

