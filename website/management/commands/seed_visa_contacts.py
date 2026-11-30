from django.core.management.base import BaseCommand

from website.models import VisaContact

ROWS = [
    ('Geeta Hosmane', 'geetah@mcciapune.com', 'Assistance required for setting up business'),
    ('Sudhanwa Kopardekar', 'sudhanwak@mcciapune.com', 'MSME Schemes and Cluster'),
    ('Prashant Joglekar', 'prashantj@mcciapune.com', 'Skilling and Employment Opportunities'),
    ('Prashant Joglekar', 'prashantj@mcciapune.com', 'Innovation and Technology Transfer'),
    ('Shantanu Jagtap', 'shantanuj@mcciapune.com', 'Food Processing Technologies & Regulatory Compliance'),
    ('Shantanu Jagtap', 'shantanuj@mcciapune.com', 'Agri-Food Exports business'),
]


class Command(BaseCommand):
    help = 'Create the six Visa Recommendation contact cards from the Figma design (only if none exist).'

    def handle(self, *args, **opts):
        if VisaContact.objects.exists():
            self.stdout.write('Already exist - nothing done.')
            return
        for i, (n, e, t) in enumerate(ROWS, 1):
            VisaContact.objects.create(name=n, email=e, topic=t, order=i)
