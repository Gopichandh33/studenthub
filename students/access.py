from functools import wraps

from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.shortcuts import render

from .models import Student, UserProfile


def user_role(user):
    if user.is_superuser:
        return UserProfile.Role.ADMIN
    profile = UserProfile.objects.filter(
        user=user,
        status=UserProfile.Status.APPROVED,
    ).first()
    return profile.role if profile and profile.role else None


def visible_students(user):
    role = user_role(user)
    if role in (UserProfile.Role.ADMIN, UserProfile.Role.STAFF):
        return Student.objects.all()
    if role == UserProfile.Role.TEACHER:
        return Student.objects.filter(
            teacher_assignments__teacher=user,
        ).distinct()
    if role == UserProfile.Role.STUDENT:
        return Student.objects.filter(portal_user=user)
    if role == UserProfile.Role.PARENT:
        return Student.objects.filter(guardian_links__parent=user).distinct()
    return Student.objects.none()


def roles_required(*roles):
    def decorator(view):
        @login_required
        @wraps(view)
        def wrapped(request, *args, **kwargs):
            role = user_role(request.user)
            if role is None:
                return render(
                    request,
                    'registration/account_pending.html',
                    status=403,
                )
            if role not in roles:
                raise PermissionDenied
            return view(request, *args, **kwargs)

        return wrapped

    return decorator
