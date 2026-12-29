from django.conf import settings
from accounts.models import get_user_role
from contact.models import PesanKontak
from core.models import Notifikasi
from events.models import Event


def global_context(request):
    """Context processor global untuk identitas situs, role, dan badge notifikasi."""
    context = {
        'SITE_NAME': getattr(settings, 'SITE_NAME', 'EventKita.id'),
        'SITE_TAGLINE': getattr(settings, 'SITE_TAGLINE', 'Temukan Event, Perluas Pengalaman.'),
        'current_user_role': None,
        'unread_notifications_count': 0,
        'admin_pending_events_count': 0,
        'admin_unread_messages_count': 0,
    }
    user = getattr(request, 'user', None)
    if user and user.is_authenticated:
        role = get_user_role(user)
        context['current_user_role'] = role
        context['unread_notifications_count'] = Notifikasi.objects.filter(
            user=user,
            sudah_dibaca=False,
        ).count()
        if role == 'admin':
            context['admin_pending_events_count'] = Event.objects.filter(
                status=Event.STATUS_PENDING
            ).count()
            context['admin_unread_messages_count'] = PesanKontak.objects.filter(
                sudah_dibaca=False
            ).count()
    return context
