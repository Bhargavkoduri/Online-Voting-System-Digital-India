from django.contrib.auth.models import AbstractUser
from django.db import models
import json


class User(AbstractUser):
    """Custom user with voter/admin roles and demographic info."""

    class Roles(models.TextChoices):
        ADMIN = 'admin', 'Admin'
        VOTER = 'voter', 'Voter'

    phone = models.CharField(max_length=15, blank=True)
    aadhaar = models.CharField(max_length=12, blank=True)
    age = models.PositiveIntegerField(null=True, blank=True)
    address = models.TextField(blank=True)
    role = models.CharField(
        max_length=10,
        choices=Roles,
        default=Roles.VOTER,
    )
    # Face encoding stored as JSON array of 128 floats
    face_encoding = models.TextField(blank=True, null=True, help_text="JSON array of 128 float values representing face embedding")

    def is_admin(self) -> bool:
        return self.role == self.Roles.ADMIN

    def is_voter(self) -> bool:
        return self.role == self.Roles.VOTER
    
    def get_face_encoding(self):
        """Get face encoding as a list of floats"""
        if self.face_encoding:
            try:
                return json.loads(self.face_encoding)
            except (json.JSONDecodeError, TypeError):
                return None
        return None
    
    def set_face_encoding(self, encoding_list):
        """Set face encoding from a list of floats"""
        if encoding_list:
            self.face_encoding = json.dumps(encoding_list)
        else:
            self.face_encoding = None
    
    def has_face_encoding(self):
        """Check if user has a registered face encoding"""
        return bool(self.face_encoding)
