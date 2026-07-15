# College Office Automation System

A Django web application for colleges to manage **attendance, marks, and teacher availability**, with **role-based access** for Admins, Teachers, and Students — plus a simulated **parent notification system** for absences.

Built as a portfolio project demonstrating full-stack web development with Django: custom user authentication, role-based dashboards, database design, and CRUD workflows.

## Features

- **Role-based access control** — a single login serves three distinct experiences (Admin / Teacher / Student), each seeing only what's relevant to them
- **Attendance tracking** — teachers mark daily attendance per subject; students see live attendance percentages per subject
- **Marks management** — teachers enter marks across exam types (Internal 1, Internal 2, Final); students view results instantly
- **Teacher availability status** — teachers toggle Available / In Class / On Leave, visible institution-wide
- **Simulated parent notifications** — automatically logs a "parent SMS" whenever a student is marked absent (architected to plug into a real SMS gateway like Twilio in production)
- **Admin overview dashboard** — institution-wide stats, plus full record management via Django's built-in admin panel
- **Seed script** — one command populates 500+ students, teachers, classes, subjects, attendance history, and marks for instant demoing

## Tech Stack

`Python` `Django` `SQLite` (default) / `MySQL` (optional) `HTML/CSS`

## Repository Structure

```
college-office-automation/
├── accounts/                  # Custom user model + login/logout/role-routing
├── academics/                 # Core app: classes, subjects, attendance, marks, notifications
│   └── management/commands/
│       └── seed_data.py       # Populates realistic demo data
├── college_automation/        # Project settings, URLs, WSGI/ASGI
├── templates/                 # HTML templates (base layout + role dashboards)
├── static/css/                # Stylesheet
├── manage.py
├── requirements.txt
└── README.md
```

## How to Run

### 1. Set up a virtual environment (recommended)

```bash
python -m venv venv

# Windows
venv\Scripts\activate

# macOS/Linux
source venv/bin/activate
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Run migrations

```bash
python manage.py makemigrations accounts academics
python manage.py migrate
```

### 4. Seed demo data

This creates 500 students, teachers, class sections, subjects, attendance history, and marks in one go:

```bash
python manage.py seed_data
```

Optional flags:
```bash
python manage.py seed_data --students 500 --days 10
```

### 5. Run the development server

```bash
python manage.py runserver
```

Visit **http://127.0.0.1:8000/**

### Demo login credentials (after seeding)

| Role | Username | Password |
|---|---|---|
| Admin | `admin` | `admin12345` |
| Teacher | `teacher1001` | `teacher123` |
| Student | `student1` | `student123` |

(All seeded teachers follow `teacher1001`–`teacher1007`; all students follow `student1`–`student500`, each with password `student123`.)

## How It Works

- **`accounts` app** — a custom `User` model (extending Django's built-in auth) adds a `role` field (Admin/Teacher/Student). After login, a single redirect view routes each user to the dashboard matching their role.
- **`academics` app** — holds the actual data model: `ClassSection`, `TeacherProfile`, `StudentProfile`, `Subject`, `Attendance`, `Mark`, and `ParentNotification`. Views are permission-gated per role using Django's `user_passes_test` decorator.
- **Attendance → notification flow** — when a teacher marks a student absent and saves, a `ParentNotification` record is created automatically, simulating an SMS alert. This is intentionally decoupled so a real SMS/WhatsApp API (Twilio, MSG91, etc.) can be dropped in without changing the rest of the app.
- **Admin record management** — rather than reinventing CRUD screens, the Admin role links into Django's built-in `/admin/` panel, which is standard practice for internal tools like this.

## MySQL Setup (optional)

The project runs on SQLite by default with zero configuration. To use MySQL instead (matching the original tech stack):

```bash
pip install mysqlclient
```

Then replace the `DATABASES` setting in `college_automation/settings.py`:

```python
DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.mysql",
        "NAME": "college_automation",
        "USER": "root",
        "PASSWORD": "your_password",
        "HOST": "localhost",
        "PORT": "3306",
    }
}
```

Create the database first (`CREATE DATABASE college_automation;` in MySQL), then re-run the migration steps above.

## Roadmap / Possible Extensions

- Real SMS integration (Twilio/MSG91) in place of the simulated notification log
- Exportable attendance/marks reports (PDF/Excel)
- Email notifications alongside SMS
- REST API layer for a future mobile app

## Author

**Muhammed Ameen M P**
📧 careersameen@gmail.com | 📍 Kannur, Kerala, India
