from django.conf import settings


def asset_version(request):
    """`asset_v`: newest modification time of the CSS/JS files, appended as ?v= so browsers
    re-download a stylesheet or script as soon as it changes (no hard refresh needed)."""
    newest = 0
    for base in settings.STATICFILES_DIRS:
        for sub in ('css', 'js'):
            for f in (base / sub).glob('*'):
                newest = max(newest, int(f.stat().st_mtime))
    return {'asset_v': newest}


def nav_committees(request):
    """`nav_committees`: active committees (title, slug) for the About Us > Committees flyout."""
    from .models import Committee
    return {'nav_committees': Committee.objects.filter(is_active=True, in_menu=True).order_by('menu_order', 'id')}


def landbot(request):
    """`landbot_url`: the Landbot chat URL for the floating chat button (set LANDBOT_URL in settings; empty = link to MSME Helpline)."""
    from .models import ConsultationRequest
    slots = [f'{h:02d}:{m}' for h in range(9, 19) for m in ('00', '30') if (h, m) != (18, '30')]
    return {'landbot_url': getattr(settings, 'LANDBOT_URL', ''),
            'consult_domains': [d for d, _ in ConsultationRequest.DOMAINS],
            'consult_slots': [(t, '%d:%s %s' % ((int(t[:2]) - 1) % 12 + 1, t[3:], 'AM' if int(t[:2]) < 12 else 'PM')) for t in slots]}
