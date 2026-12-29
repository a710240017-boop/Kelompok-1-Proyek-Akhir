from functools import wraps
from django.contrib.auth.views import redirect_to_login
from django.core.exceptions import PermissionDenied
from .models import Profile, get_user_role


def role_required(*allowed_roles):
    """
    Decorator untuk membatasi akses view berdasarkan role pengguna.
    Jika belum login -> arahkan ke halaman login.
    Jika sudah login namun role tidak sesuai -> kembalikan HTTP 403 PermissionDenied.
    """
    def decorator(view_func):
        @wraps(view_func)
        def _wrapped_view(request, *args, **kwargs):
            if not request.user.is_authenticated:
                return redirect_to_login(request.get_full_path())
            current_role = get_user_role(request.user)
            if current_role not in allowed_roles:
                raise PermissionDenied('Anda tidak memiliki hak akses untuk membuka halaman ini.')
            return view_func(request, *args, **kwargs)
        return _wrapped_view
    return decorator


admin_required = role_required(Profile.ROLE_ADMIN)
organizer_required = role_required(Profile.ROLE_ORGANIZER)
participant_required = role_required(Profile.ROLE_PARTICIPANT)
organizer_or_admin_required = role_required(Profile.ROLE_ORGANIZER, Profile.ROLE_ADMIN)
