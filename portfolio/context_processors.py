from .models import ContactMessage, Experience, Profile


def site_context(request):
    """Dadus ne'ebé uza iha template hotu (navbar, footer, sidebar)."""
    ctx = {"site_profile": Profile.objects.first(), "has_experience": Experience.objects.exists()}
    user = getattr(request, "user", None)
    if user is not None and user.is_authenticated and request.path.startswith("/painel/"):
        ctx["unread_count"] = ContactMessage.objects.filter(is_read=False).count()
    return ctx
