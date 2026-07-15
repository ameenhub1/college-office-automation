from django.conf import settings
from django.db import models


class ClassSection(models.Model):
    """A batch/section of students, e.g. 'BCA Semester 3 - A'."""

    name = models.CharField(max_length=100, unique=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name


class TeacherProfile(models.Model):
    AVAILABLE = "AVAILABLE"
    IN_CLASS = "IN_CLASS"
    ON_LEAVE = "ON_LEAVE"
    UNAVAILABLE = "UNAVAILABLE"

    AVAILABILITY_CHOICES = [
        (AVAILABLE, "Available"),
        (IN_CLASS, "In Class"),
        (ON_LEAVE, "On Leave"),
        (UNAVAILABLE, "Unavailable"),
    ]

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="teacher_profile"
    )
    employee_id = models.CharField(max_length=20, unique=True)
    department = models.CharField(max_length=100, blank=True)
    availability = models.CharField(
        max_length=15, choices=AVAILABILITY_CHOICES, default=AVAILABLE
    )

    class Meta:
        ordering = ["employee_id"]

    def __str__(self):
        return f"{self.user.get_full_name()} ({self.employee_id})"


class StudentProfile(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="student_profile"
    )
    roll_number = models.CharField(max_length=20, unique=True)
    class_section = models.ForeignKey(
        ClassSection, on_delete=models.SET_NULL, null=True, related_name="students"
    )
    parent_name = models.CharField(max_length=100, blank=True)
    parent_phone = models.CharField(max_length=15, blank=True)
    parent_email = models.EmailField(blank=True)

    class Meta:
        ordering = ["roll_number"]

    def __str__(self):
        return f"{self.roll_number} - {self.user.get_full_name()}"


class Subject(models.Model):
    name = models.CharField(max_length=100)
    code = models.CharField(max_length=20, unique=True)
    class_section = models.ForeignKey(
        ClassSection, on_delete=models.CASCADE, related_name="subjects"
    )
    teacher = models.ForeignKey(
        TeacherProfile, on_delete=models.SET_NULL, null=True, blank=True, related_name="subjects"
    )

    class Meta:
        ordering = ["code"]

    def __str__(self):
        return f"{self.code} - {self.name}"


class Attendance(models.Model):
    PRESENT = "PRESENT"
    ABSENT = "ABSENT"
    STATUS_CHOICES = [(PRESENT, "Present"), (ABSENT, "Absent")]

    student = models.ForeignKey(
        StudentProfile, on_delete=models.CASCADE, related_name="attendance_records"
    )
    subject = models.ForeignKey(
        Subject, on_delete=models.CASCADE, related_name="attendance_records"
    )
    date = models.DateField()
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default=PRESENT)
    marked_by = models.ForeignKey(
        TeacherProfile, on_delete=models.SET_NULL, null=True, related_name="attendance_marked"
    )

    class Meta:
        unique_together = ("student", "subject", "date")
        ordering = ["-date"]

    def __str__(self):
        return f"{self.student.roll_number} | {self.subject.code} | {self.date} | {self.status}"


class Mark(models.Model):
    INTERNAL1 = "INTERNAL1"
    INTERNAL2 = "INTERNAL2"
    FINAL = "FINAL"
    EXAM_CHOICES = [
        (INTERNAL1, "Internal Exam 1"),
        (INTERNAL2, "Internal Exam 2"),
        (FINAL, "Final Exam"),
    ]

    student = models.ForeignKey(StudentProfile, on_delete=models.CASCADE, related_name="marks")
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE, related_name="marks")
    exam_type = models.CharField(max_length=10, choices=EXAM_CHOICES)
    marks_obtained = models.DecimalField(max_digits=5, decimal_places=2)
    max_marks = models.DecimalField(max_digits=5, decimal_places=2, default=100)
    entered_by = models.ForeignKey(
        TeacherProfile, on_delete=models.SET_NULL, null=True, related_name="marks_entered"
    )

    class Meta:
        unique_together = ("student", "subject", "exam_type")
        ordering = ["subject", "exam_type"]

    def percentage(self):
        if self.max_marks:
            return round((float(self.marks_obtained) / float(self.max_marks)) * 100, 1)
        return 0

    def __str__(self):
        return f"{self.student.roll_number} | {self.subject.code} | {self.get_exam_type_display()}"


class ParentNotification(models.Model):
    """
    Simulated parent-communication log (e.g. absence alerts).

    In production this model's `save()` would be paired with a call to a
    real SMS/WhatsApp gateway (Twilio, MSG91, etc). Here it's stored so
    the notification workflow can be demonstrated end-to-end without
    needing paid third-party API credentials.
    """

    student = models.ForeignKey(
        StudentProfile, on_delete=models.CASCADE, related_name="notifications"
    )
    message = models.TextField()
    channel = models.CharField(max_length=30, default="SMS (simulated)")
    sent_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-sent_at"]

    def __str__(self):
        return f"To parent of {self.student.roll_number} at {self.sent_at:%Y-%m-%d %H:%M}"
