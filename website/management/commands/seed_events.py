from datetime import date, datetime, time, timedelta
from pathlib import Path

from django.core.files import File
from django.core.management.base import BaseCommand
from django.utils import timezone

from website.models import Event, FlagshipEvent, Interest

DATA = Path(__file__).parent / 'seed_data'


class Command(BaseCommand):
    help = 'Create the placeholder events from the Figma design, dated relative to today (only if none exist).'

    INTERESTS = ['Finance & Banking', 'HR & IR', 'Foreign Trade', 'Agriculture', 'Defence', 'Food Processing',
                 'Education', 'Women Entrepreneurs', 'Government Schemes', 'Government Interactions',
                 'Health & Welfare', 'New Member/Committee Meetings', 'Business Development',
                 'Latest Industry Trends', 'Corporate Legislation', 'Taxation', 'Operations',
                 'Skills Development', 'IT/ITES', 'Sales and Marketing', 'Incubation', 'MSMEs',
                 'Personal Development', 'Sustainability']

    def seed_interests(self):
        for n in self.INTERESTS:
            Interest.objects.get_or_create(name=n)

    def seed_live_samples(self):
        """Four events named on the live MCCIA events page (sample data; tags are illustrative)."""
        if Event.objects.filter(title__startswith='Meeting to discuss Proposed').exists():
            return
        tz = timezone.get_current_timezone()
        y = timezone.localtime().year

        def dt(m, d, h, mi=0):
            return timezone.make_aware(datetime(y if m >= timezone.localtime().month else y + 1, m, d, h, mi), tz)

        rows = [
            ('Meeting to discuss Proposed Initiative for Quality for Global Markets', dt(11, 23, 11), None, time(12, 0), 'Other', 'Online', '', None, ['MSMEs']),
            ('Certificate Course in Business Boost Bootcamp (8 Full day sessions)', dt(11, 24, 10), date(timezone.localtime().year + 1, 1, 19), time(17, 0), 'S.B Road', 'SB Road', 'Business Boost Bootcamp', 28000, ['Business Development']),
            ('Five Automations in 60 Minutes, Using Ready-Made Templates', dt(11, 24, 16), None, time(17, 0), 'Other', 'Online (Google Meet)', 'AI Workshop', None, ['Personal Development']),
            ('Pune International Business Summit 2027', dt(2, 16, 10), date(timezone.localtime().year + 1, 2, 17), time(17, 0), 'Other', 'JW Marriott, S. B. Road, Pune', 'Flagship', 10000, ['Business Development']),
        ]
        for title, start, end_d, end_t, loc, venue, prog, price, tags in rows:
            e = Event.objects.create(title=title, start_at=start, end_date=end_d, end_time=end_t, location=loc,
                                     venue=venue, program=prog, price=price)
            e.interests.set(Interest.objects.filter(name__in=tags))

    def handle(self, *args, **opts):
        self.seed_interests()
        self.seed_live_samples()
        if Event.objects.exclude(program__gt='').exists() or FlagshipEvent.objects.exists():
            self.stdout.write('Figma placeholder events already exist - skipped.')
            return
        fin, msme, women = (Interest.objects.get_or_create(name=n)[0]
                            for n in ('Finance & Banking', 'MSMEs', 'Women Entrepreneurs'))
        now = timezone.localtime().replace(minute=0, second=0, microsecond=0)

        def at(days, hour, minute=0):
            return (now + timedelta(days=days)).replace(hour=hour, minute=minute)

        def make(title, when, end, tags, poster=None):
            e = Event(title=title, start_at=when, end_time=end)
            if poster:
                with open(DATA / poster, 'rb') as f:
                    e.poster.save(poster, File(f), save=False)
            e.save()
            e.interests.set(tags)

        make('Advanced Financial Knowledge For MSME', at(2, 10), time(17, 20), [fin, msme], 'poster-1.jpg')
        make('Understanding Food Packaging Regulations And Standards"', at(2, 14), time(18, 0), [women], 'poster-2.jpg')
        make('Training Of MSMEs On GeM', at(3, 10), time(13, 30), [msme], 'poster-3.jpg')
        for d in (10, 12, 14, 16):
            make('Advanced Financial Knowledge For MSME', at(d, 10), time(17, 20), [fin, msme])

        f = FlagshipEvent(title='Pune International Business Summit 2024', order=0)
        with open(DATA / 'pibs.jpg', 'rb') as fh:
            f.image.save('pibs.jpg', File(fh), save=False)
        f.save()
        for i in (1, 2, 3):
            FlagshipEvent.objects.create(title='Flagship event %d' % (i + 1), order=i)
        self.stdout.write(self.style.SUCCESS('Created 7 events and 4 flagship tiles.'))
