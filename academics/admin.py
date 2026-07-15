from django.contrib import admin

from .models import (
    Attendance,
    ClassSection,
    Mark,
    ParentNotification,
    StudentProfile,
    Subject,
    TeacherProfile,
)


@admin.register(ClassSection)
class ClassSectionAdmin(admin.ModelAdmin):
    list_display = ("name",)
    search_fields = ("name",)


@admin.register(TeacherProfile)
class TeacherProfileAdmin(admin.ModelAdmin):
    list_display = ("employee_id", "user", "department", "availability")
    list_filter = ("department", "availability")
    search_fields = ("employee_id", "user__first_name", "user__last_name")


@admin.register(StudentProfile)
class StudentProfileAdmin(admin.ModelAdmin):
    list_display = ("roll_number", "user", "class_section")
    list_filter = ("class_section",)
    search_fields = ("roll_number", "user__first_name", "user__last_name")


@admin.register(Subject)
class SubjectAdmin(admin.ModelAdmin):
    list_display = ("code", "name", "class_section", "teacher")
    list_filter = ("class_section",)
    search_fields = ("code", "name")


@admin.register(Attendance)
class AttendanceAdmin(admin.ModelAdmin):
    list_display = ("student", "subject", "date", "status", "marked_by")
    list_filter = ("status", "date", "subject")
    search_fields = ("student__roll_number",)


@admin.register(Mark)
class MarkAdmin(admin.ModelAdmin):
    list_display = ("student", "subject", "exam_type", "marks_obtained", "max_marks")
    list_filter = ("exam_type", "subject")
    search_fields = ("student__roll_number",)


@admin.register(ParentNotification)
class ParentNotificationAdmin(admin.ModelAdmin):
    list_display = ("student", "channel", "sent_at")
    readonly_fields = ("sent_at",)
    search_fields = ("student__roll_number",)
