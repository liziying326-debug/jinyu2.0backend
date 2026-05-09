from functools import wraps
from django.shortcuts import redirect
from django.contrib.auth.decorators import login_required


def staff_required(view_func):
    """要求登录且是staff用户"""
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('dashboard:login')
        if not (request.user.is_staff or request.user.is_superuser):
            from django.http import HttpResponseForbidden
            return HttpResponseForbidden('无访问权限')
        return view_func(request, *args, **kwargs)
    return wrapper
