import os
import sys
import django

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'roomkey.settings')
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
django.setup()

from roomkeyutilization.models import Instructor

# Create sample instructors
instructors_data = [
    {'name': 'Cherry Gumiran', 'department': 'CCSICT'},
    {'name': 'Dr. Juan dela Cruz', 'department': 'Information Technology'},
    {'name': 'Prof. M. Gumiran', 'department': 'CCSICT'},
    {'name': 'Prof. Maria Santos', 'department': 'Computer Science'},
]

for data in instructors_data:
    instructor, created = Instructor.objects.get_or_create(
        name=data['name'],
        defaults={'department': data['department']}
    )
    if created:
        print(f"Created instructor: {instructor.name}")
    else:
        print(f"Instructor already exists: {instructor.name}")

print(f"Total instructors: {Instructor.objects.count()}")