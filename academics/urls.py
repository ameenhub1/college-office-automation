from django.urls import path

from . import views

app_name = "academics"

urlpatterns = [
    path("admin-dashboard/", views.admin_dashboard, name="admin_dashboard"),
    path("teacher-dashboard/", views.teacher_dashboard, name="teacher_dashboard"),
    path("teacher/availability/", views.update_availability, name="update_availability"),
    path(
        "teacher/subject/<int:subject_id>/attendance/",
        views.mark_attendance,
        name="mark_attendance",
    ),
    path("teacher/subject/<int:subject_id>/marks/", views.enter_marks, name="enter_marks"),
    path("student-dashboard/", views.student_dashboard, name="student_dashboard"),
]
