import os
import sys

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'roomkey.settings')
import django
django.setup()

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group

def main():
    username = 'von'
    password = 'vergara'
    email = ''

    User = get_user_model()
    user, created = User.objects.get_or_create(username=username, defaults={'email': email})
    user.is_staff = True
    user.is_superuser = True
    user.set_password(password)
    user.save()

    group, _ = Group.objects.get_or_create(name='Administrator')
    user.groups.add(group)

    action = 'Created' if created else 'Updated'
    print(f"{action} superuser '{username}' and added to 'Administrator' group.")

if __name__ == '__main__':
    try:
        main()
    except Exception as e:
        print('Error:', e)
        sys.exit(1)
