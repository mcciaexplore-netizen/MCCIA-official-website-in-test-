from django.core.management.base import BaseCommand

from website.models import Committee, CommitteeMember

# Side-list order from the Figma committee page. MSME is not in that list (in_menu=False).
MENU = ['Agriculture', 'Corporate Legislation', 'Defence', 'Electronics', 'Food Processing', 'Foreign Trade',
        'Higher Education & Skil Development', 'HR & IR', 'IT & ITES', 'Indirect Taxation', 'Infrastructure',
        'Incubation & Start Ups', 'Direct Taxation', 'Women Entrepreneurs', 'Energy Committee']
# Names used by the cards seed that differ from the side list.
ALIASES = {'Incubation & Start-ups': 'Incubation & Start Ups'}

AGRI_ACTIVITIES = (
    'Government Representations\n'
    'Interventions In Policy Measures\n'
    'Create And Enhance Awareness Of The Government Measures And Regulations\n'
    'Business Linkages Between Farmers And Agriculture & Food Processing Units\n'
    'Information Dissemination Through Seminars, Workshops, Discussion Meetings On Various Agribusiness Subjects.'
)
AGRI_MEMBERS = [
    ('Mr. Umeshchandra Sarangi (IAS Retd.)', 'prashantj@mcciapune.com', 'Force Motors Ltd.'),
    ('Mr. Shantanu Jagtap', 'shantanuj@mcciapune.com', 'Director, Officer Incharge'),
]


class Command(BaseCommand):
    help = ('Give committees their slug / side-list position, add the two committees that only appear in the '
            'side list, and fill the Agriculture page from the Figma design.')

    def handle(self, *args, **opts):
        for c in Committee.objects.all():
            name = ALIASES.get(c.title, c.title)
            if name in MENU:
                c.title = name if c.title in ALIASES else c.title
                c.menu_order = MENU.index(name) + 1
                c.in_menu = True
            else:
                c.in_menu = False   # e.g. MSME: a card, but not in the side list
            c.slug = ''
            c.save()
        for name in ('Foreign Trade', 'Higher Education & Skil Development'):
            if not Committee.objects.filter(title=name).exists():
                Committee.objects.create(
                    title=name, order=100 + MENU.index(name), menu_order=MENU.index(name) + 1,
                    in_cards=False, description='Details will be updated shortly.')
        agri = Committee.objects.get(title='Agriculture')
        if not agri.activities:
            agri.activities = AGRI_ACTIVITIES
            agri.save()
        if not agri.members.exists():
            for i, (n, e, d) in enumerate(AGRI_MEMBERS, 1):
                CommitteeMember.objects.create(committee=agri, name=n, email=e, designation=d, order=i)
        self.stdout.write(self.style.SUCCESS('Committee detail pages ready.'))
