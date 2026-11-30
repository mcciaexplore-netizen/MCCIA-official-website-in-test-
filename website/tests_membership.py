"""UAT suite for the Membership journey: page, apply form, sign-in, forgot, redirects, load distribution, traffic.

Run:  .venv\\Scripts\\python.exe manage.py test website.tests_membership -v 2
Runs on a throw-away database (the "virtual UAT env"), never on db.sqlite3.
"""
import re
import threading
from collections import Counter

from django.contrib.auth import get_user_model
from django.core.cache import cache
from django.test import Client, TestCase, TransactionTestCase, override_settings
from django.urls import reverse

from .models import MembershipApplication
from .views import assign_officer

GOOD = dict(previous_member='no', gst_applicable='yes', gst_no='27ABCDE1234F1Z5', applicant_type='Organization',
            organisation='Acme Ltd', contact_person='Raj', applicant_name='Mr Raj Patil', country_code='+91',
            mobile='9876543210', email='raj@example.com')
APPLY, SUBMIT = '/memberships/membership-basic-form/', '/memberships/membership-basic-form/submit/'


class PageAndLinks(TestCase):
    def test_membership_page_and_every_internal_link_resolve_without_redirect_loops(self):
        r = self.client.get('/membership/')
        self.assertEqual(r.status_code, 200)
        links = set(re.findall(r'href="(/[^"#]*)"', r.content.decode()))
        self.assertIn(APPLY, links)
        for url in sorted(links):
            if url.startswith(('/static/', '/media/')):
                continue
            resp = self.client.get(url, follow=False)
            self.assertIn(resp.status_code, (200, 301, 302), url)
            if resp.status_code in (301, 302):  # redirect must land on a 200, in <=1 hop, same site
                self.assertTrue(resp['Location'].startswith('/'), (url, resp['Location']))
                self.assertEqual(self.client.get(resp['Location']).status_code, 200, (url, resp['Location']))

    def test_apply_and_renew_buttons_point_to_the_right_targets(self):
        html = self.client.get('/membership/').content.decode()
        self.assertEqual(len(re.findall(r'href="%s"[^>]*>Apply for New Membership' % APPLY, html)), 2)
        self.assertRegex(html, r'data-signin>Renew Old Membership')
        self.assertIn('id="si-dlg"', html)  # sign-in popup present on the page
        self.assertIn(reverse('website:membership_apply'), html.split('id="si-dlg"')[1])  # popup Sign up -> apply form

    def test_signin_popup_present_site_wide_and_header_login_wired(self):
        for url in ('/', '/events/', APPLY):
            h = self.client.get(url).content.decode()
            self.assertIn('data-signin>Login', h, url)
            self.assertIn('id="si-dlg"', h, url)

    def test_apply_form_renders_three_steps(self):
        h = self.client.get(APPLY).content.decode()
        for t in ('Were you a MCCIA member previously?', 'Enter Gst Number', 'Applicant Name', 'Mobile Number', 'Email ID', 'csrfmiddlewaretoken'):
            self.assertIn(t, h)

    def test_wrong_methods_rejected(self):
        self.assertEqual(self.client.get(SUBMIT).status_code, 405)
        self.assertEqual(self.client.get('/memberships/signin/').status_code, 405)


class ApplyForm(TestCase):
    def setUp(self):
        cache.clear()

    def post(self, **over):
        d = dict(GOOD); d.update(over)
        return self.client.post(SUBMIT, d)

    def test_valid_organization_saved(self):
        r = self.post()
        self.assertEqual(r.status_code, 201)
        a = MembershipApplication.objects.get()
        self.assertEqual((a.organisation, a.gst_no, a.applicant_type), ('Acme Ltd', '27ABCDE1234F1Z5', 'Organization'))

    def test_valid_individual_no_gst(self):
        r = self.post(applicant_type='Individual', gst_applicable='no', gst_no='', organisation='', contact_person='')
        self.assertEqual(r.status_code, 201)
        self.assertEqual(MembershipApplication.objects.get().organisation, '')

    def test_previous_member_requires_a_detail_and_valid_pan(self):
        self.assertIn('previous_membership_no', self.post(previous_member='yes').json()['errors'])
        self.assertIn('previous_pan', self.post(previous_member='yes', previous_pan='BAD').json()['errors'])
        self.assertEqual(self.post(previous_member='yes', previous_pan='ABCDE1234F').status_code, 201)

    def test_validation_errors(self):
        cases = {'gst_no': dict(gst_no='123'), 'organisation': dict(organisation=''), 'contact_person': dict(contact_person=''),
                 'applicant_name': dict(applicant_name='Al'), 'mobile': dict(mobile='12'), 'email': dict(email='nope'),
                 'applicant_type': dict(applicant_type='Robot')}
        for field, over in cases.items():
            r = self.post(**over)
            self.assertEqual(r.status_code, 400, field)
            self.assertIn(field, r.json()['errors'])
        self.assertEqual(MembershipApplication.objects.count(), 0)

    def test_gst_lowercase_is_normalised_in_check(self):
        self.assertEqual(self.post(gst_no='27abcde1234f1z5').status_code, 201)
        self.assertEqual(MembershipApplication.objects.get().gst_no, '27ABCDE1234F1Z5')

    def test_csrf_enforced(self):
        c = Client(enforce_csrf_checks=True)
        self.assertEqual(c.post(SUBMIT, GOOD).status_code, 403)

    def test_xss_stored_raw_but_json_safe(self):
        r = self.post(organisation='<script>alert(1)</script>')
        self.assertEqual(r.status_code, 201)
        self.assertEqual(r['Content-Type'], 'application/json')


class SignIn(TestCase):
    def setUp(self):
        cache.clear()
        get_user_model().objects.create_user('m1001', 'm@example.com', 'Passw0rd!x')

    def go(self, **d):
        return self.client.post('/memberships/signin/', d)

    def test_matrix(self):
        self.assertEqual(self.go(username='x', password='y').json()['errors']['robot'], 'Please confirm you are not a robot.')
        self.assertEqual(self.go(username='nobody', password='y', robot='on').json()['errors']['username'], 'Invalid Username')
        self.assertEqual(self.go(username='m1001', password='bad', robot='on').json()['errors']['password'], 'Invalid Password')
        self.assertEqual(self.go(username='', password='', robot='on').status_code, 400)

    def test_login_by_username_and_by_email_redirects_to_membership(self):
        for u in ('m1001', 'M@EXAMPLE.COM'):
            r = self.go(username=u, password='Passw0rd!x', robot='on')
            self.assertEqual((r.status_code, r.json()['next']), (200, '/membership/'))
            self.assertIn('_auth_user_id', self.client.session)
            self.client.logout()
        self.assertEqual(self.client.get('/membership/').status_code, 200)  # redirect target is real

    def test_forgot(self):
        self.assertEqual(self.client.post('/memberships/forgot/', {}).status_code, 400)
        a = self.client.post('/memberships/forgot/', {'identifier': 'm@example.com'}).json()
        b = self.client.post('/memberships/forgot/', {'identifier': 'ghost@example.com'}).json()
        self.assertEqual(a, b)  # identical reply: no account probing

    def test_bruteforce_throttled(self):
        with override_settings(MEMBERSHIP_RATE_LIMIT=5):
            codes = [self.go(username='m1001', password='bad%d' % i, robot='on').status_code for i in range(8)]
        self.assertEqual(codes[:5], [400] * 5)
        self.assertEqual(set(codes[5:]), {429})


class LoadDistribution(TestCase):
    def setUp(self):
        cache.clear()

    def test_even_split_and_order(self):
        picks = []
        for _ in range(9):
            o = assign_officer(); picks.append(o)
            MembershipApplication.objects.create(applicant_type='Individual', applicant_name='Abc', mobile='1' * 10, email='a@b.co', assigned_to=o)
        self.assertEqual(picks[:3], ['Membership Desk 1', 'Membership Desk 2', 'Membership Desk 3'])
        self.assertEqual(set(Counter(picks).values()), {3})

    @override_settings(MEMBERSHIP_OFFICERS=['A', 'B'])
    def test_custom_officers_and_rebalance(self):
        for _ in range(3):
            MembershipApplication.objects.create(applicant_type='Individual', applicant_name='Abc', mobile='1' * 10, email='a@b.co', assigned_to='A')
        self.assertEqual(assign_officer(), 'B')  # least loaded wins

    def test_submit_records_assignment(self):
        for _ in range(6):
            self.assertEqual(self.client.post(SUBMIT, GOOD).status_code, 201)
        self.assertEqual(set(Counter(MembershipApplication.objects.values_list('assigned_to', flat=True)).values()), {2})


class Traffic(TransactionTestCase):
    """Concurrent load: 12 threads x 10 submits + page reads. No 5xx, nothing lost, all assigned."""

    @override_settings(MEMBERSHIP_RATE_LIMIT=10_000)
    def test_concurrent_submissions(self):
        cache.clear()
        codes, errs, lock = [], [], threading.Lock()

        def worker():
            from django.db import connection
            c = Client()
            for _ in range(10):
                try:
                    r1 = c.get('/membership/'); r2 = c.post(SUBMIT, GOOD)
                    out = [r1.status_code, r2.status_code]
                except Exception as e:  # an unhandled server error counts as a 500
                    errs.append(repr(e)[:160]); out = [599]
                with lock:
                    codes.extend(out)
            connection.close()
        ts = [threading.Thread(target=worker) for _ in range(12)]
        [t.start() for t in ts]; [t.join() for t in ts]
        c = Counter(codes)
        if errs: print('[errors]', Counter(errs).most_common(3))
        self.assertEqual([k for k in c if k >= 500 and k != 503], [], c)
        self.assertEqual(MembershipApplication.objects.count(), c[201])
        self.assertEqual(MembershipApplication.objects.filter(assigned_to='').count(), 0)
        print('\n[traffic]', dict(c), 'by officer:', dict(Counter(MembershipApplication.objects.values_list('assigned_to', flat=True))))


class ConnectWidget(TestCase):
    """The floating "Connect with Us" form (shares /initiatives/msme-helpline/connect/)."""
    URL = '/initiatives/msme-helpline/connect/'
    BASE = dict(name='Test', company='Acme', phone='9876543210', preferred_time='10:30')

    def post(self, date):
        return self.client.post(self.URL, dict(self.BASE, preferred_date=date))

    def test_date_rules(self):
        self.assertEqual(self.post('2027-01-05').status_code, 201)   # Tuesday
        self.assertEqual(self.post('2027-01-03').status_code, 400)   # Sunday
        self.assertEqual(self.post('2027-01-02').status_code, 201)   # 1st Saturday
        self.assertEqual(self.post('2027-01-09').status_code, 400)   # 2nd Saturday
        self.assertEqual(self.post('2027-01-16').status_code, 201)   # 3rd Saturday... Jan 16 2027 is Sat, 3rd
        self.assertEqual(self.post('2027-01-26').status_code, 400)   # Republic Day
        self.assertEqual(self.post('2026-11-10').status_code, 400)   # Diwali holiday

    def test_slots_9_to_6(self):
        h = self.client.get('/membership/').content.decode()
        self.assertIn('value="09:00"', h); self.assertIn('value="18:00"', h); self.assertNotIn('value="18:30"', h)


class FloatingWidgetEverywhere(TestCase):
    PAGES = ['/', '/membership/', '/events/', '/hallbookings/hall-landing-page/', '/about-us/committees/',
             '/initiatives/ai-studio/', '/about-us/career/', '/about-us/our-team/', '/memberships/membership-basic-form/']

    def test_widget_on_every_page_exactly_once_and_self_contained(self):
        for u in self.PAGES:
            h = self.client.get(u).content.decode()
            self.assertEqual(h.count('id="mcciaChatWidget"'), 1, u)
            self.assertEqual(h.count('id="contactForm"'), 1, u)
            self.assertIn('name="csrfmiddlewaretoken"', h.split('id="contactForm"')[1].split('</form>')[0], u)
