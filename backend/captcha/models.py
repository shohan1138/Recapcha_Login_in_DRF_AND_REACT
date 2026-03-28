import uuid
import random
from django.db import models
from django.utils import timezone
from datetime import timedelta


CAPTCHA_EXPIRY_MINUTES = 5


class CaptchaSession(models.Model):
    """
    Represents one captcha challenge.
    The frontend gets: id, image_url, options (shuffled list of 4 animal names).
    The correct answer is stored here and never sent to the frontend.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    animal = models.ForeignKey('animals.Animal', on_delete=models.CASCADE)
    # JSON list of 4 animal name strings (includes the correct answer)
    options = models.JSONField()
    created_at = models.DateTimeField(auto_now_add=True)
    is_used = models.BooleanField(default=False)

    def is_valid(self):
        expiry = self.created_at + timedelta(minutes=CAPTCHA_EXPIRY_MINUTES)
        return not self.is_used and timezone.now() < expiry

    def verify(self, answer: str) -> bool:
        """Check answer (case-insensitive) and mark session used."""
        correct = self.animal.name.strip().lower() == answer.strip().lower()
        self.is_used = True
        self.save()
        return correct

    @classmethod
    def create_new(cls):
        from animals.models import Animal
        animals = list(Animal.objects.filter(is_active=True))
        if len(animals) < 4:
            raise ValueError('Need at least 4 active animals in the database.')
        correct = random.choice(animals)
        wrong = random.sample([a for a in animals if a != correct], 3)
        all_options = [correct] + wrong
        random.shuffle(all_options)
        return cls.objects.create(
            animal=correct,
            options=[a.name for a in all_options],
        )

    def __str__(self):
        return f'Captcha({self.animal.name}) {"used" if self.is_used else "active"}'
