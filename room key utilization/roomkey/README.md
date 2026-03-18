# Room Key Utilization (Django)

Quick setup instructions (Windows PowerShell):

1. Create and activate a virtual environment

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

2. Install dependencies

```powershell
pip install -r requirements.txt
```

3. Apply migrations and create a superuser

```powershell
python manage.py migrate
python manage.py createsuperuser
```

4. Run the development server

```powershell
python manage.py runserver
```

5. Open http://127.0.0.1:8000/ to see the home page, and http://127.0.0.1:8000/admin/ for the admin site.

Next steps:
- Add models to `roomkeyutilization/models.py` to represent rooms, keys, and utilization events.
- Register models in `roomkeyutilization/admin.py`.
- Build views, forms, and templates for tracking and reporting room key usage.

Using MySQL (SQLyog)
 - If you prefer to use MySQL instead of SQLite (for example with SQLyog), install the MySQL driver `PyMySQL` (already added to `requirements.txt`).
 - Create a database and a dedicated user in your MySQL server (you can run these SQL commands in SQLyog):

```sql
CREATE DATABASE roomkey_db CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci;
CREATE USER 'roomkey_user'@'localhost' IDENTIFIED BY 'strong_password_here';
GRANT ALL PRIVILEGES ON roomkey_db.* TO 'roomkey_user'@'localhost';
FLUSH PRIVILEGES;
```

 - Set environment variables (PowerShell) so Django uses MySQL:

```powershell
$env:USE_MYSQL = '1'
$env:DB_NAME = 'roomkey_db'
$env:DB_USER = 'roomkey_user'
$env:DB_PASSWORD = 'strong_password_here'
$env:DB_HOST = '127.0.0.1'
$env:DB_PORT = '3306'
```

 - Install requirements and run migrations against MySQL:

```powershell
pip install -r requirements.txt
python manage.py migrate
```

 - If everything runs, create a superuser and start the server as before.

Notes:
 - On Windows `mysqlclient` can be difficult to install; `PyMySQL` is a pure-Python alternative and is configured in the project to work with Django.
 - For production deployments you should secure credentials using a secrets manager or environment configuration (don't keep plain passwords in source). Also set `DEBUG=False` and configure `ALLOWED_HOSTS`.
