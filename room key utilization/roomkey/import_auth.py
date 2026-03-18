import json
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group

# Reads auth_fixture.json (dump of auth.user and auth.group produced from SQLite)
# Creates or updates groups and users in the current active database (MySQL after env vars set).

with open('auth_fixture.json', 'r', encoding='utf8') as f:
    data = json.load(f)

User = get_user_model()

# First pass: create groups and record old-group-pk -> name mapping
old_group_map = {}
for obj in data:
    if obj.get('model') == 'auth.group':
        pk = obj.get('pk')
        name = obj.get('fields', {}).get('name')
        if name:
            Group.objects.get_or_create(name=name)
            old_group_map[pk] = name

# Second pass: create/update users and assign groups based on old_group_map
for obj in data:
    if obj.get('model') != 'auth.user':
        continue
    fields = obj.get('fields', {})
    username = fields.get('username')
    if not username:
        continue
    defaults = {
        'is_superuser': fields.get('is_superuser', False),
        'is_staff': fields.get('is_staff', False),
        'is_active': fields.get('is_active', True),
        'email': fields.get('email', ''),
        'first_name': fields.get('first_name', ''),
        'last_name': fields.get('last_name', ''),
    }
    user, created = User.objects.update_or_create(username=username, defaults=defaults)
    # Preserve raw password hash if present
    pwd = fields.get('password')
    if pwd:
        user.password = pwd
        user.save()

    # assign groups if present (fixture stores list of old PKs)
    group_pks = fields.get('groups', [])
    for gpk in group_pks:
        gname = old_group_map.get(gpk)
        if gname:
            try:
                grp = Group.objects.get(name=gname)
                user.groups.add(grp)
            except Group.DoesNotExist:
                pass

print('Import script finished')
