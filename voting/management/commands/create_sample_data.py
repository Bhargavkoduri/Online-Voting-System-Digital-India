from django.core.management.base import BaseCommand
from voting.models import Party, Candidate


class Command(BaseCommand):
    help = 'Creates sample parties and candidates for testing'

    def handle(self, *args, **options):
        # Create parties
        parties_data = [
            {'name': 'Bharatiya Janata Party', 'symbol_url': 'https://upload.wikimedia.org/wikipedia/en/thumb/1/1e/Bharatiya_Janata_Party_logo.svg/200px-Bharatiya_Janata_Party_logo.svg.png'},
            {'name': 'Indian National Congress', 'symbol_url': 'https://upload.wikimedia.org/wikipedia/en/thumb/4/4c/Indian_National_Congress_hand_logo.svg/200px-Indian_National_Congress_hand_logo.svg.png'},
            {'name': 'Aam Aadmi Party', 'symbol_url': 'https://upload.wikimedia.org/wikipedia/en/thumb/5/55/Aam_Aadmi_Party_logo.svg/200px-Aam_Aadmi_Party_logo.svg.png'},
        ]
        
        # Create candidates
        candidates_data = [
            {'name': 'Anil Patel', 'party_name': 'Bharatiya Janata Party', 'symbol_url': 'https://upload.wikimedia.org/wikipedia/en/thumb/1/1e/Bharatiya_Janata_Party_logo.svg/200px-Bharatiya_Janata_Party_logo.svg.png'},
            {'name': 'Riya Sharma', 'party_name': 'Indian National Congress', 'symbol_url': 'https://upload.wikimedia.org/wikipedia/en/thumb/4/4c/Indian_National_Congress_hand_logo.svg/200px-Indian_National_Congress_hand_logo.svg.png'},
            {'name': 'Sunil Verma', 'party_name': 'Aam Aadmi Party', 'symbol_url': 'https://upload.wikimedia.org/wikipedia/en/thumb/5/55/Aam_Aadmi_Party_logo.svg/200px-Aam_Aadmi_Party_logo.svg.png'},
        ]
        
        # Create or get parties
        parties = {}
        for party_data in parties_data:
            party, created = Party.objects.get_or_create(
                name=party_data['name'],
                defaults={'symbol_url': party_data['symbol_url']}
            )
            parties[party_data['name']] = party
            if created:
                self.stdout.write(self.style.SUCCESS(f'Created party: {party.name}'))
            else:
                self.stdout.write(f'Party already exists: {party.name}')
        
        # Create candidates
        for candidate_data in candidates_data:
            party = parties.get(candidate_data['party_name'])
            if party:
                candidate, created = Candidate.objects.get_or_create(
                    name=candidate_data['name'],
                    party=party,
                    defaults={'symbol_url': candidate_data['symbol_url']}
                )
                if created:
                    self.stdout.write(self.style.SUCCESS(f'Created candidate: {candidate.name} ({candidate.party.name})'))
                else:
                    self.stdout.write(f'Candidate already exists: {candidate.name}')
        
        self.stdout.write(self.style.SUCCESS('\nSample data created successfully!'))

