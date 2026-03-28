from django.db import models


class Animal(models.Model):
    name = models.CharField(max_length=100, unique=True)
    # Store image in media/animals/ or use a URL
    image = models.ImageField(upload_to='animals/')
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.name

    class Meta:
        ordering = ['name']
