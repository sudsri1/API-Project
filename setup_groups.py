import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'LittleLemon.settings')
django.setup()

from django.contrib.auth.models import Group

# Create manager group
manager_group, created = Group.objects.get_or_create(name='manager')
print(f"Manager group: {'created' if created else 'already exists'}")

# Create delivery group
delivery_group, created = Group.objects.get_or_create(name='delivery')
print(f"Delivery group: {'created' if created else 'already exists'}")

print("Groups setup complete!")
