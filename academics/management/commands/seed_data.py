"""
Seeds the database with realistic demo data so the app can be explored
immediately: an admin account, teacher accounts, student accounts,
classes, subjects, attendance history, and marks.

Usage:
    python manage.py seed_data
    python manage.py seed_data --students 500 --days 10
"""

import random
from datetime import timedelta

from django.contrib.auth import get_user_model
from django.contrib.auth.hashers import make_password
from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone

from academics.models import Attendance, ClassSection, Mark, StudentProfile, Subject, TeacherProfile

User = get_user_model()

FIRST_NAMES = [
    "Aditya", "Ananya", "Arjun", "Divya", "Fathima", "Gopika", "Hari", "Ishaan",
    "Jyothi", "Kiran", "Lakshmi", "Muhammed", "Nandini", "Omar", "Priya", "Rahul",
    "Sana", "Tejas", "Vidya", "Yaseen", "Zara", "Akhil", "Bhavana", "Deepak",
    "Elena", "Farhan", "Gayathri", "Harish", "Indira", "Junaid",
]
LAST_NAMES = [
    "Nair", "Menon", "Pillai", "Kumar", "Varma", "Rahman", "Thomas", "George",
    "Krishnan", "Nambiar", "Shetty", "Reddy", "Iqbal", "Basheer", "Suresh",
]

SUBJECT_POOL = {
    "Computer Applications": [
        ("Python Programming", "CA301"),
        ("Database Management Systems", "CA302"),
        ("Web Application Development", "CA303"),
        ("Data Structures", "CA304"),
    ],
    "Commerce": [
        ("Financial Accounting", "CM301"),
        ("Business Statistics", "CM302"),
        ("Marketing Management", "CM303"),
    ],
}

CLASS_NAMES = [
    "BCA Semester 3 - A",
    "BCA Semester 3 - B",
    "BCA Semester 5 - A",
    "BCom Semester 3 - A",
    "BCom Semester 5 - A",
    "BCA Semester 1 - A",
]


class Command(BaseCommand):
    help = "Seeds the database with demo classes, teachers, students, attendance, and marks."

    def add_arguments(self, parser):
        parser.add_argument("--students", type=int, default=500, help="Total students to create")
        parser.add_argument("--days", type=int, default=10, help="Days of attendance history per subject")

    def handle(self, *args, **options):
        total_students = options["students"]
        attendance_days = options["days"]

        with transaction.atomic():
            self.stdout.write("Clearing old demo data...")
            Attendance.objects.all().delete()
            Mark.objects.all().delete()
            Subject.objects.all().delete()
            StudentProfile.objects.all().delete()
            TeacherProfile.objects.all().delete()
            ClassSection.objects.all().delete()
            User.objects.filter(is_superuser=False).delete()

            self.stdout.write("Creating admin account...")
            if not User.objects.filter(username="admin").exists():
                User.objects.create_superuser(
                    username="admin", email="admin@college.edu", password="admin12345",
                    first_name="Office", last_name="Admin", role=User.Role.ADMIN,
                )

            self.stdout.write("Creating class sections...")
            class_sections = [ClassSection.objects.create(name=name) for name in CLASS_NAMES]

            self.stdout.write("Creating teachers & subjects...")
            bca_classes = [c for c in class_sections if c.name.startswith("BCA")]
            bcom_classes = [c for c in class_sections if c.name.startswith("BCom")]

            teachers = []
            subjects = []
            emp_counter = 1001
            teacher_password_hash = make_password("teacher123")
            for dept, subject_defs in SUBJECT_POOL.items():
                target_classes = bca_classes if dept == "Computer Applications" else bcom_classes
                for index, (subj_name, subj_code) in enumerate(subject_defs):
                    first = random.choice(FIRST_NAMES)
                    last = random.choice(LAST_NAMES)
                    username = f"teacher{emp_counter}"
                    user = User(
                        username=username, password=teacher_password_hash,
                        first_name=first, last_name=last,
                        email=f"{username}@college.edu", role=User.Role.TEACHER,
                    )
                    user.save()
                    teacher = TeacherProfile.objects.create(
                        user=user, employee_id=f"EMP{emp_counter}", department=dept,
                        availability=random.choice([c[0] for c in TeacherProfile.AVAILABILITY_CHOICES]),
                    )
                    teachers.append(teacher)

                    # Round-robin across target classes so every class section
                    # ends up with at least one subject (guarantees every demo
                    # student sees data on their dashboard).
                    class_section = target_classes[index % len(target_classes)]
                    subject = Subject.objects.create(
                        name=subj_name, code=subj_code, class_section=class_section, teacher=teacher
                    )
                    subjects.append(subject)
                    emp_counter += 1

            self.stdout.write(f"Creating {total_students} students...")
            students = []
            roll_counter = 1
            student_password_hash = make_password("student123")
            for i in range(total_students):
                first = random.choice(FIRST_NAMES)
                last = random.choice(LAST_NAMES)
                username = f"student{roll_counter}"
                user = User(
                    username=username, password=student_password_hash,
                    first_name=first, last_name=last,
                    email=f"{username}@college.edu", role=User.Role.STUDENT,
                )
                user.save()
                class_section = random.choice(class_sections)
                student = StudentProfile.objects.create(
                    user=user, roll_number=f"R{1000 + roll_counter}", class_section=class_section,
                    parent_name=f"{random.choice(LAST_NAMES)} {random.choice(['Sr.', 'Guardian'])}",
                    parent_phone=f"9{random.randint(100000000, 999999999)}",
                    parent_email=f"parent{roll_counter}@example.com",
                )
                students.append(student)
                roll_counter += 1
                if roll_counter % 100 == 0:
                    self.stdout.write(f"  ...{roll_counter} students created")

            self.stdout.write(f"Generating {attendance_days} days of attendance per subject...")
            today = timezone.localdate()
            attendance_batch = []
            for subject in subjects:
                enrolled = [s for s in students if s.class_section_id == subject.class_section_id]
                for day_offset in range(attendance_days):
                    date = today - timedelta(days=day_offset)
                    for student in enrolled:
                        status = random.choices(
                            [Attendance.PRESENT, Attendance.ABSENT], weights=[88, 12]
                        )[0]
                        attendance_batch.append(
                            Attendance(
                                student=student, subject=subject, date=date,
                                status=status, marked_by=subject.teacher,
                            )
                        )
            Attendance.objects.bulk_create(attendance_batch, batch_size=1000, ignore_conflicts=True)

            self.stdout.write("Generating marks...")
            marks_batch = []
            for subject in subjects:
                enrolled = [s for s in students if s.class_section_id == subject.class_section_id]
                for student in enrolled:
                    for exam_type in [Mark.INTERNAL1, Mark.INTERNAL2]:
                        marks_batch.append(
                            Mark(
                                student=student, subject=subject, exam_type=exam_type,
                                marks_obtained=round(random.uniform(45, 100), 1), max_marks=100,
                                entered_by=subject.teacher,
                            )
                        )
            Mark.objects.bulk_create(marks_batch, batch_size=1000, ignore_conflicts=True)

        self.stdout.write(self.style.SUCCESS(
            f"\nSeed complete: {len(students)} students, {len(teachers)} teachers, "
            f"{len(subjects)} subjects, {len(class_sections)} class sections.\n"
            f"\nLogin credentials:\n"
            f"  Admin:   username=admin       password=admin12345\n"
            f"  Teacher: username=teacher1001 password=teacher123\n"
            f"  Student: username=student1    password=student123\n"
        ))