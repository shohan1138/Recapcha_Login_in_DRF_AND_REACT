"""
Seed the Animal table with sample animals using publicly available images.
Run with:  python manage.py seed_animals
"""
import urllib.request
import os
from django.core.management.base import BaseCommand
from django.core.files.base import ContentFile
from animals.models import Animal

ANIMALS = [
    ('Lion',     'https://upload.wikimedia.org/wikipedia/commons/thumb/7/73/Lion_waiting_in_Namibia.jpg/320px-Lion_waiting_in_Namibia.jpg'),
    ('Elephant', 'https://upload.wikimedia.org/wikipedia/commons/thumb/3/37/African_Bush_Elephant.jpg/320px-African_Bush_Elephant.jpg'),
    ('Penguin',  'https://upload.wikimedia.org/wikipedia/commons/thumb/0/08/South_Shetland-2016-Deception_Island%E2%80%93Chinstrap_penguin_%28Pygoscelis_antarctica%29_04.jpg/320px-South_Shetland-2016-Deception_Island%E2%80%93Chinstrap_penguin_%28Pygoscelis_antarctica%29_04.jpg'),
    ('Zebra',    'https://upload.wikimedia.org/wikipedia/commons/thumb/e/e3/Plains_Zebra_Equus_quagga.jpg/320px-Plains_Zebra_Equus_quagga.jpg'),
    ('Giraffe',  'https://upload.wikimedia.org/wikipedia/commons/thumb/9/9e/Giraffe_Mikumi_National_Park.jpg/213px-Giraffe_Mikumi_National_Park.jpg'),
    ('Tiger',    'https://upload.wikimedia.org/wikipedia/commons/thumb/3/3f/Walking_tiger_female.jpg/320px-Walking_tiger_female.jpg'),
    ('Gorilla',  'https://upload.wikimedia.org/wikipedia/commons/thumb/0/00/Western_gorilla_%28Gorilla_gorilla%29_2.jpg/240px-Western_gorilla_%28Gorilla_gorilla%29_2.jpg'),
    ('Flamingo', 'https://upload.wikimedia.org/wikipedia/commons/thumb/a/a6/Pink_flamingo_wade.jpg/213px-Pink_flamingo_wade.jpg'),
    ('Cheetah',  'https://upload.wikimedia.org/wikipedia/commons/thumb/0/09/The_Cheetah_%285987959429%29.jpg/320px-The_Cheetah_%285987959429%29.jpg'),
    ('Kangaroo', 'https://upload.wikimedia.org/wikipedia/commons/thumb/e/e1/Eastern_grey_kangaroo_dec07.jpg/240px-Eastern_grey_kangaroo_dec07.jpg'),
    ('Dolphin',  'https://upload.wikimedia.org/wikipedia/commons/thumb/1/10/Tursiops_truncatus_01.jpg/320px-Tursiops_truncatus_01.jpg'),
    ('Panda',    'https://upload.wikimedia.org/wikipedia/commons/thumb/0/0f/Grosser_Panda.JPG/320px-Grosser_Panda.JPG'),
]


class Command(BaseCommand):
    help = 'Seed the database with animal images'

    def handle(self, *args, **options):
        headers = {'User-Agent': 'Mozilla/5.0'}
        for name, url in ANIMALS:
            if Animal.objects.filter(name=name).exists():
                self.stdout.write(f'  Skipping {name} (already exists)')
                continue
            try:
                req = urllib.request.Request(url, headers=headers)
                with urllib.request.urlopen(req, timeout=10) as resp:
                    image_data = resp.read()
                ext = url.split('.')[-1].split('?')[0] or 'jpg'
                filename = f'{name.lower()}.{ext}'
                animal = Animal(name=name)
                animal.image.save(filename, ContentFile(image_data), save=True)
                self.stdout.write(self.style.SUCCESS(f'  Added {name}'))
            except Exception as e:
                self.stdout.write(self.style.ERROR(f'  Failed {name}: {e}'))

        self.stdout.write(self.style.SUCCESS('Done seeding animals.'))
