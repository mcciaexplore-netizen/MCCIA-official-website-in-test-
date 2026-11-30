from pathlib import Path

from django.core.files import File
from django.core.management.base import BaseCommand

from website.models import Committee, Initiative

DATA = Path(__file__).parent / 'seed_data'

TECH = ('Innovation and Technology Transfer Cell, MCCIA Supported by Rajiv Gandhi Science and '
        'Technology Commission, Govt of Maharashtra')
MSME_DESK = ('To study in detail the problems of MSMEs and provide viable solution, we launched MSME '
             'Facilitation Desk. This desk has focused on different services catering to unique needs of MSMEs.')
WOMEN = ("MCCIA's expert advice and targeted initiatives strive to promote a vibrant and inclusive "
         'ecosystem in which women entrepreneurs can thrive.')
AGRI = ('With a view to professionalize, strengthen and commercialize Agriculture and its Allied '
        'Activities, MCCIA started the Agriculture & Agribusiness Committee in 1992.')

INITIATIVES = [
    ('Auto Cluster', 'The Auto Cluster Development and Research Institute is an initiative of the Mahratta '
     'Chamber of Commerce, Industries and Agriculture (MCCIA) and is supported by the Pimpri Chinchwad '
     'Municipal Corporation and Government of Maharashtra.'),
    ('Electronics Cluster', 'Electronic Manufacturing Clusters (EMC) Scheme under the Ministry of Electronics '
     'and Information Technology (MeitY), Government of India'),
    ('Mfg. Lean Transfer', "The Ministry of MSME, Government of India, has launched the 'Lean Manufacturing "
     "Cluster' Scheme for the benefit of the SMEs in India."),
    ('Technology Transfer', TECH),
    ('Awards', TECH),
    ('PPCR', TECH),
    ('Urban Data Observatory', TECH),
    ('Pune Alternate Fuel Conclave', 'To attract investment in alternate fuels & clean mobility in Maharashtra '
     'by positioning the state as a domain leader.'),
    ('MSME Facilitation Desk', MSME_DESK),
    ('Digital Directory', MSME_DESK),
    ('CEWE', WOMEN),
    ('PIBS', WOMEN),
    ('Fellowship Program', WOMEN),
]

COMMITTEES = [
    ('Agriculture', AGRI),
    ('Corporate Legislation', AGRI),
    ('Defence', 'The committee was established with a purpose to create a synergy between the Defence '
     'establishments and the Industry.'),
    ('Electronics', 'The committee was formed with the purpose of giving boost to the Electronics Industry '
     'through an interaction and dialogue between the various stakeholders in the electronics eco-system.'),
    ('Food Processing', 'The Food Processing Committee has been recently formed to serve as contact point for '
     'enhancing business linkages between farmers, growers and food processing units.'),
    ('HR & IR', 'Actively organizing Interactive Meetings of the Ministers/Government Officers related to '
     'Human Resource Development with industry representatives.'),
    ('IT & ITES', 'To Promote IT and ITES capabilities of Pune region across the globe.\n'
     'To promote use of IT amongst the business community with specific initiatives.'),
    ('Indirect Taxation', 'To create and build a profile for MCCIA as a one-stop resource for GST issues of '
     'industry and trade especially MSME in Maharashtra.'),
    ('Infrastructure', 'The Committee would like to work on Infrastructure related Issues of medium to long '
     'term which would supplement the growth of Pune region.'),
    ('Incubation & Start-ups', "To become a glue to connect all the stakeholders of Pune's Startup, Innovation "
     'and Incubation ecosystem to enable them to pull together and leverage each other.'),
    ('MSME', 'A Strong and Enterprising MSMEs in Manufacturing Sector in Pune District. To provide relevant '
     'and implementable support to Micro, Small and Medium Enterprises in Manufacturing Sector in enhancing '
     'their capabilities and in overcoming their problems.'),
    ('Direct Taxation', 'The Taxation Committee is one of the most important committee of the MCCIA. The main '
     'function of the Committee is to examine the Direct Tax and Goods and Service Tax related laws, rules, '
     'regulations, circulars, notifications etc., which may be enacted or issued by the Government.'),
    ('Women Entrepreneurs', 'The committee was set up with the purpose of supporting, strengthening and '
     'empowering Women Entrepreneurs. Under a panel of experts, Women Entrepreneurs are guided and encouraged '
     'to set up and enhance their business.'),
    ('Energy Committee', 'Energy Committee Our committee is dedicated to promoting sustainable energy '
     'practices and addressing energy-related issues in the industry.'),
]


class Command(BaseCommand):
    help = 'Create the Initiatives and Committees cards from the Figma design (only for empty tables).'

    def fill(self, model, rows, prefix):
        if model.objects.exists():
            self.stdout.write('%s already has rows - skipped.' % model.__name__)
            return
        for i, (title, text) in enumerate(rows, start=1):
            card = model(title=title, description=text, order=i)
            name = '%s-%02d.png' % (prefix, i)
            with open(DATA / name, 'rb') as f:
                card.icon.save(name, File(f), save=False)
            card.save()
        self.stdout.write(self.style.SUCCESS('%s: %d cards created.' % (model.__name__, len(rows))))

    def handle(self, *args, **opts):
        self.fill(Initiative, INITIATIVES, 'ini')
        self.fill(Committee, COMMITTEES, 'com')
