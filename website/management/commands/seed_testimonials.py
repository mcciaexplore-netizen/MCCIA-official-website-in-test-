from pathlib import Path

from django.core.files import File
from django.core.management.base import BaseCommand

from website.models import Testimonial

SEED = Path(__file__).parent / 'seed_data'

# Quotes are the excerpts visible on the live MCCIA membership page; the full text should be supplied by the client.
ROWS = [
    ('Manish', 'Manish Kulkarni', 'Director - Strategy and Business Development, BDB India Pvt. Ltd.',
     'MCCIA membership is of enormous value in all the important aspects of business networking, learning and sharing. As a member assicoated with the chamber, I have regularly attended business seminars for the past several years. These networking events have helped me find key business contacts.'),
    ('Aishwarya', 'Aishwarya Bhujbal', 'CSO, UNI-TECH Automation Pvt Ltd',
     "MCCIA's capacity building initiatives helped upskill my employees and expand their capabilities..."),
    ('Ram', 'Ram Jogdand', 'Chairman, Ramelex Pvt. Ltd',
     "We have been regularly participating in MCCIA's vendor development events for the past few years."),
    ('Trupti', 'Trupti Pansare', 'CHRO, Inteliment Technologies',
     'We would sincerely like to compliment the MCCIA team for managing the member engagement and value-added services...'),
    ('Anand', 'Anand Kelkar', 'Managing Director, Kelkar Auto Parts Pvt Ltd',
     "Thanks to the support from MCCIA's Lean Cluster initiative, we have been able to revise our plant layout..."),
    ('Anjali', 'Anjali Sahasrabuddhe', 'Director, Vishwadeep Pressparts Pvt Ltd',
     'I would like to thank MCCIA for organizing an energy audit in our company in association with GIZ.'),
]


class Command(BaseCommand):
    help = 'Create the 6 testimonials shown on the Membership page (only if none exist).'

    def handle(self, *args, **opts):
        if Testimonial.objects.exists():
            self.stdout.write('Testimonials already exist - nothing done.')
            return
        for i, (key, name, desig, quote) in enumerate(ROWS):
            t = Testimonial(quote=quote, name=name, designation=desig, order=i)
            with open(SEED / ('t-%s.jpg' % key), 'rb') as f:
                t.photo.save('%s.jpg' % key.lower(), File(f), save=False)
            t.save()
        self.stdout.write(self.style.SUCCESS('Created 6 testimonials.'))
