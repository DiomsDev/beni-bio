from functools import wraps
from django.contrib import messages
from django.contrib.auth.views import redirect_to_login
from django.shortcuts import redirect


def staff_required(view_func):
    """Autorise uniquement les comptes administrateurs (is_staff=True)."""

    @wraps(view_func)
    def _wrapped(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect_to_login(request.get_full_path(), login_url="/gestion/connexion/")
        if not request.user.is_staff:
            messages.error(request, "Accès réservé aux administrateurs BENI BIO.")
            return redirect("catalog:home")
        return view_func(request, *args, **kwargs)

    return _wrapped
