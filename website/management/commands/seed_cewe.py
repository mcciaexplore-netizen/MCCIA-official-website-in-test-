from django.core.management.base import BaseCommand

from website.models import CeweVideo

VIDEOS = [('9mGu0mxTF7Q', 1, 'Manasi Bidkar'), ('meRmhEpvtSI', 2, 'Nandita Khaire')]  # the two videos embedded on the live CEWE page


class Command(BaseCommand):
    help = 'Add the CEWE page videos (safe to re-run).'

    def handle(self, *args, **opts):
        for yt, order, title in VIDEOS:
            CeweVideo.objects.update_or_create(youtube_id=yt, defaults={'order': order, 'title': title})
        self.stdout.write('CEWE videos: %d' % CeweVideo.objects.count())


from website.models import CewePanorama  # noqa: E402

PANORAMAS = [('cewe/cewe-panorama-1.jpg', 1, 'CEWE space, 360 view 1'), ('cewe/cewe-panorama-2.jpg', 2, 'CEWE space, 360 view 2')]
_orig = Command.handle


def _handle(self, *args, **opts):
    _orig(self, *args, **opts)
    for name, order, title in PANORAMAS:
        CewePanorama.objects.update_or_create(image=name, defaults={'order': order, 'title': title})
    self.stdout.write('CEWE 360 views: %d' % CewePanorama.objects.count())


Command.handle = _handle
