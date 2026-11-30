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
    return {'landbot_url': getattr(settings, 'LANDBOT_URL', '')}
