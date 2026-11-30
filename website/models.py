from django.db import models


class NewsletterSubscriber(models.Model):
    """Footer newsletter sign-up."""
    name = models.CharField(max_length=120)
    organisation = models.CharField(max_length=160, blank=True)
    email = models.EmailField(unique=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.email


class StoryGroup(models.Model):
    """A circle in the 'Highlights of MCCIA' stories row (e.g. 'PIBS')."""
    title = models.CharField(max_length=60)
    cover = models.ImageField(upload_to='stories/covers/')
    order = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ['order', 'id']

    def __str__(self):
        return self.title


class Story(models.Model):
    """One slide inside a story group. Posted by admin; visible while is_active."""
    group = models.ForeignKey(StoryGroup, on_delete=models.CASCADE, related_name='stories')
    image = models.ImageField(upload_to='stories/')
    caption = models.CharField(max_length=200, blank=True)
    link = models.URLField(blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['created_at', 'id']
        verbose_name_plural = 'stories'

    def __str__(self):
        return f'{self.group.title} #{self.pk}'


class Office(models.Model):
    """An office card on the Virtual Tour page (e.g. 'S.B.Road, Office.')."""
    name = models.CharField(max_length=160)
    slug = models.SlugField(unique=True)
    address = models.CharField(max_length=300)
    card_image = models.ImageField(upload_to='virtual_tour/cards/')
    has_tour = models.BooleanField(default=True, help_text='Untick to show the card greyed out and not clickable.')
    order = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ['order', 'id']

    def __str__(self):
        return self.name


class Panorama(models.Model):
    """One 360-degree (equirectangular, 2:1) photo inside an office tour."""
    office = models.ForeignKey(Office, on_delete=models.CASCADE, related_name='panoramas')
    hall_name = models.CharField(max_length=200)
    image = models.ImageField(upload_to='virtual_tour/panoramas/')
    thumbnail = models.ImageField(upload_to='virtual_tour/thumbs/', blank=True, editable=False)
    book_url = models.URLField(blank=True, help_text='Optional. Shows a "Book Now" button on this view.')
    order = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ['order', 'id']

    def __str__(self):
        return f'{self.office.name} - {self.hall_name}'

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        if self.image and not self.thumbnail:
            from io import BytesIO
            from django.core.files.base import ContentFile
            from PIL import Image, ImageOps
            with Image.open(self.image.path) as im:
                thumb = ImageOps.fit(im.convert('RGB'), (480, 270), Image.LANCZOS)
            buf = BytesIO()
            thumb.save(buf, 'JPEG', quality=82)
            name = f'{self.pk}.jpg'
            self.thumbnail.save(name, ContentFile(buf.getvalue()), save=False)
            super().save(update_fields=['thumbnail'])


class Testimonial(models.Model):
    """Member testimonial shown on the Membership page."""
    quote = models.TextField()
    name = models.CharField(max_length=120)
    designation = models.CharField(max_length=200, blank=True)
    photo = models.ImageField(upload_to='testimonials/', blank=True)
    is_active = models.BooleanField(default=True)
    order = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ['order', 'id']

    def __str__(self):
        return self.name


class Interest(models.Model):
    """An 'area of interest' tag on events (e.g. 'MSMEs')."""
    name = models.CharField(max_length=60, unique=True)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return self.name


class Event(models.Model):
    """An MCCIA event. Shown under 'In the coming week' (starts within 7 days)
    or 'Upcoming Events' (later); past events are hidden."""
    LOCATIONS = [('S.B Road', 'MCCIA Trade Tower (5th Floor), SB Road'), ('Tilak Road', 'Tilak Road'),
                 ('Bhosari', 'Bhosari'), ('Hadapsar', 'Hadapsar'), ('Ahilyanagar', 'Ahilyanagar'),
                 ('Other', 'Other')]
    PROGRAMS = ['Free', 'AI Workshop', 'Sampark', 'Flagship', 'CBP', 'MDP', 'Lean Management',
                'Business Boost Bootcamp', 'Supply Chain', 'Ramp', 'Food', 'Import Export', 'Fire Side',
                'HRD & IR', 'Foreign Trade']
    title = models.CharField(max_length=200)
    poster = models.ImageField(upload_to='events/', blank=True)
    start_at = models.DateTimeField()
    end_date = models.DateField(null=True, blank=True, help_text='Last day, for multi-day events')
    end_time = models.TimeField(null=True, blank=True)
    program = models.CharField(max_length=40, blank=True, choices=[(p, p) for p in PROGRAMS])
    price = models.PositiveIntegerField(null=True, blank=True, help_text='Leave empty or 0 for Free')
    location = models.CharField(max_length=20, choices=LOCATIONS, default='S.B Road')
    venue = models.CharField(max_length=160, default='MCCIA Trade Tower (5th Floor)')
    interests = models.ManyToManyField(Interest, blank=True, related_name='events')
    register_url = models.URLField(blank=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ['start_at', 'id']

    def __str__(self):
        return self.title

    @staticmethod
    def _ordinal(n):
        return str(n) + ('th' if 11 <= n % 100 <= 13 else {1: 'st', 2: 'nd', 3: 'rd'}.get(n % 10, 'th'))

    @property
    def date_range(self):
        """e.g. '24 Nov - 19 Jan' or '23 Nov'"""
        from django.utils import timezone
        d = timezone.localtime(self.start_at)
        out = '%d %s' % (d.day, d.strftime('%b'))
        if self.end_date and self.end_date != d.date():
            out += ' - %d %s' % (self.end_date.day, self.end_date.strftime('%b'))
        return out

    @property
    def time_range(self):
        """e.g. '11:00 AM to 5:00 PM'"""
        from django.utils import timezone
        start = timezone.localtime(self.start_at).strftime('%I:%M %p').lstrip('0')
        if self.end_time:
            return '%s to %s' % (start, self.end_time.strftime('%I:%M %p').lstrip('0'))
        return start

    @property
    def price_label(self):
        return 'Free' if not self.price else '\u20b9 %s' % self.price

    @property
    def date_label(self):
        """e.g. '8th May,'"""
        from django.utils import timezone
        d = timezone.localtime(self.start_at)
        return '%s %s,' % (self._ordinal(d.day), d.strftime('%B'))

    @property
    def time_label(self):
        """e.g. '10:00 AM - 5:20 PM' (end optional)."""
        from django.utils import timezone
        start = timezone.localtime(self.start_at).strftime('%I:%M %p').lstrip('0')
        if self.end_time:
            return '%s - %s' % (start, self.end_time.strftime('%I:%M %p').lstrip('0'))
        return start


class FlagshipEvent(models.Model):
    """A tile under 'Our Flagship Events'."""
    title = models.CharField(max_length=200)
    image = models.ImageField(upload_to='events/flagship/', blank=True)
    link = models.URLField(blank=True)
    order = models.PositiveSmallIntegerField(default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ['order', 'id']

    def __str__(self):
        return self.title


class InfoCard(models.Model):
    """Shared shape of the icon cards on the Initiatives and Committees pages."""
    title = models.CharField(max_length=120)
    description = models.TextField(help_text='Blank lines start a new paragraph.')
    icon = models.ImageField(upload_to='icons/', blank=True)
    link = models.CharField(max_length=300, blank=True, help_text='Where "MORE" goes. Blank = not linked yet.')
    order = models.PositiveSmallIntegerField(default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        abstract = True
        ordering = ['order', 'id']

    def __str__(self):
        return self.title

    @property
    def paragraphs(self):
        return [p.strip() for p in self.description.split('\n') if p.strip()]


class Initiative(InfoCard):
    """A card on /initiatives/."""


class Committee(InfoCard):
    """A card on /about-us/committees/ and a page at /about-us/committees/<slug>/.

    The card description doubles as the intro paragraph on the detail page.
    in_cards / in_menu control where it shows: the cards grid and the detail-page side list.
    """
    slug = models.SlugField(max_length=80, blank=True, help_text='URL part; filled in automatically from the title.')
    menu_order = models.PositiveSmallIntegerField(default=0, help_text='Position in the side list of the detail page.')
    in_cards = models.BooleanField(default=True, help_text='Show as a card on the Committees page.')
    in_menu = models.BooleanField(default=True, help_text='Show in the side list of the detail page.')
    activities_title = models.CharField(max_length=120, default='Following activities are carried on by the committee.', help_text='Heading of the first list.')
    activities = models.TextField(blank=True, help_text='One bullet per line. Leave empty to hide the list.')
    achievements_title = models.CharField(max_length=120, default='Achievements', help_text='Heading of the second list.')
    achievements = models.TextField(blank=True, help_text='One bullet per line. Leave empty to hide the list.')

    def save(self, *args, **kwargs):
        if not self.slug:
            from django.utils.text import slugify
            base = slugify(self.title) or 'committee'
            slug, n = base, 2
            while Committee.objects.filter(slug=slug).exclude(pk=self.pk).exists():
                slug, n = f'{base}-{n}', n + 1
            self.slug = slug
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        from django.urls import reverse
        return reverse('website:committee_detail', args=[self.slug])

    @property
    def title_split(self):
        """(white head, green tail) of the banner title: the first ~36% of the letters are white."""
        n = max(1, round(len(self.title) * 0.36))
        return self.title[:n], self.title[n:]

    @property
    def activity_list(self):
        return [l.strip() for l in self.activities.split(chr(10)) if l.strip()]

    @property
    def achievement_list(self):
        return [l.strip() for l in self.achievements.split(chr(10)) if l.strip()]


class CommitteeMember(models.Model):
    """A contact card at the top of a committee page."""
    committee = models.ForeignKey(Committee, on_delete=models.CASCADE, related_name='members')
    name = models.CharField(max_length=120)
    email = models.EmailField(blank=True, help_text='Optional; the mail link is hidden when empty.')
    designation = models.CharField(max_length=160, help_text='Role and company, shown under the green rule.')
    order = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ['order', 'id']

    def __str__(self):
        return f'{self.name} ({self.committee})'

    @property
    def role(self):
        """Heading of the contact column: the text before the first comma (Chair Person, Officer Incharge ...)."""
        return self.designation.split(',', 1)[0].strip()

    @property
    def extra(self):
        """The rest of the designation: a company (chair) or a post (officer incharge)."""
        parts = self.designation.split(',', 1)
        return parts[1].strip() if len(parts) > 1 else ''

    @property
    def is_officer(self):
        return self.role.lower().startswith('officer')


class Milestone(models.Model):
    """One year on the 'Milestones of MCCIA' timeline (About MCCIA page)."""
    year = models.PositiveSmallIntegerField()
    title = models.CharField(max_length=120, blank=True, help_text='Shown on the photo while this year is selected.')
    photo = models.ImageField(upload_to='milestones/', blank=True)
    order = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ['order', 'year', 'id']

    def __str__(self):
        return str(self.year)


class VisionMission(models.Model):
    """Text of the Vision and Mission page (one row is used)."""
    vision = models.TextField(help_text='Blank line = new paragraph.')
    mission = models.TextField(help_text='One bullet per line.')

    class Meta:
        verbose_name_plural = 'vision and mission'

    def __str__(self):
        return 'Vision and Mission'

    @property
    def vision_paragraphs(self):
        return [p.strip() for p in self.vision.split('\n') if p.strip()]

    @property
    def mission_items(self):
        return [p.strip() for p in self.mission.split('\n') if p.strip()]


class ContactCard(models.Model):
    """Abstract contact person card (name, email, topic) used by service pages."""
    name = models.CharField(max_length=80)
    email = models.EmailField()
    topic = models.CharField(max_length=120, help_text='Area handled, shown under the green rule.')
    order = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        abstract = True
        ordering = ['order', 'id']

    def __str__(self):
        return f'{self.name} - {self.topic}'


class VisaContact(ContactCard):
    """Contact card on Services > Visa Recommendation."""


class AdvisoryContact(ContactCard):
    """Contact card on Services > Advisory."""


class PastEventReport(models.Model):
    """A downloadable report card on Media > Past Events > PIBS."""
    title = models.CharField(max_length=120)
    cover = models.ImageField(upload_to='past_events/')
    file = models.FileField(upload_to='past_events/files/', blank=True,
                            help_text='PDF to download. Until uploaded, the button is shown disabled.')
    order = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ['order', 'id']

    def __str__(self):
        return self.title


class Blog(models.Model):
    """A blog card on Media > Blogs."""
    title = models.CharField(max_length=160)
    image = models.ImageField(upload_to='blogs/')
    tags = models.CharField(max_length=255, blank=True, help_text='Comma-separated, e.g. "Foreign Trade, MSMEs".')
    published_on = models.DateField()
    link = models.CharField(max_length=255, blank=True, help_text='Blog detail URL (no detail page designed yet).')
    order = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ['order', 'id']

    def __str__(self):
        return self.title

    @property
    def tag_list(self):
        return [t.strip() for t in self.tags.split(',') if t.strip()]

    @property
    def date_label(self):
        """'Feb 17, 2022' (long months of 5 letters or fewer stay in full: 'March 17, 2022')."""
        d = self.published_on
        month = d.strftime('%B')
        if len(month) > 5:
            month = d.strftime('%b')
        return f'{month} {d.day}, {d.year}'


class PastPresident(models.Model):
    """A past president card on About Us > Past Presidents."""
    name = models.CharField(max_length=80)
    term = models.CharField(max_length=20, help_text='e.g. 2020-2022')
    photo = models.ImageField(upload_to='presidents/', blank=True)
    order = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ['order', 'id']

    def __str__(self):
        return f'{self.name} ({self.term})'


class LibraryStat(models.Model):
    """A headline figure on the Library page, e.g. '6000' + 'Books'."""
    count = models.CharField(max_length=12)
    label = models.CharField(max_length=40)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['order', 'id']

    def __str__(self):
        return f'{self.count} {self.label}'


class LibraryCategory(models.Model):
    """A category button on the Library page."""
    name = models.CharField(max_length=60)
    order = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ['order', 'id']
        verbose_name_plural = 'library categories'

    def __str__(self):
        return self.name


class LoungeNotice(models.Model):
    """A red message in the scrolling notice bar on the Members Lounge Booking page."""
    text = models.CharField(max_length=200)
    order = models.PositiveSmallIntegerField(default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ['order', 'id']

    def __str__(self):
        return self.text


class Lounge(models.Model):
    """A bookable lounge / hall card on Services > Members Lounge Booking."""
    name = models.CharField(max_length=120)
    tag = models.CharField(max_length=40, default='Lounge Room', help_text='Small label on the photo.')
    photo = models.ImageField(upload_to='lounges/', blank=True, help_text='Blank = plain blue block, as in the design.')
    location = models.CharField(max_length=20, choices=Event.LOCATIONS[:4], default='S.B Road')
    address = models.CharField(max_length=200, help_text='Two short lines are fine, e.g. "MCCIA Trade Tower SB Road".')
    rental = models.CharField(max_length=80, help_text='e.g. "Member : ₹2000 Onwards".')
    phone = models.CharField(max_length=40)
    contact_name = models.CharField(max_length=80)
    email = models.EmailField(blank=True)
    capacity = models.PositiveSmallIntegerField(default=5)
    rate_2h = models.PositiveIntegerField(default=2000, help_text='Member rate, 2 hours')
    rate_4h = models.PositiveIntegerField(default=4000, help_text='Member rate, 4 hours')
    rate_8h = models.PositiveIntegerField(default=8000, help_text='Member rate, 8 hours')
    rate_extra = models.PositiveIntegerField(default=2000, help_text='Member rate, each extra hour')
    booked_others = models.PositiveIntegerField(default=0, help_text='Shown as "+N Others Booked This"; 0 hides it.')
    book_url = models.CharField(max_length=300, blank=True, help_text='Where BOOK goes. Blank = not linked yet.')
    order = models.PositiveSmallIntegerField(default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ['order', 'id']

    def __str__(self):
        return f'{self.name} ({self.location})'


class Studio(models.Model):
    """The bookable studio on Services > Studio Booking."""
    name = models.CharField(max_length=120)
    tag = models.CharField(max_length=40, default='Studio Room')
    photo = models.ImageField(upload_to='studios/', blank=True)
    address = models.CharField(max_length=200)
    contact_name = models.CharField(max_length=80)
    phone = models.CharField(max_length=40)
    email = models.EmailField(blank=True)
    facilities = models.TextField(blank=True, help_text='One per line as "Heading: item; item".')
    rate_member = models.PositiveIntegerField(default=500, help_text='Per hour, incl. GST')
    rate_non_member = models.PositiveIntegerField(default=1000, help_text='Per hour, incl. GST')
    book_url = models.CharField(max_length=300, blank=True)
    order = models.PositiveSmallIntegerField(default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ['order', 'id']

    def __str__(self):
        return self.name

    @property
    def facility_rows(self):
        rows = []
        for line in self.facilities.splitlines():
            if ':' in line:
                h, items = line.split(':', 1)
                rows.append((h.strip(), [i.strip() for i in items.split(';') if i.strip()]))
        return rows


class PastEventCategory(models.Model):
    """A card on Media > Past Events (one per past-event series, e.g. PIBS, HR Conclave)."""
    title = models.CharField(max_length=80)
    image = models.ImageField(upload_to='past_categories/', blank=True, help_text='Blank = plain grey block.')
    link = models.CharField(max_length=300, blank=True, help_text='Page for this series. Blank = not built yet.')
    order = models.PositiveSmallIntegerField(default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ['order', 'id']
        verbose_name_plural = 'past event categories'

    def __str__(self):
        return self.title


class ConsultationRequest(models.Model):
    """MSME Helpline: "Connect with Us" consultation request."""
    DOMAINS = [(d, d) for d in (
        'Business Setup', 'GST & Taxation', 'Finance', 'Government Schemes', 'GeM',
        'Marketing & Branding', 'Import & Export', 'AI Consultation', 'Project Proposal & DPR')]
    name = models.CharField(max_length=120)
    company = models.CharField(max_length=160, blank=True)
    phone = models.CharField(max_length=20)
    domain = models.CharField(max_length=60, choices=DOMAINS, blank=True)
    preferred_date = models.DateField(null=True, blank=True)
    preferred_time = models.TimeField(null=True, blank=True)
    concern = models.TextField(blank=True)
    created = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created']

    def __str__(self):
        return '%s (%s)' % (self.name, self.phone)


class CeweVideo(models.Model):
    """YouTube videos shown on the CEWE page (Initiatives > CEWE)."""
    title = models.CharField(max_length=160, blank=True, help_text='Optional caption under the video.')
    youtube_id = models.CharField(max_length=20, help_text='The part after /embed/ or v=, e.g. 9mGu0mxTF7Q.')
    order = models.PositiveSmallIntegerField(default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ['order', 'id']
        verbose_name = 'CEWE video'

    def __str__(self):
        return self.title or self.youtube_id


class CewePanorama(models.Model):
    """360-degree photos of the CEWE space, shown as interactive viewers on the CEWE page."""
    title = models.CharField(max_length=160, blank=True, help_text='Optional caption / accessible name.')
    image = models.ImageField(upload_to='cewe/', help_text='Equirectangular (2:1) 360 photo.')
    order = models.PositiveSmallIntegerField(default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ['order', 'id']
        verbose_name = 'CEWE 360 view'

    def __str__(self):
        return self.title or self.image.name


class AwardNomination(models.Model):
    """A nomination submitted through one of the MCCIA Awards forms (answers kept as JSON)."""
    award_slug = models.CharField(max_length=100)
    award_title = models.CharField(max_length=200)
    applicant = models.CharField(max_length=200, blank=True)
    email = models.EmailField(blank=True)
    phone = models.CharField(max_length=30, blank=True)
    data = models.JSONField(default=dict)
    files = models.JSONField(default=list, blank=True, help_text='Uploaded file paths.')
    created = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created']

    def __str__(self):
        return '%s - %s' % (self.award_title, self.applicant or self.email)


class CareerOpening(models.Model):
    """An open position on About Us > Career."""
    code = models.CharField(max_length=20, blank=True, help_text='e.g. 042601')
    title = models.CharField(max_length=160)
    location = models.CharField(max_length=80, default='Pune')
    job_type = models.CharField('employment type', max_length=40, default='Full Time')
    experience_min = models.PositiveSmallIntegerField('min experience (years)', default=0)
    experience_max = models.PositiveSmallIntegerField('max experience (years)', default=0)
    description = models.TextField()
    order = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ['order', '-id']

    def __str__(self):
        return self.title

    @property
    def experience_label(self):
        if self.experience_max > self.experience_min:
            return '%d years to %d years' % (self.experience_min, self.experience_max)
        return '%d years' % self.experience_min if self.experience_min else 'Fresher'


class JobApplication(models.Model):
    """An application submitted from the Career page."""
    opening = models.ForeignKey(CareerOpening, null=True, blank=True, on_delete=models.SET_NULL)
    name = models.CharField(max_length=120)
    email = models.EmailField()
    phone = models.CharField(max_length=20)
    resume = models.FileField(upload_to='applications/', blank=True)
    message = models.TextField(blank=True)
    created = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created']

    def __str__(self):
        return '%s - %s' % (self.name, self.opening or 'General')


class MembershipApplication(models.Model):
    """A "new membership" registration from /memberships/membership-basic-form/."""
    previous_member = models.BooleanField(default=False)
    previous_membership_no = models.CharField(max_length=40, blank=True)
    previous_udyam = models.CharField(max_length=40, blank=True)
    previous_pan = models.CharField(max_length=10, blank=True)
    gst_applicable = models.BooleanField(default=True)
    gst_no = models.CharField(max_length=15, blank=True)
    applicant_type = models.CharField(max_length=12, choices=[('Organization', 'Organization'), ('Individual', 'Individual')])
    organisation = models.CharField(max_length=200, blank=True)
    contact_person = models.CharField(max_length=120, blank=True)
    applicant_name = models.CharField(max_length=120)
    country_code = models.CharField(max_length=6, default='+91')
    mobile = models.CharField(max_length=15)
    email = models.EmailField()
    assigned_to = models.CharField(max_length=60, blank=True, db_index=True)
    created = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created']

    def __str__(self):
        return self.organisation or self.applicant_name

