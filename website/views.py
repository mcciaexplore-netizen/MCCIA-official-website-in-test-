from datetime import timedelta, datetime

from django.core.exceptions import ValidationError
from django.core.validators import validate_email
import logging

import time as _time

from django.db import OperationalError, transaction
from django.db.models import Prefetch
from django.http import Http404, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render

from django.utils import timezone
from django.views.decorators.http import require_POST

from .models import (AwardNomination, Committee, Event, Milestone, VisionMission, FlagshipEvent, Initiative, Interest, NewsletterSubscriber,
                     Office, Panorama, Story,
                     StoryGroup, Testimonial, VisaContact, PastEventReport, Blog, AdvisoryContact, PastPresident, LibraryStat, LibraryCategory, CommitteeMember, Lounge, LoungeNotice, PastEventCategory, Studio)


# Home "Latest Updates": banner (left) and text (right) share one list so they always show the same item.
# Banners and links are the live site's current home carousel (local copies in static/img/updates/).
HOME_UPDATES = [
    {'image': 'img/updates/pune-expo.jpg', 'alt': 'Pune Expo 2026', 'url': '/stallbookings/pune-expo-page/',
     'title': 'Pune Expo 2026', 'line1': '22nd to 24th December 2026', 'line2': 'At, Auto Cluster Premises, Chinchwad, Pune'},
    {'image': 'img/updates/ahilyanagar.png', 'alt': 'Ahilyanagar Industrial Directory 2026', 'url': 'https://docs.google.com/forms/d/e/1FAIpQLSedOyJa2Zhmsj0E7mdPlukdOmFgCfQJpXTNg0ku-_lxWHG6zw/viewform',
     'title': 'Ahilyanagar Industrial Directory 2026', 'line1': 'List your company for free', 'line2': 'Sponsorship & advertising open'},
    {'image': 'img/updates/defence-expo.jpg', 'alt': 'MCCIA Defence, Aerospace & Space Expo 2026', 'url': '/stallbookings/defence-expo-page/',
     'title': 'Defence, Aerospace & Space Expo', 'line1': '3rd to 5th December 2026', 'line2': 'At, Auto Cluster Exhibition Centre, Chinchwad, Pune'},
    {'image': 'img/updates/pibs.jpg', 'alt': 'Pune International Business Summit 2027', 'url': '/initiatives/pibs/',
     'title': 'Pune International Business Summit', 'line1': '16th-17th February, 2027', 'line2': 'At, JW Marriott, S.B Road, Pune'},
]


def home(request):
    """GET /  - Homepage.

    Context:
      story_groups: list of dicts for the stories row, in admin order.
        {id, title, cover, has_stories,
         stories: [{id, image, caption, link, created}]}   (active stories only)
    """
    active = Prefetch('stories', queryset=Story.objects.filter(is_active=True), to_attr='active_stories')
    groups = []
    for g in StoryGroup.objects.prefetch_related(active):
        groups.append({
            'id': g.id,
            'title': g.title,
            'cover': g.cover.url,
            'has_stories': bool(g.active_stories),
            'stories': [
                {'id': s.id, 'image': s.image.url, 'caption': s.caption,
                 'link': s.link, 'created': s.created_at.isoformat()}
                for s in g.active_stories
            ],
        })
    return render(request, 'website/home.html', {'story_groups': groups, 'updates': HOME_UPDATES})


@require_POST
def newsletter_subscribe(request):
    """POST /newsletter/subscribe/  - Footer newsletter form.

    Body (form-encoded): name (required), organisation (optional), email (required).
    Responses (JSON):
      201 {"ok": true,  "message": "Subscribed."}
      400 {"ok": false, "errors": {"field": "message"}}
    """
    name = request.POST.get('name', '').strip()
    organisation = request.POST.get('organisation', '').strip()
    email = request.POST.get('email', '').strip().lower()

    errors = {}
    if not name:
        errors['name'] = 'Name is required.'
    try:
        validate_email(email)
    except ValidationError:
        errors['email'] = 'Enter a valid email address.'
    if not errors and NewsletterSubscriber.objects.filter(email=email).exists():
        errors['email'] = 'This email is already subscribed.'
    if errors:
        return JsonResponse({'ok': False, 'errors': errors}, status=400)

    NewsletterSubscriber.objects.create(name=name, organisation=organisation, email=email)
    return JsonResponse({'ok': True, 'message': 'Subscribed.'}, status=201)


def virtual_tour(request):
    """GET /virtual-tour/  - Grid of office cards.

    Context: offices (all Office rows, in admin order). A card is clickable only when
    office.has_tour is true.
    """
    return render(request, 'website/virtual_tour.html', {'offices': Office.objects.all()})


def office_tour(request, slug):
    """GET /virtual-tour/<slug>/  - 360 viewer for one office.

    404 if the slug does not exist or the office has no tour.
    Context: office, tour (dict embedded as JSON for the viewer):
      {"panoramas": [{"name", "image", "thumb", "book_url"}]}   in admin order
    """
    office = get_object_or_404(Office, slug=slug, has_tour=True)
    tour = {'panoramas': [
        {'name': p.hall_name, 'image': p.image.url,
         'thumb': p.thumbnail.url if p.thumbnail else p.image.url,
         'book_url': p.book_url.replace('https://www.mcciapune.com/hallbookings/hall-booking-page/', '/hallbookings/hall-booking-page/')}
        for p in office.panoramas.all()
    ]}
    return render(request, 'website/office_tour.html', {'office': office, 'tour': tour})


def membership(request):
    """GET /membership/  - "Why become a member?" page.

    Context:
      testimonials: active Testimonial rows in admin order
        (quote, name, designation, photo - photo may be empty).
    """
    testimonials = Testimonial.objects.filter(is_active=True)
    return render(request, 'website/membership.html', {'testimonials': testimonials})


def events(request):
    """GET /events/  - Events listing with synchronised filters (modelled on the live MCCIA events page).

    Query params (all optional; combined with AND between groups, OR inside a group):
      location: repeatable, values from Event.LOCATIONS keys
      interest: repeatable, Interest names (Areas of Interest)
      program:  one of Event.PROGRAMS (Program Tags)
      month:    'YYYY-MM'
    Context:
      events: matching active events from today onwards, chronological
      locations / interests / programs / months: option lists, each option carries
        value, label, count (how many events it would show with the OTHER filters applied) and checked
      filters_active: True when any filter is applied (shows the Clear link)
    Past events are never listed.
    """
    today = timezone.localtime().replace(hour=0, minute=0, second=0, microsecond=0)
    base = list(Event.objects.filter(is_active=True, start_at__gte=today).prefetch_related('interests'))

    loc_keys = dict(Event.LOCATIONS)
    sel_loc = [l for l in request.GET.getlist('location') if l in loc_keys]
    sel_int = [i for i in request.GET.getlist('interest')]
    sel_prog = request.GET.get('program', '')
    if sel_prog not in Event.PROGRAMS:
        sel_prog = ''
    sel_month = request.GET.get('month', '')

    def month_of(e):
        return timezone.localtime(e.start_at).strftime('%Y-%m')

    def matches(e, skip=''):
        if skip != 'location' and sel_loc and e.location not in sel_loc:
            return False
        if skip != 'interest' and sel_int and not ({i.name for i in e.interests.all()} & set(sel_int)):
            return False
        if skip != 'program' and sel_prog and e.program != sel_prog:
            return False
        if skip != 'month' and sel_month and month_of(e) != sel_month:
            return False
        return True

    shown = [e for e in base if matches(e)]

    def count(skip, pred):
        return sum(1 for e in base if matches(e, skip) and pred(e))

    locations = [{'value': k, 'label': v, 'checked': k in sel_loc, 'count': count('location', lambda e, k=k: e.location == k)}
                 for k, v in Event.LOCATIONS]
    interests = [{'value': i.name, 'label': i.name, 'checked': i.name in sel_int,
                  'count': count('interest', lambda e, n=i.name: any(x.name == n for x in e.interests.all()))}
                 for i in Interest.objects.all()]
    programs = [{'value': p, 'label': p, 'checked': p == sel_prog, 'count': count('program', lambda e, p=p: e.program == p)}
               for p in Event.PROGRAMS]
    month_keys = sorted({month_of(e) for e in base})
    months = [{'value': m, 'label': datetime.strptime(m, '%Y-%m').strftime('%B %Y'), 'checked': m == sel_month,
               'count': count('month', lambda e, m=m: month_of(e) == m)} for m in month_keys]

    return render(request, 'website/events.html', {
        'events': shown,
        'locations': locations, 'interests': interests, 'programs': programs, 'months': months,
        'month_all_checked': not sel_month, 'program_all_checked': not sel_prog,
        'filters_active': bool(sel_loc or sel_int or sel_prog or sel_month),
    })


def initiatives(request):
    """GET /initiatives/  - grid of active Initiative cards in admin order.

    Context: cards (title, paragraphs, icon, link). Response: 200 HTML.
    """
    return render(request, 'website/initiatives.html', {'cards': Initiative.objects.filter(is_active=True)})


def committees(request):
    """GET /about-us/committees/  - grid of active Committee cards in admin order.

    Context: cards (title, paragraphs, icon, link). Response: 200 HTML.
    """
    return render(request, 'website/committees.html', {'cards': Committee.objects.filter(is_active=True, in_cards=True)})


def about(request):
    """GET /about-us/  - About MCCIA page.

    Context: milestones - Milestone rows (year, title, photo) in admin order, shown as the
    photo strip + year timeline. The rest of the page is static copy.
    """
    return render(request, 'website/about.html', {'milestones': Milestone.objects.all()})


def vision_mission(request):
    """GET /about-us/vision-and-mission/  - Vision and Mission page.

    Context: vm - the VisionMission row (vision_paragraphs, mission_items), or None if the
    admin has not created one yet (the page then shows empty panels).
    """
    return render(request, 'website/vision_mission.html', {'vm': VisionMission.objects.first()})


def visa_recommendation(request):
    """GET /services/visa-recommendation/  - Services > Visa Recommendation (modelled on the live page).

    Static context: criteria (5 eligibility points), contacts (office, name, email, phone for 4 offices).
    Intro, fee (Rs 150 per letter) and office timings are static copy in the template. The Apply button
    has no target page yet. 200 HTML.
    """
    return render(request, 'website/visa_recommendation.html', {
        'criteria': [
            "Mandatory MCCIA membership, with the current year's subscription fees paid before proceeding.",
            'A one-time Indemnity Bond, or other notified instrument, of Rs 500 in favour of MCCIA. It stays valid until '
            "rescinded by law or a change in the Chamber's procedure.",
            'If a bond was already shared for Certificate of Origin and allied activities, a separate bond is not needed.',
            'A copy of the passport of each person travelling to collect the letter.',
            'Regular users can keep a deposit with MCCIA, which is debited each time a letter is issued.',
        ],
        'contacts': [
            {'office': 'Senapati Bapat Road', 'name': 'Mr. Mahesh Kabadi', 'email': 'maheshk@mcciapune.com', 'phone': '020-25709213'},
            {'office': 'Bhosari', 'name': 'Mr. Mandar Marathe', 'email': 'mandarm@mcciapune.com', 'phone': '+91 9881972139'},
            {'office': 'Tilak Road', 'name': 'Mr. Sasidharan P V', 'email': 'sasidharan@mcciapune.com', 'phone': '+91 9527733062'},
            {'office': 'Hadapsar', 'name': 'Mr. Parikhit Das', 'email': 'parikshitd@mcciapune.com', 'phone': '+91-20-26877010/11'},
        ],
    })


def past_events_pibs(request):
    """GET /media/past-events/pibs/  - Past Events - PIBS report downloads.

    Context: reports - active PastEventReport rows (title, cover, file) in admin order.
    The Download button links to report.file when uploaded, otherwise it is disabled.
    """
    return render(request, 'website/past_events.html',
                  {'reports': PastEventReport.objects.filter(is_active=True)})


def blogs(request):
    """GET /media/blogs/  - Media > Blogs card grid.

    Context: blogs - active Blog rows (title, image, tag_list, date_label, link) in admin order.
    """
    return render(request, 'website/blogs.html', {'blogs': Blog.objects.filter(is_active=True)})


def advisory(request):
    """GET /services/advisory/  - Services > Advisory page.

    Context: contacts - active AdvisoryContact rows (name, email, topic) in admin order,
    shown in a scroll area (two rows visible). Intro text is static copy.
    """
    return render(request, 'website/advisory.html',
                  {'contacts': AdvisoryContact.objects.filter(is_active=True)})


def past_presidents(request):
    """GET /about-us/past-presidents/  - About Us > Our Past Presidents grid.

    Context: presidents - active PastPresident rows (name, term, photo) in admin order
    (most recent first). A card without a photo shows only the navy fade.
    """
    return render(request, 'website/past_presidents.html',
                  {'presidents': PastPresident.objects.filter(is_active=True)})


def our_team(request):
    """GET /about-us/our-team/  - About Us > Our Team (director general on top, then rows of 3).

    Static context: rows - [[lead], rest]; each member {name, role, photo (static path)}. Photos live in
    static/img/team/. Source: the 9 members of the live Team tab.
    """
    def m(name, role, f):
        return {'name': name, 'role': role, 'photo': 'img/team/%s.jpg' % f}
    lead = [m('Mr. Prashant Girbane', 'Director General', 'girbane')]
    rest = [m('Mr. Sudhanwa Kopardekar', 'Director', 'kopardekar'), m('Mr. Prashant Jogalekar', 'Director', 'jogalekar'),
            m('Mr. Chintamani Shotri', 'Director', 'shotri'), m('Mr. Nikhil Jain', 'Director', 'jain'),
            m('Mr. Satish Joshi', 'Associate Director', 'joshi'), m('Mr. Shrikrishna Gadgil', 'Associate Director', 'gadgil'),
            m('Mr. Shantanu Jagtap', 'Associate Director', 'jagtap'), m('Mr. Aniruddha Brahma', 'Associate Director', 'brahma')]
    return render(request, 'website/our_team.html', {'rows': [lead, rest]})


def career(request):
    """GET /about-us/career/  - About Us > Career (Life at MCCIA + open positions).

    Context: openings - active CareerOpening rows; locations, job_types - distinct filter values.
    Filtering (search, location, type, experience) is done in the browser (static/js/career.js).
    """
    from .models import CareerOpening
    openings = list(CareerOpening.objects.filter(is_active=True))
    return render(request, 'website/career.html', {
        'openings': openings,
        'locations': sorted({o.location for o in openings}),
        'job_types': sorted({o.job_type for o in openings})})


@require_POST
def career_apply(request):
    """POST /about-us/career/apply/  - job application (multipart).

    Fields: opening (id, optional), name, email, phone (10-15 digits), message, resume (pdf/doc/docx, max 5 MB).
    201 {"ok": true, "message"} ; 400 {"ok": false, "errors": {field: msg}}.
    """
    from django.core.validators import validate_email
    from django.core.exceptions import ValidationError
    from .models import CareerOpening, JobApplication
    p, f = request.POST, request.FILES.get('resume')
    errors = {}
    name, email, phone = p.get('name', '').strip(), p.get('email', '').strip(), p.get('phone', '').strip()
    if not name:
        errors['name'] = 'Name is required.'
    try:
        validate_email(email)
    except ValidationError:
        errors['email'] = 'Enter a valid email address.'
    if not 10 <= len(''.join(c for c in phone if c.isdigit())) <= 15:
        errors['phone'] = 'Enter a valid phone number.'
    if f:
        if not f.name.lower().endswith(('.pdf', '.doc', '.docx')):
            errors['resume'] = 'Upload a PDF or Word file.'
        elif f.size > 5 * 1024 * 1024:
            errors['resume'] = 'File must be under 5 MB.'
    if errors:
        return JsonResponse({'ok': False, 'errors': errors}, status=400)
    opening = CareerOpening.objects.filter(pk=p.get('opening') or 0, is_active=True).first()
    JobApplication.objects.create(opening=opening, name=name, email=email, phone=phone,
                                  message=p.get('message', '').strip(), resume=f or '')
    return JsonResponse({'ok': True, 'message': 'Thank you. Your application has been received. Our HR team will get in touch.'}, status=201)


CONTACT_OFFICES = [
    {'key': 'head', 'name': 'Head Office', 'area': 'Senapati Bapat Road',
     'address': '505, A-Wing, MCCIA Trade Tower, ICC Complex, 403, Senapati Bapat Road, Pune - 411 016, INDIA',
     'phones': ['+91 020 2570 9000'], 'email': 'info@mcciapune.com'},
    {'key': 'branch', 'name': 'Bhosari', 'area': 'Branch Office',
     'address': 'J-462, MIDC, TELCO Road, Ganesh Nagar, Bhosari, Pune - 411026, Maharashtra',
     'phones': ['+91 020 27130700', '+91 020 27130800']},
    {'key': 'branch', 'name': 'Tilak Road', 'area': 'Branch Office',
     'address': '1014, Shukrawar Peth, Tilak Road, Pune - 411002, Maharashtra',
     'phones': ['+91 020 24440371', '+91 020 24440472']},
    {'key': 'branch', 'name': 'Hadapsar', 'area': 'Branch Office',
     'address': 'Plot No. 7, A/3, Hadapsar Industrial Estate, Pune - 411013, Maharashtra',
     'phones': ['+91 020 26877010', '+91 020 26877011']},
    {'key': 'branch', 'name': 'Ahmednagar', 'area': 'Branch Office',
     'address': 'MCCIA Building, Plot No. P 86, MIDC, Ahmednagar - 414111, Maharashtra',
     'phones': ['+91 0241 2777837']},
]


def contact_us(request):
    """GET /about-us/contact-us/  - About Us > Contact Us (offices + enquiry form).

    Context: offices - head office and 4 branches (name, area, address, phones, email); domain_choices.
    The office filter (All / Head Office / Branches) is client-side; the form posts to msme_connect.
    """
    from .models import ConsultationRequest
    return render(request, 'website/contact_us.html', {
        'offices': CONTACT_OFFICES, 'domain_choices': [d for d, _ in ConsultationRequest.DOMAINS]})


def executive_board(request):
    """GET /about-us/executive-board/  - About Us > Executive Board (12 members, 3 per row).

    Static context: members - list of {name, role, org, photo (static path)} in the order of the live page
    (President, two Vice-Presidents, eight Directors, the Director General). Photos live in static/img/board/.
    """
    def m(name, role, org, f):
        return {'name': name, 'role': role, 'org': org, 'photo': 'img/board/%s.jpg' % f}
    members = [
        m('Mr. Arvind Goel', 'President', 'Chairman, Tata AutoComp Systems Ltd.', 'goel'),
        m('Dr. Vidya Yeravdekar', 'Vice - President', 'Pro Chancellor, Symbiosis International University', 'yeravdekar'),
        m('Mr. Rakesh Sharma', 'Vice - President', 'Joint Managing Director, Bajaj Auto Ltd.', 'sharma'),
        m('Dr. Ajit Ranade', 'Director', 'Director, Axar Digital Services Pvt. Ltd.', 'ranade'),
        m('Mr. Anand Chordia', 'Director', 'Director, Pravin Masalawale', 'chordia'),
        m('Mr. Vivek Sadhale', 'Director', 'Co-Founder, LegaLogic Consulting Pvt. Ltd.', 'sadhale'),
        m('Ms. Zelam Chaubal', 'Director', 'Director, Kesari Tours & Travels Pvt. Ltd.', 'chaubal'),
        m('Mr. Zal Cooper', 'Director', 'Director, Cooper Corporation Pvt. Ltd.', 'cooper'),
        m('Dr. Anand Deshpande', 'Director', 'Founder & Chairman, Persistent Systems Ltd.', 'deshpande'),
        m('Ambassador Gautam Bambawale', 'Director', 'Former Ambassador, Ministry of External Affairs, Govt. of India', 'bambawale'),
        m('Mr. Milind Kamble', 'Director', 'Chairman, Dalit Indian Chamber of Commerce and Industries', 'kamble'),
        m('Mr. Prashant Girbane', 'Director General', 'Director General, MCCIA', 'girbane'),
    ]
    return render(request, 'website/executive_board.html', {'members': members})


AI_BOOK_URL = 'https://mccia-connect.vercel.app/book/ai-consultation'   # booking site used by the live page
AI_CONTACT = 'Ismail.fellow@mcciapune.com'


def ai_studio(request):
    """GET /initiatives/ai-studio/  - Initiatives > AI Studio (MCCIA Applied AI Studio), built from the live page.

    Static context: stats (4 hero counters), timeline (2), steps (3), offerings (3 cards; the last has a tool list),
    programs (2), impact (4 stat cards in 2 groups), stories (6 MSME cards), insights (4), before / after (chips),
    faqs (5), book_url (external booking site, opens in a new tab), contact (email). The counters count up in the
    browser (static/js/aistudio.js); FAQs are <details> elements. 200 HTML.
    """
    img = lambda f: 'img/aistudio/%s.jpg' % f
    return render(request, 'website/ai_studio.html', {
        'book_url': AI_BOOK_URL, 'contact': AI_CONTACT,
        'stats': [(1700, 'MSMEs Sensitized'), (1115, 'Total Participants'), (12, 'Districts Covered'), (100, 'AI Applications Built')],
        'timeline': [
            ('2024', 'MCCIA AI Series Launched', 'Statewide boot camps and virtual webinars reached 1,115 active participants across Maharashtra.'),
            ('June 2025', 'Dedicated Applied AI Studio', 'The focus moved from awareness programmes to hands-on implementation and technical assessments.')],
        'steps': [
            ('01', 'Consult', 'A one-on-one session to understand your business, your challenges and your goals.'),
            ('02', 'Build', 'We design and develop either a ready-made tool or a custom application for you.'),
            ('03', 'Deploy & Grow', 'We deploy it, train your team, and follow up with sessions and workshops.')],
        'offerings': [
            {'img': img('onee_real'), 'alt': 'Personalised AI Consultations', 'title': 'Personalised AI Consultations',
             'tag': 'Understand exactly where AI fits in your business.',
             'text': 'Workshops with your team to map the AI opportunities that will make the biggest difference to your business.', 'tools': []},
            {'img': img('custom'), 'alt': 'Custom AI Application Development', 'title': 'Custom App Development',
             'tag': "When off-the-shelf tools aren't enough, we help you build them.",
             'text': 'We conceptualise, design, develop and deploy tailored apps, with workshops and follow-ups after launch.', 'tools': []},
            {'img': img('ai'), 'alt': 'Ready-to-Deploy AI Solutions', 'title': 'Ready-to-Deploy AI Solutions',
             'tag': 'Start using AI in your business within days.',
             'text': 'Our library of pre-built tools connects to your data and systems with minimal setup:',
             'tools': ['Social Media Manager', 'Business Card Scanner', 'Visitor Management System',
                       'Attendance Management System', 'Automated Report Generation']}],
        'programs': [
            {'img': img('ai_hackathon'), 'alt': 'AI Hackathon', 'title': 'AI Hackathon',
             'text': 'A monthly intensive where MSME teams build and present AI solutions to real business challenges. The best ideas are mentored towards deployment.'},
            {'img': img('tech-pe-charcha'), 'alt': 'Tech Pe Charcha', 'title': 'Tech Pe Charcha',
             'text': 'A monthly roundtable where entrepreneurs, professionals and AI practitioners share experience and discuss how to adopt AI.'}],
        'impact': [
            ('1-on-1 Consultations', [(600, '+', 'Unique Companies Benefitted', 'Custom AI assessments for each business.'),
                                      (100, '+', 'Building Custom AI Apps', 'Active MSMEs co-developing apps with the studio.')]),
            ('Technical Workshops', [(200, '+', 'Unique Companies Attended', 'District-level hands-on workshops.'),
                                     (80, '%', 'Workflow Efficiency Gains', 'Average gain reported by participants.')])],
        'stories': [
            ('Retail & Skincare, Ahilyanagar', 'Ansh Creations', 'Aarti Joshi', ['ChatGPT', 'DeepSeek', 'Meta AI'],
             'Review analysis with DeepSeek showed demand for specialised formulations and improved product alignment by 30%. Branding research dropped from a day to under 2 hours.'),
            ('Bakery & Food, Ahilyanagar', 'Unibakes', 'Aaswari Natu', ['ChatGPT', 'Aaryak', 'Invoicing'],
             'Targeted social marketing for millet biscuits lifted order conversion from 20% to 50%, and automated billing saved hours of manual work.'),
            ('Handmade Crafts, Pune', 'Sutra-Shilpa', 'Shalmali Bapat', ['ChatGPT', 'Canva', 'AI'],
             'Doing marketing and design in-house saved INR 15,000 to 20,000 a month in agency costs.'),
            ('Technical Services, Pune', 'VRF Aircon Pvt Ltd', 'Krushna Jadhav', ['ChatGPT', 'Excel', 'Macros'],
             'Technical correspondence and reports that took an hour are now drafted in 15 minutes.'),
            ('Legal Services, Pune', 'Adv. Prachi Sonawane', 'Prachi Sonawane', ['ChatGPT', 'MikeLegal'],
             'Trademark conflict research that used to take days now takes 45 minutes.'),
            ('Agri-business, Jalna', 'Krushisangam Agro', 'Ajit Khedkar', ['Meta AI', 'WhatsApp'],
             'WhatsApp-based Meta AI helps with crop diagnostics, pricing and buyer messages.')],
        'insights': [('66.7', 'Productivity Gains', 'of builders reported higher productivity.'), ('54.9', 'Efficiency Increases', 'saw their processes run more efficiently.'),
                     ('42.2', 'Response Speedup', 'responded to customers and partners faster.'), ('26.5', 'Outsourcing Savings', 'cut spend on outsourced work.')],
        'before': ('Before: AI Perception', ['Robotic Complexity', 'For Tech Giants Only', 'Expensive Setup', 'Unnecessary Friction'],
                   'Entrepreneurs saw AI as a steep learning curve that belonged to corporate IT.'),
        'after': ('After: Daily Companion', ['Smarter Assistant', 'Time-Saver', 'Free Ad Copy', 'Creative Spark'],
                  'Participants now use simple chat assistants as everyday advisors.'),
        'faqs': [
            ('What is AI and how can it help my business?', 'Think of AI as a digital team member. It can take over routine tasks, spot patterns in your data and personalise how you deal with customers.'),
            ('Can small businesses also implement AI?', 'Yes. Cloud and subscription tools need little upfront cost. Start with one pain point and grow from there.'),
            ('How do I pick the right first AI project?', 'Choose something small, repetitive and measurable, such as meeting notes or drafting emails.'),
            ('How can AI improve customer service?', 'Chatbots can answer at any hour, requests can be routed to the right person, and early signs of frustration can be spotted.'),
            ('What are the main risks of AI I should plan for?', 'Confident but wrong answers, biased data and downtime. Keep a human in charge of anything important.')],
    })


def executive_committee(request):
    """GET /about-us/executive-committee/  - About Us > Executive Committee (Elected and Co-opted Members).

    No context. The design shows intro copy and one large empty grey panel (content area not
    supplied), so the page is static for now.
    """
    return render(request, 'website/executive_committee.html')


def library(request):
    """GET /library/  - Library page.

    Context: stats - LibraryStat rows (count, label); categories - active LibraryCategory rows.
    Intro, visit note, contact card and address are static copy in the template.
    """
    return render(request, 'website/library.html', {
        'stats': LibraryStat.objects.all(),
        'categories': LibraryCategory.objects.filter(is_active=True),
    })


def committee_detail(request, slug):
    """GET /about-us/committees/<slug>/  - one committee's page (404 if unknown or inactive).

    Context: committee (title, description intro, activity_list, achievement_list, title_split),
    members (CommitteeMember rows), menu (all active committees with in_menu, by menu_order,
    for the side list). The layout is identical for every committee; only the content changes.
    """
    committee = get_object_or_404(Committee, slug=slug, is_active=True)
    return render(request, 'website/committee_detail.html', {
        'committee': committee,
        'members': committee.members.all(),
        'menu': Committee.objects.filter(is_active=True, in_menu=True).order_by('menu_order', 'id'),
    })


def lounge_booking(request):
    """GET /services/members-lounge-booking/  - Members Lounge Booking.

    Query param (optional): location - one of Event.LOCATIONS (e.g. 'S.B Road'); clicking the
    selected location again clears it. Context: lounges (active Lounge rows, filtered),
    locations (filter options), selected_location, notices (active LoungeNotice rows).
    """
    location = request.GET.get('location', '')
    qs = Lounge.objects.filter(is_active=True)
    if location in dict(Event.LOCATIONS[:4]):
        qs = qs.filter(location=location)
    else:
        location = ''
    return render(request, 'website/lounge_booking.html', {
        'lounges': qs,
        'locations': [l for l, _ in Event.LOCATIONS[:4]],
        'selected_location': location,
        'notices': LoungeNotice.objects.filter(is_active=True),
    })


def auto_cluster(request):
    """GET /initiatives/auto-cluster/  - Initiatives > Auto Cluster Development and Research Institute.

    Static context: services (title + image paths for 3D Printing & Vacuum Casting, Machine Shop,
    Rubber & Polymer Testing, Environmental Test Lab). Overview, MD message, team photo and contact
    are static in the template. Sidebar links to the other initiative/award pages are "#" (not built). 200 HTML.
    """
    def imgs(prefix, n, ext='png'):
        return ['img/ac/%s%d.%s' % (prefix, i, ext) for i in range(1, n + 1)]
    return render(request, 'website/auto_cluster.html', {'services': [
        {'title': '3D Printing & Vacuum Casting', 'images': imgs('3d_printing', 5)},
        {'title': 'Machine Shop (Prototype Manufacturing)', 'images': imgs('machine_shop', 4)},
        {'title': 'Rubber & Polymer Testing / Analysis Testing', 'images': ['img/ac/analysis_testing.png']},
        {'title': 'Environmental Test Lab', 'images': ['img/ac/environmental.png']},
    ]})


def visitor(request):
    """GET /services/visitor/  - Services > Visitor (visitor check-in, front end only).

    Four-step flow handled in the browser (static/js/visitor.js): 1 visit details, 2 contact details,
    3 verification (manual entry works; Aadhaar QR needs a verification service that is not connected),
    4 welcome summary. Nothing is submitted or stored yet.
    Context: branches (office list), purposes (visit purposes) - both are placeholders to be confirmed. 200 HTML.
    """
    return render(request, 'website/visitor.html', {
        'branches': ['Senapati Bapat Road (MCCIA Trade Tower)', 'Bhosari', 'Tilak Road', 'Hadapsar', 'Ahmednagar'],
        'purposes': ['Meeting', 'Event / Training', 'Library', 'Certificate of Origin / Visa Recommendation', 'Other'],
    })


def sustainability_desk(request):
    """GET /services/sustainability-desk/  - Services > Sustainability Desk.

    Static context: help_points (10), why_points (5), value_points (4), faqs (8 question/answer pairs).
    Contact block is static in the template. The live site's sub-pages (Awareness Presentation, Case Study,
    Our Members Say, Sustainable Business, Excellence Report, Related Events) are not built. 200 HTML.
    """
    return render(request, 'website/sustainability_desk.html', {
        'help_points': [
            'Improving the bottom line by pursuing profit, planet and people goals together.',
            'Gaining access to multinational clients by adapting to emerging trends.',
            'Strengthening business continuity through proactive responses.',
            'Identifying hidden risks early.',
            'Finding new opportunities.',
            'Connecting with stakeholders to create value.',
            'Securing long-term business value.',
            'Building skills across cross-functional teams.',
            'Taking part in relevant international awards.',
            'Sharing know-how drawn from international learning, experience and case studies.',
        ],
        'why_points': [
            'Markets are changing, and regulations exist at global, national and local levels.',
            'An uncertain global economy affects many stakeholders, including clients, banks, investors, employees, suppliers, contractors and regulators.',
            'Organizations face pressure to grow revenue and protect profits.',
            'Urbanization, population growth and weather place stress on resources, affecting the planet, people and prosperity.',
            'Businesses should assess current and emerging risks and opportunities to operate more sustainably.',
        ],
        'value_points': [
            'Sustainability reporting measures economic growth, environmental performance and social inclusion, known as the "triple bottom line".',
            'Organizations set targets and indicators for the coming years and build roadmaps to reach them.',
            'Materiality analysis identifies opportunities and risks so the organization can improve steadily.',
            'The result is a Sustainability Report that discloses relevant information to stakeholders.',
        ],
        'faqs': [
            ('What is sustainability?', 'It covers economic, environmental and social performance.'),
            ('What does it mean for business?', 'It involves operational cost savings and added value for products or services.'),
            ('What is sustainable development?', 'Development that meets the needs of current generations without compromising the needs of future ones.'),
            ('Is sustainability compliance?', 'No.'),
            ('Who does it apply to?', 'Any business, institution, government, individual or nation, of any size.'),
            ('Where can I learn more?', 'Visit the Awareness Presentation page of the Sustainability Desk.'),
            ('What are the benefits?', 'Bottom-line gains, team capability, business continuity, risk identification, new opportunities, long-term value and stakeholder connections.'),
            ('How can MCCIA help?', 'By sharing global practices, training teams, improving profitability, implementing actions, developing reports, sharing case studies and serving as a knowledge partner.'),
        ],
    })


def aefc(request):
    """GET /services/agri-export-facilitation-center/  - Services > Agriculture Export Facilitation Centre.

    Static context: slides (6 product photos for the carousel), mission (3 points), topics (19 advisory topics).
    The two infographics (functioning, target audience) are images; Register opens the AEFC Google Form.
    200 HTML.
    """
    return render(request, 'website/aefc.html', {
        'slides': [{'img': 'img/aefc/%s' % f, 'alt': a} for f, a in [
            ('pulses.png', 'Pulses'), ('tea.jpg', 'Tea'), ('rice.jpg', 'Rice'), ('wheat.jpg', 'Wheat'),
            ('grapes.jpg', 'Grapes'), ('export.jpg', 'Export')]],
        'mission': [
            'Serve as a knowledge hub that shares needed information to guide and speed up agri-export and processing in the state.',
            'Provide immediate service and guidance to exporters and farmers who export.',
            'Offer training courses on various export-related issues as needed.',
        ],
        'topics': [
            'Becoming an agriculture exporter', 'Agri-export status and opportunities',
            'Export procedures and documentation', 'Traceability', 'Export terminology and Incoterms',
            'Branding and marketing', 'Agro-processing', 'Minimum Residue Levels (MRL)', 'Orchard management',
            'Government export promotion schemes', 'Role of ECGC in agri-export', 'Role of NPPO in agri-export',
            'Role of APEDA in agri-export', 'Role of CHA in agri-export',
            'Need for Inland Container Depots in agri-export', 'ISPM 15 measures',
            'Packhouse and special export treatments', 'Country-wise protocols and quality parameters',
            'Advanced export certifications',
        ],
    })


def certificate_of_origin(request):
    """GET /services/certificate-of-origin/  - Services > Certificate of Origin (Non-Preferential).

    Static content (steps, three downloadable guides hosted on mcciapune.com, office contacts)
    supplied as context: steps, documents (label, kind, url), contacts (office, people). 200 HTML.
    """
    base = 'https://mcciapune.com/media/printmedia/'
    return render(request, 'website/certificate_of_origin.html', {
        'steps': [
            'One time Indemnity Bond on Rs 500 stamp papers or franking.',
            'Blank forms to be purchased (available from any of the MCCIA offices on payment of Rs 3 per form).',
            'Use the prescribed format to type the required information.',
            "Bring the documents for attestation at any of MCCIA's offices for authentication/attestation.",
            'Pay the prescribed fees (by deposit or in cash): Rs 140 for members and Rs 175 for non-members '
            '(one document, up to five copies or five pages), plus Rs 50 per additional page.',
            'MCCIA staff will put the reference number and obtain the signature of the officer concerned.',
            'MCCIA will retain one copy of each of the documents certified.',
            'If your organisation is a regular exporter, it is good practice to keep a deposit that is topped up periodically.',
            'MCCIA will send the GST invoice on a monthly basis for cash transactions, and within a week of a new or additional deposit.',
        ],
        'documents': [
            {'label': 'Guidelines to apply for e-Certificate of Origin (e-COFO)', 'kind': 'PDF',
             'url': base + 'Guidelines_for_availing_Digital_Certificate_of_Origin_from_MCCIA.pdf'},
            {'label': 'Step-by-Step Tutorial with Slide Snippets', 'kind': 'PDF', 'url': base + 'CoFo.pdf'},
            {'label': 'Electronic Certificate of Origin (E-COO) via Tradeconnect Portal of DGFT', 'kind': 'DOCX',
             'url': base + 'ElectronicCertificateofOrigin.docx'},
        ],
        'contacts': [
            {'office': 'Senapati Bapat Road', 'people': [
                {'name': 'Mahesh Kabadi', 'email': 'maheshk@mcciapune.com', 'phone': '020-25709213'},
                {'name': 'Aniruddha Brahma', 'email': 'aniruddhabrahma@mcciapue.com', 'phone': '+91-20-25709275'}]},
            {'office': 'Bhosari', 'people': [
                {'name': 'Mandar Marathe', 'email': 'mandarm@mcciapune.com', 'phone': '+91-20-27130700 / 800'}]},
            {'office': 'Tilak Road', 'people': [
                {'name': 'P V Sasidharan', 'email': 'sasidharan@mcciapune.com', 'phone': '+91-20-27130700 / 800'}]},
            {'office': 'Hadapsar', 'people': [
                {'name': 'Parikshit Das', 'email': 'parikshitd@mcciapune.com', 'phone': '+91-20-26877010 / 11'}]},
            {'office': 'Ahmednagar', 'people': [
                {'name': 'Ravindra Pansare', 'email': 'mccianagar@gmail.com', 'phone': '+91-241-2777837'}]},
        ],
    })


def studio_booking(request):
    """GET /services/studio-booking/  - Services > Studio Booking.

    Context: studios - active Studio rows (photo, contact, equipment list, member / non-member hourly rate).
    The Book button links to Studio.book_url ('#' until a booking flow exists). 200 HTML.
    """
    return render(request, 'website/studio_booking.html', {'studios': Studio.objects.filter(is_active=True)})


def past_events(request):
    """GET /media/past-events/  - Media > Past Events grid of event series.

    Context: categories - active PastEventCategory rows (title, image, link) in admin order.
    PIBS links to /media/past-events/pibs/; the others have no page designed yet.
    """
    return render(request, 'website/past_events_list.html',
                  {'categories': PastEventCategory.objects.filter(is_active=True)})


MSME_DOMAINS = [
    ('Business Setup', ['How do I register a new business?', 'Which business structure suits me: proprietorship, LLP or company?', 'What licences are needed to start?']),
    ('GST & Taxation', ['Do I need GST registration?', 'How do I file returns correctly?', 'How can I handle a GST notice?']),
    ('Finance', ['What loans are available to MSMEs?', 'How do I prepare for a bank loan?', 'How can I improve cash flow?']),
    ('Government Schemes', ['Which central and state schemes apply to me?', 'How do I register on Udyam?', 'How do I claim a subsidy?']),
    ('GeM', ['How do I register as a seller on GeM?', 'How do I list products and bid?']),
    ('Marketing & Branding', ['How do I build a brand on a small budget?', 'How do I find new customers online?']),
    ('Import & Export', ['How do I get an IEC code?', 'What documents does an export shipment need?']),
    ('AI Consultation', ['Where can AI help my business?', 'Which tools are practical for a small firm?']),
    ('Project Proposal & DPR', ['What goes into a Detailed Project Report?', 'How do I prepare a proposal for funding?']),
]
MSME_PUBLICATIONS = [
    'Compilation of 100 Case Studies', 'MSME Handbook', '21 FAQs 2.0', 'Digital Marketing Guide',
    '21 FAQs (English)', '21 FAQs 2.0 (Marathi)']


def msme_helpline(request):
    """GET /initiatives/msme-helpline/  - Initiatives > MSME Helpline (landing page).

    Static context: domains (name + sample questions), publications (titles only, no files yet),
    domain_choices (for the form). Booking form posts to msme_connect. 200 HTML.
    """
    from .models import ConsultationRequest
    return render(request, 'website/msme_helpline.html', {
        'domains': MSME_DOMAINS, 'publications': MSME_PUBLICATIONS,
        'domain_choices': [d for d, _ in ConsultationRequest.DOMAINS]})


MCCIA_HOLIDAYS_RECURRING = {'01-01', '01-26', '05-01', '08-15', '10-02', '12-25'}
MCCIA_HOLIDAYS = {'2026-03-19', '2026-08-28', '2026-09-14', '2026-09-25', '2026-10-20', '2026-11-09', '2026-11-10', '2026-11-11'}


def is_bookable_date(d):
    """Consultation days: Mon-Fri, plus only the 1st and 3rd Saturday; never a holiday (same rule as the live site)."""
    if d.weekday() == 6:
        return False
    if d.weekday() == 5 and (d.day - 1) // 7 + 1 not in (1, 3):
        return False
    return d.strftime('%m-%d') not in MCCIA_HOLIDAYS_RECURRING and d.isoformat() not in MCCIA_HOLIDAYS


@require_POST
def msme_connect(request):
    """POST /initiatives/msme-helpline/connect/  - "Connect with Us" consultation request.

    Body (form-encoded): name (required), company, phone (required, 10-15 digits), domain (one of the
    list), preferred_date (YYYY-MM-DD, not a Sunday), preferred_time (HH:MM), concern.
    Responses (JSON): 201 {"ok": true, "message": "..."} ; 400 {"ok": false, "errors": {field: msg}}.
    Note: 2nd/4th/5th Saturdays and MCCIA holidays are not checked yet (no holiday list).
    """
    from datetime import datetime
    from .models import ConsultationRequest
    p = request.POST
    name, phone = p.get('name', '').strip(), p.get('phone', '').strip()
    domain, concern = p.get('domain', '').strip(), p.get('concern', '').strip()
    errors, date, time = {}, None, None
    if not name:
        errors['name'] = 'Name is required.'
    digits = ''.join(c for c in phone if c.isdigit())
    if not 10 <= len(digits) <= 15:
        errors['phone'] = 'Enter a valid phone number.'
    if domain and domain not in dict(ConsultationRequest.DOMAINS):
        errors['domain'] = 'Choose a domain from the list.'
    if p.get('preferred_date'):
        try:
            date = datetime.strptime(p['preferred_date'], '%Y-%m-%d').date()
            if not is_bookable_date(date):
                errors['preferred_date'] = 'Sundays, 2nd/4th/5th Saturdays and MCCIA holidays are unavailable.'
        except ValueError:
            errors['preferred_date'] = 'Enter a valid date.'
    if p.get('preferred_time'):
        try:
            time = datetime.strptime(p['preferred_time'], '%H:%M').time()
        except ValueError:
            errors['preferred_time'] = 'Enter a valid time.'
    if errors:
        return JsonResponse({'ok': False, 'errors': errors}, status=400)
    ConsultationRequest.objects.create(
        name=name, company=p.get('company', '').strip(), phone=phone, domain=domain,
        preferred_date=date, preferred_time=time, concern=concern)
    return JsonResponse({'ok': True, 'message': 'Thank you. Our team will contact you to confirm the slot.'}, status=201)


def electronic_cluster(request):
    """GET /initiatives/electronic-cluster/  - Initiatives > Electronic Cluster (MCCIA Electronic Cluster Foundation).

    Fully static page (overview, planned CFC facilities, partners, benefits, project cost, contact). The
    copy is condensed from the live page. Sidebar links to unbuilt pages are "#". 200 HTML.
    """
    return render(request, 'website/electronic_cluster.html')


LEAN_CLUSTERS = [
    ('Auto Component Cluster', 10), ('White Goods Cluster', 10), ('Machining and Press Cluster', 10),
    ('Light Engineering Cluster', 10), ('MCCIA Auto Component Pune Cluster', 10),
    ('MCCIA Light Engineering Cluster', 10), ('MCCIA General Engineering Cluster', 10),
    ('MCCIA Machining Cluster', 10), ('MCCIA Amaze Lean Cluster', 10), ('MCCIA KOEL Lean Cluster-1', 8),
    ('MCCIA KOEL Lean Cluster-2', 7), ('MCCIA KOEL Lean Cluster-3', 9), ('MCCIA Amaze Lean Cluster-2', 10)]


def mfg_lean_transfer(request):
    """GET /initiatives/mfg-lean-transfer/  - Initiatives > Mfg Lean Transfer (Lean Manufacturing Clusters).

    Static context: clusters (name, companies) and total (sum, 124). Overview and fee text are static,
    condensed from the live page. The live page says 130 SMEs / 14 mini-clusters in its intro but lists
    13 clusters / 124 companies in the table; both are shown as published. 200 HTML.
    """
    return render(request, 'website/mfg_lean_transfer.html', {
        'clusters': LEAN_CLUSTERS, 'total': sum(n for _, n in LEAN_CLUSTERS)})


def cewe(request):
    """GET /initiatives/cewe/  - Initiatives > CEWE (Centre of Excellence for Women Entrepreneurs).

    Article text is static in the template (copied from the live page). Context: panoramas - active CewePanorama rows
    (360 views, Pannellum viewers after "A Professional Space..."); videos - active
    CeweVideo rows (youtube_id, title) in admin order, embedded between "Impact & Engagement" and
    "Key Services Offered" as on the live page; contacts - two people. 200 HTML.
    """
    from .models import CeweVideo, CewePanorama
    return render(request, 'website/cewe.html', {
        'videos': CeweVideo.objects.filter(is_active=True),
        'panoramas': CewePanorama.objects.filter(is_active=True),
        'contacts': [
            {'name': 'Ms. Satavisha Natu', 'email': 'satavishan@mcciapune.com', 'phone': '+91 9850586619'},
            {'name': 'Ms. Sarika Damle', 'email': 'sarikad@mcciapune.com', 'phone': '+91 9326035556'}]})


def technology_transfer(request):
    """GET /initiatives/technology-transfer/  - Initiatives > Technology Transfer (Innovation and Technology Transfer Cell).

    Static context copied from the live page (read from its HTML): objectives, activities, projects,
    committee (20 members; the convener is static in the template), technologies (title + PDF link; the
    PDFs are hosted on mcciapune.com). The live link for "Value added fish products" is malformed, so
    the clean file name is used. Uses the Initiatives sidebar. 200 HTML.
    """
    base = 'https://mcciapune.com/media/TechnologyTransfer/'
    return render(request, 'website/technology_transfer.html', {
        'objectives': ['Efficient transfer of Technology', 'Encouraging and developing Entrepreneurship',
                       'Encouraging R&D and Innovation', 'Catalyzing Growth of SMEs through Technology Transfer'],
        'activities': ['Identification of technology developed by Government Laboratories/Institutions/Universities',
                       'Assessment of technology viability, sustainability through expert panel',
                       'Packaging the same for Commercial Utilization',
                       'Identify entrepreneurs and end-users interested in taking up projects on the basis of DPRs prepared by the Cell.',
                       'Preparation of DPR & other documents',
                       'Identification of financial institutions to support the project',
                       'Compilation of information on various relevant schemes of the Central and State Governments in various sectors.',
                       'Establish linkage with research establishments involved in research and development of technologies.'],
        'projects': ['Solar drying', 'Vacuum packaging for Fish', 'Emulsion Products', 'Value added products',
                     'Processing Technology for Turmeric, Onion, Garlic and Ginger', 'Cold Storage Facility',
                     'Custard Apple De-Seeder and Solar Cooker', 'Hatchery Technology', 'Just Sip'],
        'committee': ['Dr. Anil Kakodkar, Chairman, Rajiv Gandhi Science and Technology Commission', 'Mr. Pramod Chaudhari, President MCCIA, (co-chair), Executive Chairman, Praj Industries Limited', 'Mr. Satish Magar, Chairman & Managing Director, Magarpatta Township Development& Construction. Co. Ltd.', 'Mr. Prataprao Pawar, Chairman, Sakal Papers Ltd.', 'Dr. D.K. Jain, Additional Chief Secretary (Agri & Marketing), Government of Maharashtra', 'Mr. Arun Firodia, Chairman, Kinetic Engineering Ltd', 'Mr. Mukesh Malhotra, Managing Director, Weikfield Products Corporation LLP', 'Mr. Pradeep Bhargava, Director, Persistent Systems', 'Mr. Ajay Mehta, Managing Director, Deepak Nitrite Ltd.', 'Mr. M.A. Tejani, Managing Director, Gits Food Products Pvt. Ltd.', 'Dr. Arun Sapre (RGSTC), Member Secretary, Rajiv Gandhi Science and Technology Commission, Govt. of Maharashtra', 'Dr. Pramod Kale, Member ( RGSTC), Department of Electronic Science and Integrated Circuit and Information Technology (ICIT)Pvt. Ltd. , University of Pune', 'Dr. Smita Lele , Registrar and Professor of Biochemical Engineering, Food Engineering& Tech.Dept. Institute of Chemical Technology', 'Dr. U.S. Saha, General Manager, NABARD', 'Mr. Ravi Tyagi, General Manager, SIDBI', 'Mr. Shekher Kulkarni, Manik Engineers', 'Dr. Narayan Hegde , Convener – Project Design Team, Trustee and Principal Adviser, BAIF Development Research foundation', 'Dr. Ram Takwale, Member, RGSTC', 'Dr. V.V. Karnik, Sygnet Consultants', 'Mr. Girish Sohani, President, BAIF'],
        'technologies': [{'title': t, 'url': base + f} for t, f in [('Solar plant for drying of fruits and vegetables', 'Solar_Plant_for_Drying_of_Fruits_Vegetables.pdf'), ('Just sip nutritious dehydrated vegetables drink', 'JUST_SIP_Nutritious_Dehydrated_Vegetables_Drink.pdf'), ('Cottage level manufacturing technology of Santa barfi', 'Cottage_level_manufacturing_technology_of_Santra_burfi.pdf'), ('Hatchery technology for quality seed of mud crab', 'Hatchery_Technology_for_Quality_Seed_of_Mud_Crab.pdf'), ('Milk chilling plant with energy optimised heat-based refrigeration', 'Milk_Chilling_Plant_with_Exergy_Optimised_Heat_Based_Refrigeration.pdf'), ('Vacuum and modified atmosphere packaging of fresh fish', 'Vacuum_and_Modified_Atmosphere_Packaging_of_Fresh_Fish.pdf'), ('Processing technology for turmeric, onion, garlic and ginger', 'Processing_Technology_for_Turmeric_Onion_Garlic_and_Ginge.pdf'), ('Pilot scale demonstration of fish and fishery Based', 'Pilot_scale_demonstration_of_Fish_and_Fishery_Based_.pdf'), ('Value added products from Acetes meat', 'Value_Added_Products_from_Acetes_meat.pdf'), ('Value added fish products', 'Value_added_fish_products.pdf'), ('Nutritious supplementary foods from edible food wastes', 'Nutritious_Supplementary_Foods_from_Edible_Food_Wastes.pdf'), ('Nutritionally balanced and healthy value added emulsion products from fish', 'Nutritionally_Balanced_and_Healthy_Value_Added_Emulsion_Productfrom_Fish.pdf')]]})

def pibs(request):
    """GET /initiatives/pibs/  - Initiatives > PIBS 2027 (Pune International Business Summit landing page).

    Static context copied from the live page (read from its HTML): about (3 paragraphs), opportunities (4),
    event (venue details + organizers, from the live event page 3055), highlights (6, label + text), value_points (6), stats (participant countries / CXO companies, last vs
    this edition), carousel (9 photos), tiers (Platinum / Gold with the deliverables table), contacts
    (general, plus the people for Gold and Platinum enquiries), videos (2 YouTube ids). Brochure and report
    PDFs are hosted on mcciapune.com. Register links to the Events page (the live link points to one event
    detail page that does not exist here). 200 HTML.
    """
    gold = [{'name': 'Mr Nikhil Jain', 'role': 'Director', 'email': 'nikhilj@mcciapune.com', 'phone': '+91 9021195528'},
            {'name': 'Mr Sudhanwa Kopardekar', 'role': 'Director', 'email': 'sudhanwak@mcciapune.com', 'phone': '+91 9960822251'}]
    return render(request, 'website/pibs.html', {
        'about': [
            'MCCIA boasts a rich legacy of 92 years, representing approximately 3500+ members across 17+ industry sectors, '
            'including small, medium and large enterprises throughout Maharashtra. We have been actively promoting Pune and '
            'other parts of Maharashtra as compelling investment destinations and crucial centers for goods and services '
            'exports. Additionally, we have been supporting exporters in expanding their global presence.',
            'For over nine decades, MCCIA has worked to connect Maharashtra’s businesses with opportunities beyond its '
            'borders, supporting enterprises in reaching new markets and building stronger international relationships.',
            'Pune International Business Summit 2027 brings this work into one platform.'],
        'opportunities': [
            'Separate concurrent Sessions led by Diplomats, Consul Generals and Trade Commissioners of 25+ countries and their respective Missions.',
            'Key Trends in Policies, Trade and Investment opportunities and emerging Business Prospects.',
            'Strengthening the existing Global Supply Chains and developing alternative ones.',
            'Exclusive Pavilions dedicated to different participating countries, fostering unique engagement opportunities.'],
        'highlights': [
            ('Global Insights', 'Join sessions with diplomats and trade leaders from 30+ countries. Discover policy trends, investment opportunities, and strategies to enhance global supply chains.'),
            ('B2B Networking', 'Form strategic partnerships with international representatives & network with CXOs and other decision makers.'),
            ('Industry Delegations', 'Engage with foreign delegations in the auto, agri-food, and IT sectors to explore collaboration and innovation.'),
            ('Women Entrepreneurs', 'Participate in discussions with successful women entrepreneurs, addressing challenges and sharing inspiring stories.'),
            ('Cultural Networking Dinners', 'Experience a fusion of Indian and global cultures, over a networking dinner.'),
            ('Country Specific Sessions', 'Gain focused insights into specific international markets, their business environment, opportunities and pathways for Indian businesses.')],
        'stats': [('Participant Countries', 'Last edition: 19 countries', 'In this edition: 25+ countries'),
                  ('CXOs Participation', 'Last edition: 300+ companies', 'In this edition: 400+ companies')],
        'value_points': [
            'Gain prominent organization branding through personalized invitation letters sent to 108+ country representatives, including Consul Generals and Trade Commissioners.',
            'Positioning and branding of your company via targeted email and WhatsApp campaigns to a network of 9500+ member companies.',
            'Leverage MCCIA\'s extensive social media reach across platforms like Facebook, Twitter, LinkedIn, and Instagram, connecting with a target audience of over 135,000+.',
            'Receive a complimentary pavilion/booth at JW Marriott, providing a prime space to showcase your company\'s products and services.',
            'Benefit from strategic logo placement on backdrops, standees, photo booths, and billboards, ensuring widespread visibility.',
            'Feature your company with a full-page advertisement in MCCIA\'s monthly magazines, reaching a diverse readership.'],
        'carousel': ['img/pibs/c%d.jpg' % i for i in range(1, 10)],
        'videos': ['DmOTQ2PyuUg', 'JQW1TPAn9f0'],
        'tiers': [
            {'key': 'platinum', 'label': 'Platinum', 'tag': 'Esteemed Partners',
             'text': ['Become a platinum sponsor for this grand, 2-day conference focusing on international business.',
                      'As a platinum sponsor, you will gain top-notch visibility, an exclusive opportunity to showcase your brand, and get associated with this world-class event.',
                      'Do check out our promising offerings for the platinum sponsors.'],
             'contacts': gold + [{'name': 'Ms. Sandhya Acharya', 'role': 'Manager', 'email': 'sandhyaa@mcciapune.com', 'phone': '+91 9850784341'}]},
            {'key': 'gold', 'label': 'Gold', 'tag': 'Gold Sponsors',
             'text': ['Join hands with us to gain avenues to showcase your brand, get wide visibility, and be recognized as a patron for the grand 2-day conference focusing on international business.',
                      'Do check out our promising offerings for the gold sponsors.'],
             'contacts': gold}],
        'deliverables': [
            ('Speaker Slot 20 Mins.', 'yes', 'no'), ('Passes', '05', '03'), ('Pavilion', 'yes', 'yes'),
            ('Multicuisine (Networking lunch)', '2 Days', '2 Days'), ('Exclusive CXO dinner', 'yes', 'yes'),
            ('Cultural Evening', '5 Passes', '3 Passes'), ('B2B Meeting Slots', '5', '3'),
            ('Sampada Advertisement', 'Full Page', 'Half Page'),
            ('Partnership', '₹ 5 Lacs ($6000 / €5500)', '₹ 3 Lacs ($3500 / €3300)')],
        'contacts': [
            {'name': 'Mr Nikhil Jain', 'role': 'Director', 'email': 'nikhilj@mcciapune.com', 'phone': '+91 90211 95528'},
            {'name': 'Mrs Kirti Kendhe', 'role': 'Manager', 'email': 'Kirtik@mcciapune.com', 'phone': '+91 98900 35068'},
            {'name': 'Saahil V. Amritkar', 'role': 'Dy. Director', 'email': 'saahila@mcciapune.com', 'phone': '+91 98901 77324'}],
        'event': {
            'title': 'Pune International Business Summit 2027',
            'dates': 'Feb 16 to Feb 17', 'time': '9:00 AM to 6:00 PM', 'venue': 'JW Marriott, S. B. Road, Pune',
            'organizers': [
                {'name': 'Saahil Amritkar', 'phone': '9890177324', 'email': 'saahila@mcciapune.com'},
                {'name': 'Ms. Kirti Kendhe', 'phone': '9890035068/020-25709168', 'email': 'kirtik@mcciapune.com'}]},
        'brochure': '/media/past_events/files/PIBS-Brochure.pdf',
        'report': '/media/past_events/files/PIBS-Report-2026.pdf',
    })


# ---------------------------------------------------------------------------------------------
# Awards (/awards/...). Content and form definitions were read from the live pages and live in
# website/data/awards.json and website/data/award_forms.json.
# ---------------------------------------------------------------------------------------------
import json as _json
import re as _re
from pathlib import Path as _Path

_DATA = _Path(__file__).resolve().parent / 'data'


def _load(name):
    with open(_DATA / name, encoding='utf-8') as fh:
        return _json.load(fh)


AWARD_CLOSING = '15 December 2026'
AWARD_CONTACT = {
    'names': 'Mr. Satish Joshi & Mr. Mandar Marathe',
    'people': [('Mr. Satish Joshi', 'Associate Director, MCCIA'), ('Mr. Mandar Marathe', 'Manager, MCCIA')],
    'email': ['satishj@mcciapune.com', 'mandarm@mcciapune.com'],
    'tel': ['020 25709162', '020 25709167'], 'mobile': ['9881127658', '9881972139'],
}
AWARD_FAQS = [
    ('What are the MCCIA Annual Awards?', [
        'The MCCIA Annual Awards recognise businesses and entrepreneurs for significant contributions in innovation, entrepreneurship, sustainability, exports, CSR, defence production, women entrepreneurship, and agri, dairy, and food processing.',
        'The Awards bring together nine categories that reflect different areas of achievement across industry and enterprise.']),
    ('Why should I apply for an MCCIA Award?', [
        'An MCCIA Award is an opportunity to place your organisation, innovation or entrepreneurial journey on a recognised industry platform.',
        'It is also an opportunity to acknowledge the work of your team and be recognised alongside organisations contributing to the growth of industry and enterprise.']),
    ('Who can apply?', [
        'Eligibility depends on the category.',
        'Different Awards have different criteria. For example, the S. L. Kirloskar Export Excellence Award is open to MCCIA member manufacturer exporters. At the same time, the Dr. R. J. Rathi Award is open to small, medium and large manufacturing and service units. The Late Kiran Natu Udyojakta Puraskar is specifically for first-generation successful entrepreneurs.',
        'Please review the eligibility criteria for your chosen Award before applying.']),
    ('What are the nine MCCIA Award categories?', None),
    ('How do I know which Award is right for me?', [
        'Start with what your organisation has achieved, rather than trying to fit your business into a category.',
        'Review the nine Awards and choose the one that most closely reflects your area of contribution. Each Award page provides its specific focus and eligibility criteria.',
        'If your organisation works across multiple areas, review the relevant categories before deciding where your nomination fits best.']),
    ('How do I apply?', [
        'Visit the MCCIA Awards page and select the Award you wish to apply for.',
        'Review the eligibility criteria and application requirements, complete the nomination form and submit the required information and supporting material.',
        'The last date for submission is %s.' % AWARD_CLOSING]),
    ('What happens after I submit my nomination?', [
        'The selection process involves multiple stages.',
        'Applications are reviewed and shortlisted candidates may be asked to provide additional information and documents. Shortlisted candidates may then be invited for an interview and presentation.',
        'The Selection Committee may also seek further information or discussions and, where necessary, conduct an on site visit before the final selection.']),
    ('What information or documents do I need to submit?', [
        'The requirements vary by Award.',
        'Depending on the category, the initial application may require information about your organisation, product, process, business performance or initiative, along with relevant catalogues and photographs.',
        'Shortlisted applicants may subsequently be asked for additional documentation, sales literature, profiles, photographs or other information relevant to their nomination.',
        'Please refer to the individual Award page for the specific requirements.']),
    ('What is the deadline for nominations?', [
        'The last date for submitting nominations for the MCCIA Annual Awards is %s.' % AWARD_CLOSING,
        'Applicants are encouraged to complete their submissions before the deadline.']),
    ('Who can I contact if I have questions?', None),
]
AWARD_FAQ_CATEGORIES = [
    ('Innovation in Entrepreneurship', 'Late G. S. Parkhe Award'), ('Women Entrepreneurs', 'Late Ramabai Joshi Award'),
    ('Green Initiative in Maharashtra', 'Dr. R. J. Rathi Award'), ('Corporate Social Responsibility', 'B. G. Deshmukh IAS Award'),
    ('First Generation Successful Entrepreneur', 'Late Kiran Natu Udyojakta Puraskar'),
    ('MSME Defence Production', 'Brig. S B Ghorpade Award'),
    ('Agri based / Dairy / Food Processing Business Unit', 'Late Shri B. G. Chitale Award'),
    ('Outstanding Export Performance', 'S. L. Kirloskar Export Excellence Award'),
    ('Employee Engagement in Sustainability', 'MCCIA Award for Sustainability, instituted by KPIT Technologies Ltd.')]


def awards(request):
    """GET /awards/  - MCCIA Annual Awards landing page (modelled on the live page).

    Context: awards (9 cards: slug, title, category, since, one-line eligibility, image), areas (6),
    benefits (4), steps (6), faqs (question, paragraphs; two special answers are rendered in the
    template), faq_categories, contact, closing date. Static content from website/data/awards.json. 200 HTML.
    """
    return render(request, 'website/awards.html', {
        'awards': _load('awards.json'),
        'areas': ['Industry', 'Entrepreneurship', 'Innovation', 'Exports', 'Green Initiatives in Maharashtra',
                  'Corporate Social Responsibility'],
        'benefits': [
            ('Build visibility', "Bring your organisation's achievements before a wider industry ecosystem."),
            ('Strengthen credibility', 'Put forward the innovation, performance or impact your organisation has demonstrated.'),
            ('Showcase excellence', 'Present your products, processes and initiatives on an established industry platform.'),
            ('Share what works', 'Help other businesses learn from approaches that contribute to industry and society.')],
        'steps': [
            ('Application Submission', 'Submit the completed form along with product catalogues and photographs by %s.' % AWARD_CLOSING),
            ('Expert Jury Review', "MCCIA's expert jury reviews all submissions and shortlists the most deserving candidates."),
            ('Additional Documentation', 'Shortlisted applicants provide further details, sales literature, and bio-data.'),
            ('Interview & Presentation', 'Shortlisted candidates present their case before the Selection Committee.'),
            ('Further Evaluation', 'The Committee may seek additional information, documents, or discussions before finalising.'),
            ('Works / Factory Visit', 'Where necessary, the Selection Committee visits the workplace for an on-the-spot evaluation.')],
        'faqs': AWARD_FAQS, 'faq_categories': AWARD_FAQ_CATEGORIES,
        'contact': AWARD_CONTACT, 'closing': AWARD_CLOSING})


def award_page(request, slug):
    """GET /awards/<slug>/  - one award's page, or its nomination form when <slug> is a form slug.
    POST /awards/<form-slug>/  - submit a nomination (see award_form_submit). 404 for anything else."""
    items = _load('awards.json')
    for a in items:
        if a['slug'] == slug and request.method == 'GET':
            return render(request, 'website/award_detail.html', {'award': a, 'awards': items, 'closing': AWARD_CLOSING,
                                                                 'contact': AWARD_CONTACT})
    for a in items:
        if a['form_slug'] == slug:
            return award_form(request, a, items)
    from django.http import Http404
    raise Http404('No such award')


def award_form(request, award, items):
    """Nomination form for one award. The fields come from website/data/award_forms.json (read from the live form).

    GET  -> 200 HTML form.
    POST -> multipart form. Validates every required field, e-mail, 10-digit mobile, file type (pdf/doc/docx/xls/xlsx/
            jpg/png) and size (5 MB). Responses (JSON): 201 {"ok": true, "message"} ; 400 {"ok": false, "errors": {name: msg}}.
            The answers are stored in AwardNomination (admin).
    """
    form = _load('award_forms.json')[award['slug']]
    if request.method != 'POST':
        return render(request, 'website/award_form.html', {'award': award, 'form': form, 'awards': items,
                                                           'closing': AWARD_CLOSING, 'contact': AWARD_CONTACT})
    from django.core.files.storage import default_storage
    from django.core.files.base import ContentFile
    errors, data, saved = {}, {}, []
    allowed = {'pdf', 'doc', 'docx', 'xls', 'xlsx', 'jpg', 'jpeg', 'png'}
    for sec in form['sections']:
        for f in sec['fields']:
            n, label = f['name'], f['label'] or f['name']
            if f['type'] == 'file':
                up = request.FILES.get(n)
                if up:
                    ext = up.name.rsplit('.', 1)[-1].lower() if '.' in up.name else ''
                    if ext not in allowed:
                        errors[n] = 'Upload a PDF, Word, Excel, JPG or PNG file.'
                    elif up.size > 5 * 1024 * 1024:
                        errors[n] = 'The file must be 5 MB or smaller.'
                    else:
                        data[n] = up.name; saved.append((n, up))
                elif f.get('required'):
                    errors[n] = 'Attach a file.'
                continue
            if f['type'] == 'checkbox':
                vals = [v.strip() for v in request.POST.getlist(n) if v.strip()]
                if f.get('required') and not vals:
                    errors[n] = 'Select at least one option.'
                data[n] = vals; continue
            val = request.POST.get(n, '').strip()
            if f.get('required') and not val:
                errors[n] = 'This field is required.'; continue
            if not val:
                data[n] = ''; continue
            if f['type'] == 'select' and val not in [o[0] for o in f.get('options', [])]:
                errors[n] = 'Choose an option from the list.'
            elif f['type'] == 'radio' and val not in [c['value'] for c in f.get('choices', [])]:
                errors[n] = 'Choose an option.'
            elif n == 'email' or f['type'] == 'email':
                try:
                    validate_email(val)
                except ValidationError:
                    errors[n] = 'Enter a valid email address.'
            elif f.get('pattern') and f['type'] in ('text', 'tel'):
                pat = f['pattern']
                if 'fax' in n.lower():
                    pat = r'\+?[0-9 ]{6,}'
                elif pat.startswith('/') or '*[' in pat:
                    pat = None   # the live patterns for these are JavaScript-style and not valid here
                if pat:
                    try:
                        if not _re.fullmatch(pat.replace('\\d', '[0-9]'), val.upper() if f.get('upper') else val):
                            errors[n] = 'Check the format of this field.'
                    except _re.error:
                        pass
            data[n] = val.upper() if f.get('upper') else val
    if errors:
        return JsonResponse({'ok': False, 'errors': errors}, status=400)
    applicant = data.get('company_name') or data.get('bg_award_company_name') or data.get('concerned_person_name') or ''
    rec = AwardNomination.objects.create(
        award_slug=award['slug'], award_title=award['title'], applicant=applicant,
        email=data.get('email', ''), phone=data.get('telephone_no') or data.get('bg_award_telephone_no') or '', data=data)
    paths = []
    for n, up in saved:
        paths.append(default_storage.save('awards/nominations/%d-%s' % (rec.id, up.name), ContentFile(up.read())))
    if paths:
        rec.files = paths; rec.save(update_fields=['files'])
    return JsonResponse({'ok': True, 'message': 'Thank you. Your nomination has been received. The Awards Desk will contact you.'}, status=201)


# ---------------------------------------------------------------------------------------------
# Expos (Initiatives > Expo). Content copied from the live pages' HTML.
# ---------------------------------------------------------------------------------------------
_EXPO_COMMON = {
    'tariff_note': '(Amount is in Rupees | + 18% GST applicable to all)',
    'pdfs': [('Stall Dimensions & Entitlements', '/media/expo/stall_entitlements.pdf'),
             ('Instructions for Stall Holders and Stall Dimensions', '/media/expo/instructions.pdf')],
}

PUNE_EXPO = dict(_EXPO_COMMON, **{
    'key': 'pune', 'title': 'Pune Expo 2026', 'theme': 'pune',
    'hero_images': [('img/expo/pune/engineering_innovation.png', 'Engineering Innovation Exhibition'),
                    ('img/expo/pune/15-edition.png', '15th Edition'),
                    ('img/expo/pune/pune_expo_2026.png', 'Pune Expo 2026'),
                    ('img/expo/pune/mah.png', "Maharashtra's Premier B2B Exhibition")],
    'dates': '22nd to 24th December 2026',
    'venue': 'Auto Cluster Premises, Chinchwad, Pune - 19 MAHARASHTRA',
    'visitor_reg': True,
    'partner_groups': [('Sponsors', ['img/expo/pune/sbi_logo.png', 'img/expo/pune/neuton_auto.png', 'img/expo/pune/sidbi_logo.png']),
                       ('Eco-system Partners', ['img/expo/pune/mecf_logo.png', 'img/expo/pune/auto_cluster_logo.png'])],
    'focus': 'An Exhibition FOCUSED on Engineering Technology SECTOR',
    'zones': ['Manufacturing', 'IOT/IT/ITES', 'Solar Energy and Sustainability', 'Defense & Emerging Technologies',
              'Industrial Service Sector', 'Startup', 'Electrical, Electronics and Automation'],
    'intro': [
        'PUNE EXPO 2026 is more than an exhibition - it will be an experience that showcases significant advancements in engineering technology sector, new materials, and digital technologies, process industry, machinery, Machine tools, all of which are presented to buyers from every industry sector.',
        'The leading Industrial Exhibition in Maharashtra, Pune Expo 2026, is the most sought-after event for the manufacturing industry to visit, making informed decisions for business growth. The exhibition will enable you to lead conversations and forge lasting alliances.'],
    'why_title': 'Why Pune Expo?',
    'why': [
        'MCCIA has been organising Pune Expo, a series of business exhibitions since 2002 with a view to provide a platform for brand building and for cross sectorial interaction. The main objective of the event is to provide a unique single platform for Exchange of Information, Trade & Business and focus on a cross sector and process oriented approach, to bring together all aspects of advanced manufacturing technology and defence equipment & up gradation of technologies in the service segments to showcase under one roof.',
        'Pune is an important center for manufacturing, IT/ITES, education, R & D among other segments of the economy. It is among the top five exporting districts in the country and ranked # 1 in Engineering Exports. It is also a prominent destination for domestic foreign direct investments. It is recognised as the highest in UDYAM Registrations under Ministry of MSME Govt. of India.',
        'Indian companies are very innovative and come out with many products, technologies and solutions. Many of the companies from Pune and other parts of India have demonstrated enough resilience and made their mark in domestic and International Markets.',
        'The growth of Industries in Pune and surrounding areas has resulted in increased demand for world class B-2-B products and services over the years. The geopolitical and other developments in the recent years have brought some interesting prospects for the Indian Manufacturing and services sectors.',
        'In view of these factors, MCCIA has decided to organise Premier Business Exhibition - Pune Expo 2026',
        'Pune Expo is a leading brand in Maharashtra to showcase the potentials of Industries in Maharashtra region.'],
    'sectors_title': 'Leverage Business Opportunities at the Premier Industrial Expo in PUNE',
    'sectors': [
        ('Electrical & Electronics', 'img/expo/pune/eande.png', ['Motors & Transformers', 'Solar Equipment', 'Industrial Automation', 'Testing & Measuring Technology', 'LED & Lighting']),
        ('Banking & Service Industry', 'img/expo/pune/bsi.png', ['Finance & Insurance', 'Travel Tourism', 'Industrial Educational Institutes', 'Technical Consultancy', 'Fire Control Systems']),
        ('Defence', 'img/expo/pune/def.png', ['Defence Equipment', 'Armament', 'Ammunition', 'Drone Technology', 'CCTV']),
        ('IT & IoT', 'img/expo/pune/itiot.png', ['SCADA & Software', 'IoT & Data Centres', 'Power Solutions', 'E-commerce Solutions']),
        ('Automobile', 'img/expo/pune/automobile.png', ['Auto Components', 'Ancillary & SPM', 'AI & Robotics', 'Sustainable Manufacturing']),
        ('Engineering & Machine Tools', 'img/expo/pune/emt.png', ['Welding, Cutting & CNC', 'Gear & Gearboxes', 'Hydraulics & Pneumatics', 'Casting & Forging'])],
    'visitors_head': 'From Manufacturing Industries, Service Industries & Defense Segment',
    'visitors': ["CEO's, Engineers, Technocrats & Scientists", 'Marketing Heads, Professionals & Consultants',
                 "Senior Officers from Armed forces, DRDO, DGQA, DPSU's and Private Defence Manufacturers",
                 'Policy Makers, Diplomats, & commercial corporations', "Proprietors & Partners from MSME's",
                 'Decision Makers & Techno commercial personnel from Projects, Purchase, Production and maintenance department from Private & Public Sectors',
                 "Directors, CFO's", 'Industrial Associations across Maharashtra'],
    'opp_title': 'Pune Expo 2026 is golden opportunity to witness',
    'opp_big': '250+ Exhibitors & Quality business visitors',
    'opps': ['Meeting ground of buyers sellers', 'Networking with customers & reach out new customers',
             'Discover cutting edge technology, Products and Solutions', 'A Launch Pad for Innovative Product and Services',
             'Live demonstrations by Industry', 'Opportunities to enter the Defence Supply chain',
             "A Gateway to reach leading OEM's - Anchor Vendor Development Program", 'Industry Specific Zones'],
    'future': 'Future of Manufacturing at Maharashtra\'s Premier B2B Exhibition',
    'tariff': [('6, 9, 12 Sq. Mtrs.', 'Micro ,Small & Medium Scale Companies', '8000/-', '10,000/-', ''),
               ('6, 9, 12, 18, 25 Sq. Mtrs.', 'Large Scale Companies', '10,500/-', '13,125/-', ''),
               ('6 Sq. Mtrs.', 'Women Entrepreneurs - Only 12 Stalls (Quota Full)', '25,000/- per stall', '31,250/- per stall', 'full'),
               ('6 Sq. Mtrs.', 'Start-Ups - Only 12 Stalls (Quota Full)', '25,000/- per stall', '31,250/- per stall', 'full')],
    'tagline': "Display of Capabilities of today's Innovations which will shape needs of tomorrow.",
    'closing': 'Be a Part of this Exclusive Business Exhibition!!',
    'testimonials': [
        ('Mr. Vilas Deogirikar', 'Director, Coppercloud IoT Tech', 'This is our fourth year at the MCCIA Pune Expo. Every year we try and introduce something new & this year we have introduced digital twin & for that we have done more than 140 demonstrations and we received really good feedback from Industry and we got lot of good traction and interest from manufacturing community for this also. It has been a great platform to connect with potential customers as well as partners and we are very thankful to MCCIA for giving us such a great platform and offering all the support that we need.'),
        ('Mr. Sagar Paranjape', 'Marketing Engineer - Brushless Motors India Pvt. Ltd', "This expo is bigger than Pune itself because people have come here from Solapur, Nashik, Nagpur, Mumbai, basically from everywhere. The range of products and services here is so diverse, whether you talk about AI, sustainability, motors, or energy saving, all kinds of industries have come together. That's why the footfall is great. The customers coming to our stall and to others as well are of such good quality that the conversations are really meaningful."),
        ('Mr. Abdul Khadar', 'CEO, Data Labs India', "Thank you to MCCIA for inviting us to participate. It has been an incredible experience. First of all I like the way the show is organized. It's fantastic way to manage the whole organization. So thank you for that. Secondly the entire show is organized in such a way that it is has a very nice balance of the stalls, of the events, of the facilities you have created and the way we have experienced the visitors and other delegates is fantastic. So I thought it's a true value for us to participate and we would like to continue participating in the events."),
        ('Mr. Atul Sali', 'Sales Director & CEO, Orange Oranges Technologies', 'We are a Canadian-based company. We have a back office in Belgaum, Karnataka. And we are here at Pune Expo organized by MCCIA. An excellent organization. Thank you very much for helping us be here. We are here to help small businesses MSME export to Canada and we are here to enable their export services across the country. And thank you once again to Mangesh and the MCCIA team for making it a success.'),
        ('Ms. Arathi K Parigi', 'Managing Director, Neuton Auto Private Limited', 'We are at the 14th edition of the Pune Expo 2025, organized by MCCIA. We are Neuton Auto and proud to showcase our electric bus models here. We have received great interest from industry folks, with amazing experts and enthusiasts around. We are happy to be based in Pune, and we believe we are bringing a superior ride product an electric bus made in India for the world. So here we are, looking forward to the next exhibitions and to taking part in them. About the footfall event we had a lot of fun and people from the industry who visited us were really curious about what we bring to the table. We are also involved in vendor development discussions, and our team has been having lots of conversations with the industry about how we can contribute together.'),
        ('Mr. Ajay Lokhande', 'Managing Director, Aim MouldPlast Pvt. Ltd', 'This is our second time participating in the MCCIA Pune Expo and we are really happy to be part of it. Every time Pune Expo is emerged new version, doing better from last time. We feel that small businesses often can\'t afford separate overhead costs for marketing and other things, so expos like this bring us in front of some really good customers.'),
        ('Mr. Vinayak Renake', 'Director, Sansui Process Systems', 'Participating in the Pune Expo 2025 was a great experience. The quality and variety of visitors were genuinely impressive, and we had the opportunity to interact with many relevant and interested people. The innovation showcased, especially through initiatives like the vendor meet, made the event even more valuable for businesses like ours. This new version of the expo stood out because of its excellent ambience and the presence of high-quality participants. Overall, it was a well-organized platform that truly supports brands and businesses. We look forward to being a part of it again and believe the expo has great potential to expand and scale up even further in the future.'),
        ('Mr. Manish Sorathiya', 'AGM Marketing, Rayzon Green Pvt.Ltd', 'We are from Rayzon Green, one of the largest solar manufacturers and solar project execution companies. Our base is in Gujarat, but now we are expanding into Maharashtra. We had been looking for a specific platform in Maharashtra for a long time where we could get customer reach. This is our first time participating, and we have received a really good response here. On average, we got the kind of reach we wanted. We are getting it and definitely we will be participating here next year as well. Lots and lots of best wishes from our side to MCCIA.')],
    'contacts_title': 'For Sponsorship and Participation, Please Contact',
    'contacts': [
        {'name': 'Advika', 'role': '', 'phone': '72638 80616', 'email': 'advikam@mcciapune.com'},
        {'name': 'Abhishek', 'role': '', 'phone': '86003 44269', 'email': 'abhisheka@mcciapune.com'},
        {'name': 'Mangesh Kulkarni', 'role': 'Deputy Director - MCCIA', 'phone': '98221 85995, 020 25709200', 'email': 'mangeshk@mcciapune.com'}],
})

DEFENCE_EXPO = dict(_EXPO_COMMON, **{
    'key': 'defence', 'title': 'MCCIA Defence, Aerospace & Space Expo 2026', 'theme': 'defence',
    'hero_images': [('img/expo/defence/defence_expo_logo.png', 'MCCIA Defence, Aerospace and Space Expo 2026'),
                    ('img/expo/defence/circular_logo_final.png', 'Defence, aerospace and space'),
                    ('img/expo/defence/pune_deftech.png', 'Pune DefTech'),
                    ('img/expo/defence/mccia_connecting_industry_banner_transparent.png', 'MCCIA connecting industry, innovation and armed forces')],
    'dates': '3rd to 5th December 2026',
    'venue': 'Auto Cluster Exhibition Centre, Chinchwad, Pune - 19 MAHARASHTRA',
    'visitor_reg': True,
    'partner_groups': [('Gold Sponsor', ['img/expo/defence/valmiki_logo.png', 'img/expo/defence/amphenol_interconnect_logo_transparent.png']),
                       ('Supporting Organization', ['img/expo/defence/ips_logo.png', 'img/expo/pune/mecf_logo.png', 'img/expo/pune/auto_cluster_logo.png'])],
    'focus': 'An Exhibition FOCUSED on Defence, Aerospace & Space INNOVATION',
    'zones': ['Drone’s UAV/UGV Technology Zone', 'Academy and Associations', 'Defence Startup Zone', 'Women Entrepreneurs',
              'OEM’s & PSUs in Defence Manufacturing Zone', 'Advanced Technologies'],
    'intro': [
        'MCCIA Defence, Aerospace & Space Expo 2026 (MDAS 2026) is more than an exhibition — it is a strategic platform bringing together the complete Defence, Aerospace & Space ecosystem under one roof.',
        'MDAS 2026 will showcase the capabilities of Indian defence manufacturers, technology developers and innovators, while creating opportunities for meaningful interaction between industry, the Armed Forces, DRDO, DPSUs, defence establishments, OEMs, academia and policymakers.'],
    'why_title': 'Why Defence Expo?',
    'why': [
        "Pune has emerged as one of India's most significant centres for defence manufacturing, engineering excellence, advanced materials, electronics, precision manufacturing, mobility technologies and innovation.",
        'The region hosts a vibrant ecosystem comprising MSMEs, large industries, defence laboratories, educational institutions, start-ups and technology developers capable of contributing across the defence value chain.',
        'It has the right ecosystem for the presence of premier Defence Establishments and R&D Institutions.',
        'MCCIA is one of the oldest regional Chamber of Commerce in this part of Maharashtra. With a rich legacy of ninety-two years.',
        'MCCIA has done tremendous efforts to promote defence indegenisation, encourage cooperation Industry-Defence Establishments-Defence R&D Institutions and sensitising MSMEs about the opportunities to be part of the defence value chain.',
        'MCCIA set up a Special Defence Committee in May 1999 to provide a platform for interactions between the Armed Forces, DRDO, DGQA, Ordnance, Factories, Defence Public Sector Units, and the Industry to synergise their strengths and capabilities.'],
    'sectors_title': 'Explore New Horizons in Defence, Aerospace & Space at the Premier Defence Expo in PUNE',
    'sector_list_title': 'Prominent Sectors on Display:',
    'sector_list': ['Defence manufacturing MSMEs', 'Large Defence companies and OEMs', 'Defence Public Sector Undertakings(DPSUs)',
                    'Defence Establishments', 'Electronics and semiconductor Companies', 'Advanced materials and polymer manufacturers',
                    'Start- ups and innovators', 'Academic and research institutions'],
    'visitors_head': 'From Defence Manufacturers, Aerospace & Space Companies, Technology Developers & Industry Leaders',
    'visitors': ['Senior officials from the Ministry of Defence', 'Representatives from the Indian Army, Navy and Air Force',
                 'DRDO scientists and laboratories', 'Defence PSUs', 'Defence manufacturing MSMEs', 'Aerospace companies',
                 'Drone technology companies', 'Indian and international OEMs', 'Academic institutions', 'Investors and industry associations'],
    'opp_title': "MCCIA Defence, Aerospace & Space Expo 2026 (MDAS 2026) is envisioned as one of the flagship national events dedicated to strengthening India's defence manufacturing ecosystem through technology, collaboration and business networking",
    'opps_img': [('img/expo/defence/showcase.png', 'Showcase the capabilities of Indian defence manufacturers, technology developers and innovators'),
                 ('img/expo/defence/promote.png', 'Promote collaboration between industry, the Armed Forces, DRDO, DPSUs, academia and policy makers'),
                 ('img/expo/defence/create.png', 'Create business opportunities for MSMEs by facilitating direct interactions with defence buyers and OEMs'),
                 ('img/expo/defence/highlight.png', 'Highlight emerging technologies and innovations relevant to defence and aerospace'),
                 ('img/expo/defence/encourage.png', 'Encourage technology transfer, localisation and supply chain development.'),
                 ('img/expo/defence/position.png', 'Position Pune as a leading hub for defence manufacturing and innovation.')],
    'future': "Be a Part of Maharashtra's Premier Defence Exhibition",
    'tariff': [('6, 9, 18, 24, 36 Sq. Mtrs.', 'Large,Micro ,Small & Medium Scale Companies', '6,600/-', '7,800/-', ''),
               ('6, 9, 18, 24, 36 Sq. Mtrs.', 'Women Entrepreneurs - Only 20 Stalls', '20,000/- per stall', '25,000/- per stall', ''),
               ('6, 9, 18, 24, 36 Sq. Mtrs.', 'Start-Ups - Only 20 Stalls', '20,000/- per stall', '25,000/- per stall', '')],
    'tagline': 'Biggest Gateway to Defence Supply Chain',
    'closing': 'Get your Space reserved at biggest Gateway in Defence Supply Chain',
    'testimonials': [],
    'contacts_title': 'For Sponsorship and Participation, Please Contact',
    'contacts': [
        {'name': 'Mangesh Kulkarni', 'role': 'Deputy Director - MCCIA', 'phone': '98221 85995, 020 25709200', 'email': 'mangeshk@mcciapune.com'},
        {'name': 'Prashant Jogalekar', 'role': 'Director, MCCIA (For Defence Pavilion)', 'phone': '9822425268', 'email': ''}],
})


def pune_expo(request):
    """GET /stallbookings/pune-expo-page/  - Initiatives > Expo > Pune Expo 2026 (copied from the live page).

    Static context `expo` (see PUNE_EXPO): hero, partners, zones, why, sectors (6 cards), visitor profile,
    opportunities, tariff table, stall-holder PDFs (local copies in media/expo/), testimonials (8), contacts.
    "Book a stall" has no booking form here, so it jumps to the contact block; "Visitor Registrations" opens Events. 200 HTML.
    """
    return render(request, 'website/expo.html', {'expo': PUNE_EXPO})


def defence_expo(request):
    """GET /stallbookings/defence-expo-page/  - Initiatives > Expo > Defence Expo 2026 (MDAS 2026).

    Same template as the Pune Expo with the defence content (DEFENCE_EXPO): hero, sponsors, zones, why,
    sector list, visitor profile, six objectives, tariff, PDFs, contacts. 200 HTML.
    """
    return render(request, 'website/expo.html', {'expo': DEFENCE_EXPO})


def ppcr(request):
    """GET /initiatives/ppcr/  - Initiatives > PPCR (Pune Platform for Covid-19 Response), copied from the live page.

    Static context: slides (16 presentation pages, local copies), presentation (local PDF), mission text.
    "Donate Now" for Maharashtra goes to GiveIndia; the district donation page (/initiatives/ppcr-dist/) is not built
    here, so that button points to the live site. 200 HTML.
    """
    return render(request, 'website/ppcr.html', {
        'slides': ['img/ppcr/slide-%02d.jpg' % i for i in range(1, 17)],
        'presentation': '/media/ppcr/Presentation_on_PPCR.pdf'})


def gcc(request):
    """GET /initiatives/gcc/  - Initiatives > GCC (Pune GCC Summit 2027), copied from the live page.

    Static context: conversations (5), takeaways (4), why (4 MCCIA offers), report (PDF on mcciapune.com, linked as given).
    Register Now has no target on the live page, so it opens the Events page. 200 HTML.
    """
    return render(request, 'website/gcc.html', {
        'conversations': [
            ('AI-First GCCs', 'Moving from experiments to enterprise-scale, responsible AI, including agentic AI, GenAI governance and the redesign of work itself.'),
            ('Talent That Builds the Future', 'Skilling, reskilling and leadership pipelines. Campus-to-career models, deep-tech hiring, women in leadership and retention in a competitive market.'),
            ('From Services to Ownership', 'How GCCs take on global product mandates, P&L responsibility and Centre-of-Excellence status, and what leadership looks like when HQ and India are true partners.'),
            ('Ecosystem Power', "Connecting GCCs with Pune's manufacturers, startups, MSMEs, academia and R&D institutions to create value beyond any single company's walls."),
            ('Policy, Place and Possibility', 'What state and central policy, infrastructure, tier-2 expansion and regulation mean for the next wave of GCCs, in Pune and beyond.')],
        'takeaways': ['Practical playbooks and peer-tested best practices, not just keynotes',
                      'Candid, closed-door-style leadership dialogues',
                      'Structured networking, including GCC-to-startup and GCC-to-academia connections',
                      'A shared Pune GCC agenda: priorities and a point of view to carry to policymakers and global boards'],
        'why': [('Convening power', 'One platform where GCC leaders, policymakers, academia and industry meet.'),
                ('Local intelligence', "Deep roots in Pune's industrial and talent landscape."),
                ('Policy Advocacy', 'A trusted channel to state and central government on issues that matter to GCCs.'),
                ('Continuity', 'Engagement beyond a single event, through forums, networks, research and capability-building through the year.')],
        'report': 'https://www.mcciapune.com/media/Publication/Publication_File/MCCIA_Pune_GCC_Report_FINAL_FOR_PRINT.pdf'})


def fellowship(request):
    """GET /initiatives/fellowship/  - Initiatives > Fellowship Program (MCCIA Youth Fellowship).

    The live page is /initiatives/careers/. Content: the fellowship poster (image), title, "About Fellowship" PDF
    (local copy in media/fellowship/), the Google Form application link, and the query e-mail. The poster text
    (2024-25 edition) is part of the image, so it is repeated in the image's alt text. 200 HTML.
    """
    return render(request, 'website/fellowship.html', {
        'poster_alt': 'Join our team. MCCIA Youth Fellowship 2024-25. MCCIA youth fellowship aspires to inspire young minds. '
                      'This year about 5 young candidates will join to become industry ready, and the year-long activity is all about '
                      'grooming and honing the skillsets of fellows and giving them exposure to multiple industries. Open positions: '
                      'Data Management, Economic Research Unit, Social Media / Content Writing, Entrepreneurship development, '
                      'Sustainability Desk. Who can apply: professionals with 0 to 2 years of work experience.',
        'about_pdf': '/media/fellowship/About-Fellowship.pdf',
        'apply_url': 'https://forms.gle/GnpiMiyeG4bE2V2C6',
        'query_email': 'eru@mcciapune.com'})


def pune_afc(request):
    """GET /initiatives/puneafc/  - Initiatives > Pune AFC (Pune Alternate Fuel Conclave 2022), copied from the live page.

    Static context: context paragraphs, about + objectives, three agenda parts (exhibition, EV rally, conference) each
    with text, date / time / venue rows and (rally, conference) a registration link, conference topics, three contacts.
    The live registration links point to event pages that do not exist here, so they open the Events page. 200 HTML.
    """
    return render(request, 'website/pune_afc.html', {
        'context': [
            "India\u2019s thrust towards clean mobility partly stems from its overall environmental commitments under the Paris climate agreement to reduce greenhouse gases, transition quickly to clean energy, and contribute to the mitigation of the impacts of climate change. A substantial contribution to these goals is expected to come from the reduction of vehicular emissions through cleaner mobility solutions. Additionally, alternately fuelled mobility such as electric vehicles (EVs), hydrogen fuel cell vehicles, and biofuels presents economic and social benefits such as substantially lower fuel import costs. This has created an element of inevitability to the transition from conventional fossil fuel-based transportation to alternate fuels in India.",
            "Maharashtra state aims to achieve net-zero at the earliest and recognises the importance of transition to clean transport to achieve this target. Over the last few years, the Government of Maharashtra has laid emphasis on the promotion of next generation industrial segments in the state to support this transition. In 2021, the Government launched a new Electric Vehicle (EV) Policy and has also committed to promote other segments of clean mobility such as biofuels and hydrogen fuel cells. As a prominent automotive manufacturing destination in the country as well as a significant consumer cluster, these commitments are positioning Maharashtra as a leading destination in alternate fuels in India."],
        'about': 'The Pune Alternate Fuel Conclave (AFC), an initiative of the Government of Maharashtra, is being organised by Maharashtra Industrial Development Corporation (MIDC) and Maharashtra Pollution Control Board (MPCB), in association with Maratha Chamber of Commerce, Industries and Agriculture (MCCIA) from 2nd to 5th April 2022, in Pune.',
        'objectives': ['To attract investment in alternate fuels & clean mobility in Maharashtra by positioning the state as a domain leader',
                       'To provide a platform for dialogue between key stakeholders on clean mobility technologies',
                       'To create an awareness among the masses about clean mobility initiatives across the globe',
                       'To help design and conceptualise a pathway for promoting clean mobility solutions'],
        'parts': [
            {'title': 'Alternate Fuel Exhibition', 'text': [
                "Pune AFC 2022 will host India\u2019s largest vehicle exhibition exclusively focused on alternate fuel technologies, conducted across the four days of the Conclave. Two-wheelers, three-wheelers, cars, goods vehicles, and buses from leading manufacturers like Tata Motors, Piaggio, Skoda, Volkswagen, KPIT, etc. powered by electricity, hydrogen fuel, and biofuels will be on display. Companies are also expected to launch new products on the auspicious occasion of Gudi Padwa.",
                "The exhibition will be free for anyone to attend. Pune\u2019s Regional Transport Office (RTO) will also be present at the Exhibition to facilitate purchase and easy registration of new vehicles by the citizens. Pune EV Cell will also be present at the Exhibition to act as a knowledge hub for the citizens and to spread awareness about electric vehicles and various government policies. Banks booths will be available to facilitate financing options to support the vehicle consumers at the venue. There are no charges for visiting the exhibition."],
             'rows': [('Date', '2nd to 5th April, 2022'), ('Time', '11 AM to 6 PM'), ('Venue', 'Sinchan Nagar Ground, Agriculture College, Pune')], 'reg': ''},
            {'title': 'EV Rally', 'text': [
                "The conclave will also see India\u2019s largest EV rally, covering several iconic locations in Pune. Commencing at 8 AM on 3rd April 2022, the vehicles in the rally will cover a distance of 30 kms and feature EV enthusiasts and owners showcasing their vehicles. The EV charging infrastructure players will be setting up charging stations at several locations on the track to provide a demo for the vehicle charging during the rally. There shall be a provision for citizens to be able to follow the rally using a map published in advance of the event. There are no charges for participating in the rally, however prior registration is required."],
             'rows': [('Date', '3rd April, 2022'), ('Time', '8 AM'), ('Start and End Point', 'Sinchan Nagar Ground, Agriculture College, Pune')], 'reg': 'Registration for EV Rally'},
            {'title': 'Alternate Fuel Conference', 'text': [
                'The Alternate Fuel Conference will be organised on 4th and 5th April as the thought leadership segment of the AFC. In addition to an introductory and valedictory session, the Conference will feature panel discussions and fireside chats on key new-mobility topics. Speakers for the event will include Cabinet Ministers, Senior Government officials, Investors, Bankers, Industry Leaders, Start-ups and Civil Society. Over 15 Municipal Commissioners and Consul Generals from more than 10 countries would also be participating in the conference.'],
             'rows': [('Date', '4th and 5th April, 2022'), ('Time', '10 AM to 5 PM'), ('Venue', 'JW Marriott Hotel, Pune')], 'reg': 'Registration for Conference',
             'topics_title': 'The topics for the panel discussions and fire-side chats are as follows \u2013',
             'topics': ['The Future of Indian Mobility', 'Zero-Emission Commercial Fleets and Public Transport', 'Enabling Investment in Future Mobility',
                        'Enhancing EV Production in India', 'Financing India\u2019s E-mobility Transition',
                        'Building Infrastructure and Fuelling Growth with Clean Energy for EVs']}],
        'contacts': [
            ('For any queries regarding the exhibition, please contact', 'Mr Sudhanwa Kopardekar', 'sudhanwak@mcciapune.com', '+91 9960822251'),
            ('For any queries regarding the rally, please contact', 'Ms Geeta Hosmane', 'geetah@mcciapune.com', '+91 9881098445'),
            ('For any queries regarding the conference, please contact', 'Mr Prashant Joglekar', 'prashantj@mcciapune.com', '+91 9822425268')]})


def mccia_blog(request):
    """GET /publications/mccia-blog/  - Media > MCCIA Blog (copied from the live page).

    Context: posts - 32 posts (title, tags, date, url) from website/data/blog_posts.json, newest first as on the live
    page. Every card opens the post on Medium, mcciapunesampada.com or the handbook PDF in a new tab. 200 HTML.
    """
    return render(request, 'website/mccia_blog.html', {'posts': _load('blog_posts.json')})


def sampada(request):
    """GET /publications/publication-sampada/  - Media > Sampada (monthly magazine covers, copied from the live page).

    Context: issues - 65 issues (label e.g. "Oct 2026", url, cover image file) from website/data/sampada.json, newest first.
    Each cover opens the issue on mcciapunesampada.com (a few older ones open a PDF on mcciapune.com) in a new tab. 200 HTML.
    """
    return render(request, 'website/sampada.html', {'issues': _load('sampada.json')})


def annual_report(request):
    """GET /publications/publication-annual-report/  - Media > Annual Report (copied from the live page).

    Context: reports - 7 annual reports (label, PDF url on mcciapune.com, cover image) from website/data/annual_reports.json,
    oldest first as on the live page. The live page shows only the covers; the labels (86th to 92nd, with the years) are read from the covers. The
    PDFs are 10-57 MB, so they open from mcciapune.com instead of being copied here. 200 HTML.
    """
    return render(request, 'website/annual_report.html', {'reports': _load('annual_reports.json')})


def publications(request):
    """GET /publications/other-publication-landing/  - Media > Publications (copied from the live page).

    Context: items - 37 publications (label, PDF url on mcciapune.com, cover image) from website/data/publications.json,
    newest first as on the live page. The live page shows only the covers; the titles are made from the PDF file names, so
    check them against the covers. The PDFs open from mcciapune.com in a new tab. 200 HTML.
    """
    return render(request, 'website/publications.html', {'items': _load('publications.json')})


def government_updates(request):
    """GET /mcciamedia/government-updates/  - Media > Government Updates (copied from the live page).

    Context: sections - "State Government (Maharashtra) Updates" (56 rows) and "Central Government Updates" (28 rows),
    each row = date, title, link (a Google Drive file), newest first, from website/data/government_updates.json.
    Links open in a new tab. 200 HTML.
    """
    return render(request, 'website/government_updates.html', {'sections': _load('government_updates.json')})


def digital_directory(request):
    """GET /initiatives/digital-directory-landing-page/  - Initiatives > Digital Directory (copied from the live page).

    Static context: directories - 2 cards (Energy Auditing Firm, IT Directory) with a local cover image and a link to
    the live directory search (the search pages are not built here). 200 HTML.
    """
    live = 'https://www.mcciapune.com/initiatives/review-system-landing-page/'
    return render(request, 'website/digital_directory.html', {'directories': [
        {'tag': 'Energy Auditing Firm', 'title': 'MCCIA Energy Auditors Directory', 'image': 'img/dd/energy.jpg', 'url': live + 'Energy%20Auditing%20Firm'},
        {'tag': 'IT Directory', 'title': 'IT Directory', 'image': 'img/dd/it.jpg', 'url': live + 'IT%20Services'}]})


_HALL_OFFICE = {'S.B. Road': 'sb-road', 'Tilak Road': 'tilak-road', 'Bhosari': 'bhosari', 'Hadapsar': 'hadapsar', 'Ahilyanagar': 'ahmednagar'}


def _halls():
    return _load('halls.json')


def hall_landing(request):
    """GET /hallbookings/hall-landing-page/  - Services > Book a Hall (listing, copied from the live page).

    Context: halls - 25 halls (id, loc, type, image, capacity, name, location, included, paid, member/non_member
    rates [2h, 4h, 8h, extra], contact) from website/data/halls.json; locations. Filtering by location and room type
    runs in the browser (static/js/halls.js); ?hall_type=lounge|studio redirects to those booking pages; ?location_id=1|2|3|4|6 and ?seating_style_id=0|1|2|3 (same as the live site) preselect the filters. "Book" opens the hall page. 200 HTML.
    """
    ht = request.GET.get('hall_type', '')   # the live site's menu links: ?hall_type=lounge / studio
    if ht in ('lounge', 'studio'):
        return redirect('website:%s_booking' % ht)
    icon = {'Podium': 'Podium', 'Projector': 'Projector', 'WiFi': 'wifi', 'PA-System': 'PA-System', 'AC': 'Air-Con',
            'WhiteBoard': 'White-Board', 'LAN': 'lan', 'Audio Conf.': 'Audio-Con', 'Video Conf.': 'Video-Con'}
    halls = []
    for h in _halls():
        h = dict(h)
        for key in ('included', 'paid'):
            h[key] = [{'name': f, 'icon': icon.get(f, '')} for f in h.get(key, [])]
        halls.append(h)
    locations = ['S.B. Road', 'Tilak Road', 'Bhosari', 'Hadapsar', 'Ahilyanagar']
    types = ['Theatre', 'Class Room', 'Board Room']
    loc_ids = {'1': 'S.B. Road', '2': 'Tilak Road', '3': 'Bhosari', '4': 'Hadapsar', '6': 'Ahilyanagar'}   # same ids as the live site
    sel_loc = loc_ids.get(request.GET.get('location_id', '1'), 'S.B. Road')
    seat = request.GET.get('seating_style_id', '0')
    sel_type = types[int(seat) - 1] if seat in ('1', '2', '3') else ''
    return render(request, 'website/hall_landing.html', {
        'halls': halls, 'locations': locations, 'types': types, 'sel_loc': sel_loc, 'sel_type': sel_type})


def hall_booking(request):
    """GET /hallbookings/hall-booking-page/?hall_id=N  - one hall: date/time picker, 360 view, facilities, rental, charges.

    Context: hall (from halls.json; 404 if hall_id is unknown), pano_url - this hall's own 360 photo (the same file the
    live page loads, copied to media/HallImage/); halls with no 360 photo on the live site (ids 47, 48, 41) show their
    flat hall photo with a note. Booking charges are computed in the browser (static/js/halls.js); nothing is saved. 200 HTML.
    """
    try:
        hid = int(request.GET.get('hall_id', ''))
    except ValueError:
        raise Http404('hall_id required')
    hall = next((h for h in _halls() if h['id'] == hid), None)
    if hall is None:
        raise Http404('unknown hall')
    pano_url = pano_preview = ''
    if hall.get('pano'):
        base = hall['pano'].rsplit('/', 1)[-1].rsplit('.', 1)[0]
        # web-sized copy (4096 px, ~0.7 MB) and a 1024 px preview, made from the original in media/HallImage/
        pano_url, pano_preview = '/media/HallImage/opt/%s.jpg' % base, '/media/HallImage/opt/%s_s.jpg' % base
    icon = {'Podium': 'Podium', 'Projector': 'Projector', 'WiFi': 'wifi', 'PA-System': 'PA-System', 'AC': 'Air-Con',
            'WhiteBoard': 'White-Board', 'LAN': 'lan', 'Audio Conf.': 'Audio-Con', 'Video Conf.': 'Video-Con'}
    hall = dict(hall)
    for key in ('included', 'paid'):
        hall[key] = [{'name': f, 'icon': icon.get(f, 'Podium')} for f in hall.get(key, [])]
    return render(request, 'website/hall_booking.html', {
        'hall': hall, 'pano_url': pano_url, 'pano_preview': pano_preview, 'office_slug': _HALL_OFFICE.get(hall['loc'], ''),
        'hall_json': {k: hall[k] for k in ('id', 'name', 'member', 'non_member')}})


_GST_RE = _re.compile(r'^\d{2}[A-Z]{5}\d{4}[A-Z][A-Z\d]Z[A-Z\d]$')
_PAN_RE = _re.compile(r'^[A-Z]{5}\d{4}[A-Z]$')


def membership_apply(request):
    """GET /memberships/membership-basic-form/  - "Apply for New Membership" registration form (3 steps)."""
    return render(request, 'website/membership_apply.html')


_audit = logging.getLogger('website.membership')
DEFAULT_OFFICERS = ['Membership Desk 1', 'Membership Desk 2', 'Membership Desk 3']


def assign_officer():
    """Load distribution: pick the membership officer with the fewest open applications.

    Officers come from settings.MEMBERSHIP_OFFICERS (default: 3 desks). Ties go to the first in list order, so
    equal load rotates round-robin as counts grow. Call inside transaction.atomic() so two simultaneous
    submissions do not both read the same counts (select_for_update locks the rows on databases that support it).
    """
    from django.conf import settings
    from django.db.models import Count
    from .models import MembershipApplication
    officers = list(getattr(settings, 'MEMBERSHIP_OFFICERS', DEFAULT_OFFICERS))
    counts = dict(MembershipApplication.objects.select_for_update().filter(assigned_to__in=officers)
                  .values_list('assigned_to').annotate(n=Count('id')))
    return min(officers, key=lambda o: (counts.get(o, 0), officers.index(o)))


def _rate_limited(request):
    """Per-IP throttle for the public form/sign-in POSTs (settings.MEMBERSHIP_RATE_LIMIT per minute, default 60)."""
    from django.conf import settings
    from django.core.cache import cache
    limit = getattr(settings, 'MEMBERSHIP_RATE_LIMIT', 60)
    key = 'mrl:%s:%s' % (request.path, request.META.get('REMOTE_ADDR', ''))
    cache.add(key, 0, 60)
    try:
        return cache.incr(key) > limit
    except ValueError:
        return False


@require_POST
def membership_apply_submit(request):
    """POST /memberships/membership-basic-form/submit/  - saves a MembershipApplication.

    Form fields: previous_member (yes/no), previous_membership_no / previous_udyam / previous_pan (when yes,
    at least one), gst_applicable (yes/no), gst_no (15-char GSTIN when applicable), applicant_type
    (Organization|Individual), organisation (Organization only), contact_person, applicant_name, country_code,
    mobile (10-15 digits), email. 201 {"ok": true, "message"} or 400 {"ok": false, "errors": {field: msg}}.
    """
    from .models import MembershipApplication
    if _rate_limited(request):
        return JsonResponse({'ok': False, 'errors': {'__all__': 'Too many requests. Please wait a minute.'}}, status=429)
    p = request.POST
    g = lambda k: p.get(k, '').strip()
    prev, gst_on = g('previous_member') == 'yes', g('gst_applicable') != 'no'
    kind, gst, pan = g('applicant_type'), g('gst_no').upper(), g('previous_pan').upper()
    errors = {}
    if prev and not (g('previous_membership_no') or g('previous_udyam') or pan):
        errors['previous_membership_no'] = 'Please provide any one previous detail.'
    if pan and not _PAN_RE.match(pan):
        errors['previous_pan'] = 'Please provide valid Pan Number.'
    if gst_on and not _GST_RE.match(gst):
        errors['gst_no'] = 'Please enter a valid GST Number.'
    if kind not in ('Organization', 'Individual'):
        errors['applicant_type'] = 'Choose Organization or Individual.'
    if kind == 'Organization':
        if len(g('organisation')) < 2:
            errors['organisation'] = 'Please enter valid Organization name.'
        if not g('contact_person'):
            errors['contact_person'] = 'Please enter the contact person name.'
    if len(g('applicant_name')) < 3:
        errors['applicant_name'] = 'Please provide your valid name.'
    if not 10 <= len(''.join(c for c in g('mobile') if c.isdigit())) <= 15:
        errors['mobile'] = 'Please provide valid Mobile Number.'
    try:
        validate_email(g('email'))
    except ValidationError:
        errors['email'] = 'Please provide your valid Email ID.'
    if errors:
        return JsonResponse({'ok': False, 'errors': errors}, status=400)
    fields = dict(
        previous_member=prev, previous_membership_no=g('previous_membership_no'), previous_udyam=g('previous_udyam'),
        previous_pan=pan, gst_applicable=gst_on, gst_no=gst if gst_on else '', applicant_type=kind,
        organisation=g('organisation') if kind == 'Organization' else '', contact_person=g('contact_person'),
        applicant_name=g('applicant_name'), country_code=g('country_code') or '+91', mobile=g('mobile'), email=g('email'))
    for attempt in range(6):  # SQLite allows one writer at a time: back off and retry instead of failing the user
        try:
            with transaction.atomic():
                officer = assign_officer()
                app = MembershipApplication.objects.create(assigned_to=officer, **fields)
            break
        except OperationalError:
            if attempt == 5:
                return JsonResponse({'ok': False, 'errors': {'__all__': 'Server is busy. Please try again.'}}, status=503)
            _time.sleep(0.05 * (attempt + 1))
    _audit.info('membership application id=%s assigned_to=%s', app.pk, officer)
    return JsonResponse({'ok': True, 'message': 'Thank you. Your application is received. Our Membership Department will contact you shortly.'}, status=201)


@require_POST
def member_signin(request):
    """POST /memberships/signin/  - Sign in modal (Login button / Renew Old Membership).

    Form: username (Membership No. or email), password, robot (checkbox - a simple human check; real
    reCAPTCHA needs site keys). 200 {"ok": true, "next": url} or 400 {"ok": false, "errors": {field: msg}}.
    Errors: "Invalid Username" (no such account), "Invalid Password".
    """
    from django.contrib.auth import authenticate, get_user_model, login
    if _rate_limited(request):
        return JsonResponse({'ok': False, 'errors': {'robot': 'Too many attempts. Please wait a minute.'}}, status=429)
    p = request.POST
    ident, pw = p.get('username', '').strip(), p.get('password', '')
    errors = {}
    if not ident:
        errors['username'] = 'Please enter Membership No. or Email ID.'
    if not pw:
        errors['password'] = 'Please enter your password.'
    if not p.get('robot'):
        errors['robot'] = 'Please confirm you are not a robot.'
    if errors:
        return JsonResponse({'ok': False, 'errors': errors}, status=400)
    U = get_user_model()
    user = U.objects.filter(username__iexact=ident).first() or U.objects.filter(email__iexact=ident).first()
    if not user:
        return JsonResponse({'ok': False, 'errors': {'username': 'Invalid Username'}}, status=400)
    if not authenticate(request, username=user.get_username(), password=pw):
        return JsonResponse({'ok': False, 'errors': {'password': 'Invalid Password'}}, status=400)
    login(request, user)
    return JsonResponse({'ok': True, 'next': '/membership/'})


@require_POST
def member_forgot(request):
    """POST /memberships/forgot/  - "Send Reset Link". Always answers the same message (no account probing).

    No email backend is configured yet, so no mail is sent; the request is just acknowledged.
    """
    if not request.POST.get('identifier', '').strip():
        return JsonResponse({'ok': False, 'errors': {'identifier': 'Please enter Membership No. or Email ID.'}}, status=400)
    return JsonResponse({'ok': True, 'message': 'If the account exists, a reset link will be sent. For help call 020-25709000.'})
