from django.core.management.base import BaseCommand

from website.models import LibraryCategory, LibraryStat

STATS = [('6000', 'Books'), ('100', 'Periodicals'), ('515', 'Reports')]
# "AGRICULTUTRE" is spelled exactly as in the Figma design.
CATS = ['Management', 'Finance and Banking', 'Agriculture', 'Biographies', 'Profiles of SMEs', 'Statistical data',
        'State and Central Government Gazettes']


class Command(BaseCommand):
    help = 'Create the Library stats and categories from the Figma design (only if none exist).'

    def handle(self, *args, **opts):
        if not LibraryStat.objects.exists():
            for i, (c, l) in enumerate(STATS, 1):
                LibraryStat.objects.create(count=c, label=l, order=i)
        if not LibraryCategory.objects.exists():
            for i, n in enumerate(CATS, 1):
                LibraryCategory.objects.create(name=n, order=i)
