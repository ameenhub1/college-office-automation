from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect


@login_required
def dashboard_redirect(request):
    """
    Single entry point after login. Sends each user to the dashboard
    that matches their role, so the login form never needs to know or
    ask what kind of user is signing in.
    """
    user = request.user
    if user.is_admin_role():
        return redirect("academics:admin_dashboard")
    if user.is_teacher_role():
        return redirect("academics:teacher_dashboard")
    return redirect("academics:student_dashboard")
