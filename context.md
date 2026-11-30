# MCCIA website: context log

A running note of what has been implemented or changed, step by step, with links.
Local site: http://127.0.0.1:8000/ . Full detail lives in [document.md](document.md) (steps) and [ENDPOINTS.md](ENDPOINTS.md) (every endpoint).

**Stack:** Django 6.1 (MVT), SQLite, Pillow media. Views are in [website/views.py](website/views.py), routes in [website/urls.py](website/urls.py), models in [website/models.py](website/models.py), admin in [website/admin.py](website/admin.py). Templates are in [templates/website/](templates/website/), CSS in [static/css/](static/css/), seed commands in [website/management/commands/](website/management/commands/).

**Standing rules:** simple, professional look (not "AI-looking"); no additions without asking; every endpoint documented; fully responsive (breakpoints 1360, 1100, 768, 640, 520); log each step in document.md; if a page is already built, say so and change nothing.

---

## Latest changes (most recent first)

### Python environment rebuilt (Step 82)
- The old .venv pointed to a Python that no longer exists. Installed Python 3.13.17 and rebuilt .venv from requirements.txt (Django 6.1.3); the old one is kept as .venv_old_lenovo and can be deleted. Run with `.venv\Scripts\python.exe manage.py runserver 8000`. Crawled 88 pages, 408 assets and 26 query links (all 200); POST endpoints and 9 award forms tested on a temporary database.

### MCCIA Blog root tokens (Step 81)
- Bootstrap 4 root variables and base rules (colours, breakpoints, font stacks, box-sizing, line-height 1.15) added to [publications.css](static/css/publications.css), scoped to a new `pub-blog` class on the wrapper in [mccia_blog.html](templates/website/mccia_blog.html). Montserrat is kept. Tested: five Media pages and all internal links return 200; 32 posts render.

### Figma banner on listed pages + Digital Directory (Step 80)
- Added the membership Figma title banner (navy overlay, white/green title, breadcrumb) to Auto Cluster, Electronics Cluster, Mfg. Lean Transfer, PPCR, Pune AFC, CEWE, MCCIA Blog, Sampada, Annual Report and Government Updates; each page's own title is now an h2. Content, fonts (Montserrat) and colours unchanged.
- New page [/initiatives/digital-directory-landing-page/](http://127.0.0.1:8000/initiatives/digital-directory-landing-page/): [digital_directory.html](templates/website/digital_directory.html), header link wired.

### Government Updates (Step 79)
- [/mcciamedia/government-updates/](http://127.0.0.1:8000/mcciamedia/government-updates/): State (56) and Central (28) update tables. The Media menu is now fully built. [government_updates.html](templates/website/government_updates.html).

### Publications (Step 78)
- [/publications/other-publication-landing/](http://127.0.0.1:8000/publications/other-publication-landing/): 37 publication covers with Open PDF. [publications.html](templates/website/publications.html).

### Annual Report (Step 77)
- [/publications/publication-annual-report/](http://127.0.0.1:8000/publications/publication-annual-report/): 7 reports (86th to 92nd), covers with Open PDF. [annual_report.html](templates/website/annual_report.html).

### Sampada (Step 76)
- [/publications/publication-sampada/](http://127.0.0.1:8000/publications/publication-sampada/): 65 magazine covers. [sampada.html](templates/website/sampada.html).

### Media menu and MCCIA Blog (Step 74)
- Media dropdown restyled (MCCIA Blog, Sampada, Annual Report, Publications, Government Updates). [/publications/mccia-blog/](http://127.0.0.1:8000/publications/mccia-blog/) built; the other four are still "#". [mccia_blog.html](templates/website/mccia_blog.html), [publications.css](static/css/publications.css).

### Pune AFC (Step 73)
- [/initiatives/puneafc/](http://127.0.0.1:8000/initiatives/puneafc/): Pune Alternate Fuel Conclave 2022 in the Initiatives sidebar layout. [pune_afc.html](templates/website/pune_afc.html).

### Fellowship (Step 72)
- [/initiatives/careers/](http://127.0.0.1:8000/initiatives/careers/): poster, About Fellowship PDF, apply link, query e-mail. [fellowship.html](templates/website/fellowship.html).

### Expos, PPCR, GCC, dropdown (Steps 69-71)
- Initiatives dropdown is two columns with a green hover pill and a separate Expo panel ([main.css](static/css/main.css)).
- [Pune Expo](http://127.0.0.1:8000/stallbookings/pune-expo-page/) and [Defence Expo](http://127.0.0.1:8000/stallbookings/defence-expo-page/) share [expo.html](templates/website/expo.html); [PPCR](http://127.0.0.1:8000/initiatives/ppcr/) in the Initiatives sidebar layout; [GCC](http://127.0.0.1:8000/initiatives/gcc/) with its Report button pointing at the live PDF.

### Awards section (Step 68)
- [/awards/](http://127.0.0.1:8000/awards/) landing plus the nine award pages and their nomination forms (same URLs as the live site). Data: [awards.json](website/data/awards.json), [award_forms.json](website/data/award_forms.json). Submissions are stored in admin ("Award nominations"). Files: [awards.html](templates/website/awards.html), [award_detail.html](templates/website/award_detail.html), [award_form.html](templates/website/award_form.html), [awards.css](static/css/awards.css), [awards.js](static/js/awards.js).

### PIBS 2027, Technology Transfer, nav hover (Steps 62-64)
- [/initiatives/pibs/](http://127.0.0.1:8000/initiatives/pibs/): hero, carousel, highlights, videos, stats, value propositions, Platinum / Gold dialogs with a real deliverables table, contacts. Colours follow the home hero (navy gradient, white text, green accents). Files: [pibs.html](templates/website/pibs.html), [pibs.css](static/css/pibs.css), [pibs.js](static/js/pibs.js).
- [/initiatives/technology-transfer/](http://127.0.0.1:8000/initiatives/technology-transfer/) now has the live text and a PDF link for each technology.
- Initiatives / Services dropdowns: green pill hover, separate Expo panel ([main.css](static/css/main.css)).

### Polish layer (Step 55)
- [static/css/polish.css](static/css/polish.css), linked last in [base.html](templates/website/base.html): uniform soft card shadows, hover lift, page and dropdown fade, button and focus states. A React + Tailwind rebuild was tried and withdrawn at your request; the site stays on Django templates. No layout, font or colour changes.

### 0. Technology Transfer (Step 54)
- Page: [/initiatives/technology-transfer/](http://127.0.0.1:8000/initiatives/technology-transfer/), template [technology_transfer.html](templates/website/technology_transfer.html), view `technology_transfer`, sidebar and header linked.
- Notes: the live page links a PDF per technology; no files here, so titles are listed without links. Copy condensed.

### 1. CEWE (Step 53)
- Page: [/initiatives/cewe/](http://127.0.0.1:8000/initiatives/cewe/)
- Added: view `cewe`, route `cewe`, template [cewe.html](templates/website/cewe.html), styles appended to [msme.css](static/css/msme.css), header link.
- Notes: no sidebar on the live page, so a banner layout. The Book button points to our Members Lounge Booking. Copy is condensed.

### 2. Mfg Lean Transfer (Step 52)
- Page: [/initiatives/mfg-lean-transfer/](http://127.0.0.1:8000/initiatives/mfg-lean-transfer/)
- Added: view `mfg_lean_transfer`, template [mfg_lean_transfer.html](templates/website/mfg_lean_transfer.html), 13-cluster table with computed total (124). Sidebar and header now link to it.
- Notes: the live intro says 130 SMEs / 14 mini-clusters but its table sums to 124 / 13. Both are shown as published. Re-requested once, said already built.

### 3. MSME Helpline and Electronic Cluster (Step 51)
- Pages: [/initiatives/msme-helpline/](http://127.0.0.1:8000/initiatives/msme-helpline/) and [/initiatives/electronic-cluster/](http://127.0.0.1:8000/initiatives/electronic-cluster/)
- Added: templates [msme_helpline.html](templates/website/msme_helpline.html) and [electronic_cluster.html](templates/website/electronic_cluster.html), stylesheet [msme.css](static/css/msme.css).
- MSME form is a working endpoint: `POST /initiatives/msme-helpline/connect/` saves to the new `ConsultationRequest` model (migration 0022, registered in admin). Tested with a valid request (201) and invalid ones (400, including the Sunday block).
- Not built from the live page: India district map, video testimonials, publication downloads, sign-in popups. The 2nd/4th/5th Saturday and holiday rule is not enforced (no holiday list). Domain questions are illustrative.
- Electronic Cluster uses the Initiatives sidebar. Title shortened because the long one overflowed.

---

## Earlier work, step by step

| # | What | Where |
|---|---|---|
| 50 | Auto Cluster page | [/initiatives/auto-cluster/](http://127.0.0.1:8000/initiatives/auto-cluster/), [auto_cluster.html](templates/website/auto_cluster.html), [autocluster.css](static/css/autocluster.css) |
| 49 | Initiatives dropdown (dark, 2 columns, Expo flyout) | [header.html](templates/website/partials/header.html), [main.css](static/css/main.css) |
| 48 | Visitor page (front end only, 4-step flow) | [/services/visitor/](http://127.0.0.1:8000/services/visitor/), [visitor.html](templates/website/visitor.html), [visitor.js](static/js/visitor.js) |
| 47 | Frontend alignment audit (23 pages x 6 widths); fixed one clipped icon | [committee.css](static/css/committee.css) |
| 46-43 | Services pages: Sustainability Desk, AEFC, Library, Visa Recommendation, Certificate of Origin | [sustainability_desk.html](templates/website/sustainability_desk.html), [aefc.html](templates/website/aefc.html), [library.html](templates/website/library.html), [visa_recommendation.html](templates/website/visa_recommendation.html), [certificate_of_origin.html](templates/website/certificate_of_origin.html) |
| 42-41 | Members Lounge Booking and Studio Booking (new `Studio` model, migration 0021) | [lounge_booking.html](templates/website/lounge_booking.html), [studio_booking.html](templates/website/studio_booking.html), [lounge.css](static/css/lounge.css) |
| 40 | Advisory page restyled to live layout | [advisory.html](templates/website/advisory.html), [advisory.css](static/css/advisory.css) |
| 39 | Services dropdown restyled (dark panel) | [header.html](templates/website/partials/header.html) |
| 38 | Events revamp with filters in sync (location, interest, program, month); new Event fields (migration 0018) | [events.html](templates/website/events.html), [events.css](static/css/events.css) |
| 37 | Membership page revamp | [membership.html](templates/website/membership.html), [membership.css](static/css/membership.css) |
| 36 | Home: members marquee (9 logos in moving square cards) | [home.html](templates/website/home.html), [main.css](static/css/main.css) |
| 1-35 | Original Figma-based pages: home, about, vision and mission, committees, past presidents, executive committee, blogs, past events, PIBS, virtual tour, newsletter, footer | see [document.md](document.md) |

---

## Still to build
- Initiatives sidebar: PPCR, and nine Awards pages.
- Initiatives dropdown items still "#": Urban Data Observatory, Pune AFC, Digital Directory, PIBS 2027, Pune Expo 2026, Defence Expo 2026, GCC, Fellowship Program, AI Studio.
- Services: Book a Hall listing; Certificate of Origin and Sustainability Desk sub-pages.
- Dead "#" buttons: Membership Apply/Renew, lounge and studio Book, Library View All Books, event Register, Visa Apply.
- Other Past Events series, blog detail pages, real PIBS PDFs, and creating an admin user (`createsuperuser`).

## Content to confirm
Several pages use copy that was condensed or paraphrased because the page-fetch tool only returns summaries: testimonial quotes, Certificate of Origin steps 5, 8 and 9, Sustainability Desk FAQs, Auto Cluster MD message, MSME domain questions, sample events (illustrative dates and tags), and the Rs/INR assumption. The Visitor branch and purpose lists are placeholders.

## Running the project
`.venv\Scripts\python.exe manage.py runserver 8000` (the server is already running in the background; it reloads on edits, so a brief 404 right after a change is normal).

