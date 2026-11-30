import datetime
from pathlib import Path

from django.core.files import File
from django.core.management.base import BaseCommand

from website.models import Blog

DATA = Path(__file__).parent / 'seed_data'
F17 = datetime.date(2022, 2, 17)
M17 = datetime.date(2022, 3, 17)
ROWS = [
    ('ABPRO: A Gateway For Indo-German Collaboration', 1, 'Business Development, Government Interactions, Foreign Trade, Industry Trends', F17),
    ('Tariff And Non-Tariff Barriers In International Trade', 2, 'Foreign Trade, MSMEs, Sustainability', F17),
    ('Data Without Boundaries A Primer On Global Data Privacy Laws', 3, 'Corporate Legislation, IT / ITES', M17),
    ('Pune : A Centre for International Business', 1, 'Agriculture, Government Schemes, Business Development, Incubation, Food Processing, Foreign Trade', F17),
    ('Tariff And Non-Tariff Barriers In International Trade', 2, 'Foreign Trade, MSMEs, Sustainability', F17),
    ('Data Without Boundaries A Primer On Global Data Privacy Laws', 3, 'Corporate Legislation, IT / ITES', M17),
    ('Pune : A Centre for International Business', 1, 'Agriculture, Government Schemes, Business Development, Incubation, Food Processing, Foreign Trade', F17),
    ('Tariff And Non-Tariff Barriers In International Trade', 2, 'Foreign Trade, MSMEs, Sustainability', F17),
    ('Data Without Boundaries A Primer On Global Data Privacy Laws', 3, 'Corporate Legislation, IT / ITES', M17),
]


class Command(BaseCommand):
    help = 'Create the nine blog cards from the Figma design (only if none exist).'

    def handle(self, *args, **opts):
        if Blog.objects.exists():
            self.stdout.write('Already exist - nothing done.')
            return
        for i, (title, img, tags, day) in enumerate(ROWS, 1):
            b = Blog(title=title, tags=tags, published_on=day, order=i)
            with (DATA / f'blog-{img}.jpg').open('rb') as f:
                b.image.save(f'blog-{i}.jpg', File(f), save=False)
            b.save()
