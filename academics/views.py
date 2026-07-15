from django.contrib import messages
from django.contrib.auth.decorators import login_required, user_passes_test
from django.db.models import Count
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from .models import (
    Attendance,
    ClassSection,
    Mark,
    ParentNotification,
    StudentProfile,
    Subject,
    TeacherProfile,
)


def is_admin(user):
    return user.is_authenticated and user.is_admin_role()


def is_teacher(user):
    return user.is_authenticated and user.is_teacher_role()


def is_student(user):
    return user.is_authenticated and user.is_student_role()


# ---------------------------------------------------------------------------
# ADMIN
# ---------------------------------------------------------------------------

@login_required
@user_passes_test(is_admin)
def admin_dashboard(request):
    context = {
        "total_students": StudentProfile.objects.count(),
        "total_teachers": TeacherProfile.objects.count(),
        "total_subjects": Subject.objects.count(),
        "class_sections": ClassSection.objects.annotate(student_count=Count("students")),
        "recent_notifications": ParentNotification.objects.select_related(
            "student", "student__user"
        )[:10],
    }
    return render(request, "academics/admin_dashboard.html", context)


# ---------------------------------------------------------------------------
# TEACHER
# ---------------------------------------------------------------------------

@login_required
@user_passes_test(is_teacher)
def teacher_dashboard(request):
    teacher = get_object_or_404(TeacherProfile, user=request.user)
    subjects = teacher.subjects.select_related("class_section")
    context = {
        "teacher": teacher,
        "subjects": subjects,
        "availability_choices": TeacherProfile.AVAILABILITY_CHOICES,
    }
    return render(request, "academics/teacher_dashboard.html", context)


@login_required
@user_passes_test(is_teacher)
def update_availability(request):
    teacher = get_object_or_404(TeacherProfile, user=request.user)
    if request.method == "POST":
        status = request.POST.get("availability")
        valid_choices = dict(TeacherProfile.AVAILABILITY_CHOICES)
        if status in valid_choices:
            teacher.availability = status
            teacher.save(update_fields=["availability"])
            messages.success(request, f"Availability set to {valid_choices[status]}.")
    return redirect("academics:teacher_dashboard")


@login_required
@user_passes_test(is_teacher)
def mark_attendance(request, subject_id):
    teacher = get_object_or_404(TeacherProfile, user=request.user)
    subject = get_object_or_404(Subject, id=subject_id, teacher=teacher)
    students = subject.class_section.students.select_related("user").order_by("roll_number")
    today = timezone.localdate()

    existing = {
        record.student_id: record.status
        for record in Attendance.objects.filter(subject=subject, date=today)
    }
    student_rows = [
        {"student": student, "is_absent": existing.get(student.id) == Attendance.ABSENT}
        for student in students
    ]

    if request.method == "POST":
        absent_students = []
        for student in students:
            status = request.POST.get(f"status_{student.id}", Attendance.PRESENT)
            Attendance.objects.update_or_create(
                student=student,
                subject=subject,
                date=today,
                defaults={"status": status, "marked_by": teacher},
            )
            if status == Attendance.ABSENT:
                absent_students.append(student)

        # Simulated parent notifications for absentees
        for student in absent_students:
            ParentNotification.objects.create(
                student=student,
                message=(
                    f"Dear Parent, {student.user.get_full_name()} was marked ABSENT "
                    f"in {subject.name} on {today:%d-%m-%Y}. - College Office"
                ),
            )

        messages.success(
            request,
            f"Attendance saved for {subject.code} on {today:%d-%m-%Y} "
            f"({len(absent_students)} absent).",
        )
        return redirect("academics:teacher_dashboard")

    return render(
        request,
        "academics/mark_attendance.html",
        {"subject": subject, "student_rows": student_rows, "today": today},
    )


@login_required
@user_passes_test(is_teacher)
def enter_marks(request, subject_id):
    teacher = get_object_or_404(TeacherProfile, user=request.user)
    subject = get_object_or_404(Subject, id=subject_id, teacher=teacher)
    students = subject.class_section.students.select_related("user").order_by("roll_number")
    exam_type = request.GET.get("exam", Mark.INTERNAL1)

    existing = {
        record.student_id: record.marks_obtained
        for record in Mark.objects.filter(subject=subject, exam_type=exam_type)
    }
    student_rows = [
        {"student": student, "existing_marks": existing.get(student.id)}
        for student in students
    ]

    if request.method == "POST":
        exam_type = request.POST.get("exam_type", Mark.INTERNAL1)
        saved_count = 0
        for student in students:
            raw_value = request.POST.get(f"marks_{student.id}", "").strip()
            if raw_value == "":
                continue
            try:
                value = float(raw_value)
            except ValueError:
                continue
            Mark.objects.update_or_create(
                student=student,
                subject=subject,
                exam_type=exam_type,
                defaults={"marks_obtained": value, "entered_by": teacher},
            )
            saved_count += 1

        exam_label = dict(Mark.EXAM_CHOICES).get(exam_type, exam_type)
        messages.success(request, f"Saved marks for {saved_count} students ({exam_label}).")
        return redirect("academics:teacher_dashboard")

    return render(
        request,
        "academics/enter_marks.html",
        {
            "subject": subject,
            "student_rows": student_rows,
            "exam_type": exam_type,
            "exam_choices": Mark.EXAM_CHOICES,
        },
    )


# ---------------------------------------------------------------------------
# STUDENT
# ---------------------------------------------------------------------------

@login_required
@user_passes_test(is_student)
def student_dashboard(request):
    student = get_object_or_404(StudentProfile, user=request.user)
    subjects = (
        student.class_section.subjects.select_related("teacher__user")
        if student.class_section
        else Subject.objects.none()
    )

    attendance_summary = []
    for subject in subjects:
        records = Attendance.objects.filter(student=student, subject=subject)
        total = records.count()
        present = records.filter(status=Attendance.PRESENT).count()
        percentage = round((present / total) * 100, 1) if total else None
        attendance_summary.append(
            {"subject": subject, "total": total, "present": present, "percentage": percentage}
        )

    marks = Mark.objects.filter(student=student).select_related("subject")

    context = {
        "student": student,
        "attendance_summary": attendance_summary,
        "marks": marks,
    }
    return render(request, "academics/student_dashboard.html", context)
