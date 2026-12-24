import secrets
import string

from django.db import IntegrityError, models, transaction

ALPHABET = string.ascii_letters + string.digits
MAX_ATTEMPTS = 5


def new_code():
    return "".join(secrets.choice(ALPHABET) for _ in range(6))


class URL(models.Model):
    id = models.AutoField(primary_key=True, editable=False)
    url = models.URLField(max_length=2000)
    shortCode = models.CharField(max_length=10, editable=False, unique=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    accessCount = models.IntegerField(default=0)

    def save(self, *args, **kwargs):
        if self.shortCode:
            return super().save(*args, **kwargs)

        # The database decides if a code is free. Checking first and saving
        # later would let two requests take the same one.
        for attempt in range(1, MAX_ATTEMPTS + 1):
            self.shortCode = new_code()
            try:
                with transaction.atomic():
                    return super().save(*args, **kwargs)
            except IntegrityError:
                self.shortCode = ""
                if attempt == MAX_ATTEMPTS:
                    raise

    def __str__(self):
        return self.shortCode
