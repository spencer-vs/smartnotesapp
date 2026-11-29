from django.db import models
from django.contrib.auth.models import AbstractUser


class CustomUser(AbstractUser):
    city = models.CharField(max_length=100, null=True, blank=True)
    state = models.CharField(max_length=100, null=True, blank=True)
    phone = models.CharField(max_length=11, null=True, blank=True)
    address = models.TextField(max_length=150, null=True, blank=True)
    email = models.EmailField(unique=True, null=True, blank=True)
    is_beta_tester = models.BooleanField(default=False)

    # Existing users are treated as returning users.
    # New registrations explicitly set this to False.
    has_logged_in_before = models.BooleanField(default=True)

    def __str__(self):
        return self.username