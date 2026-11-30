from django.core.management.base import BaseCommand

from website.models import PastEventReport


class Command(BaseCommand):
    help = 'Add the PIBS 2027 brochure and PIBS 2026 report (PDF + cover) to Media > Past Events > PIBS (safe to re-run).'

    def handle(self, *args, **opts):
        r, _ = PastEventReport.objects.update_or_create(
            title='PIBS 2027 Brochure',
            defaults={'cover': 'past_events/pibs-brochure.jpg', 'file': 'past_events/files/PIBS-Brochure.pdf',
                      'order': 0, 'is_active': True})
        r2, _ = PastEventReport.objects.update_or_create(
            title='PIBS 2026 Report',
            defaults={'cover': 'past_events/pibs-report-2026.jpg', 'file': 'past_events/files/PIBS-Report-2026.pdf',
                      'order': 0, 'is_active': True})
        self.stdout.write('Brochure id=%d, 2026 report id=%d' % (r.id, r2.id))
