from django.core.management.base import BaseCommand

from website.management.commands.seed_visa_contacts import ROWS
from website.models import AdvisoryContact


class Command(BaseCommand):
    help = 'Create the six Advisory contact cards from the Figma design (only if none exist).'

    def handle(self, *args, **opts):
        if AdvisoryContact.objects.exists():
            self.stdout.write('Already exist - nothing done.')
            return
        for i, (n, e, t) in enumerate(ROWS, 1):
            AdvisoryContact.objects.create(name=n, email=e, topic=t, order=i)
