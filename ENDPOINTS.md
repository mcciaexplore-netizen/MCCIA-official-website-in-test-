# MCCIA Endpoints

All views live in `website/views.py`. URL routes live in `website/urls.py`.

## 1. Homepage
- **URL:** `GET /`  (route name `website:home`)
- **View:** `home`
- **Template:** `templates/website/home.html`
- **Reads:** nothing. The page is static content for now.
- **Response:** 200 HTML.
- **Errors:** none expected. An empty table renders an empty section.
- **Audit:** returns 200.

## 2. Newsletter subscribe
- **URL:** `POST /newsletter/subscribe/`  (route name `website:newsletter_subscribe`)
- **View:** `newsletter_subscribe`
- **Called from:** the footer form, via `static/js/main.js` using `fetch`.
- **Body (form-encoded):**

| Field | Required | Rule |
|---|---|---|
| name | yes | non-empty |
| organisation | no | |
| email | yes | valid email, unique (stored lowercase) |
| csrfmiddlewaretoken | yes | included in the form |

- **Responses (JSON):**
  - `201 {"ok": true, "message": "Subscribed."}`
  - `400 {"ok": false, "errors": {"email": "..."}}`
  - `405` for any method other than POST.
- **Writes:** one `NewsletterSubscriber` row.
- **Audit (tested):** invalid email returns 400, a valid new email returns 201, a duplicate returns 400, and GET returns 405.

## Not yet built (links are `#` placeholders)
Sign In, Membership, Events, Initiatives, Services, Media, About Us, Virtual Tour, and the search, language and font-size controls. Awaiting your page instructions.

## Stories data (part of `GET /`)
The homepage view passes `story_groups` to the template, which embeds it as JSON (`#story-data`) for the viewer.
- Source: `StoryGroup` ordered by `order`, with its `Story` rows where `is_active=True`, oldest first.
- Shape: `{id, title, cover, has_stories, stories: [{id, image, caption, link, created}]}`
- Post a story: `/admin` -> Story groups -> add a Story inline (or Stories -> Add). Uncheck `is_active` to remove it from the site.
- Seen-state is browser-local; the server stores none.

## 3. Virtual Tour: office grid
- **URL:** `GET /virtual-tour/`  (route name `website:virtual_tour`)
- **View:** `virtual_tour`
- **Template:** `templates/website/virtual_tour.html`
- **Reads:** all `Office` rows ordered by `order`.
- **Response:** 200 HTML. A card is clickable only when `has_tour` is true; otherwise it is shown greyed out.
- **Linked from:** the "Take a Virtual Tour" button on the homepage.
- **Audit:** 200 with the 8 imported offices.

## 4. Virtual Tour: 360 viewer for one office
- **URL:** `GET /virtual-tour/<slug>/`  (route name `website:office_tour`). Slugs: `sb-road`, `tilak-road`, `bhosari`, `hadapsar`, `mecf`, `cewe`.
- **View:** `office_tour`
- **Template:** `templates/website/office_tour.html` (no footer, full-height viewer)
- **Reads:** the `Office` (must have `has_tour=True`) and its `Panorama` rows ordered by `order`.
- **Embedded data (`#tour-data`):** `{"panoramas": [{"name", "image", "thumb", "book_url"}]}`.
- **Response:** 200 HTML. 404 when the slug does not exist or the office has no tour (for example `/virtual-tour/ahmednagar/`).
- **Behaviour (static/js/tour.js):** Pannellum 2.5.6 (loaded from cdnjs), equirectangular, slow auto-rotate, no on-screen controls, 1s fade-in. Thumbnails 4 per page with side arrows, Back / Next, an "n of N" button that opens an all-views grid, Esc closes the grid, left/right arrow keys change view. "Book Now" appears only when the view has a `book_url`.
- **Audit:** 200 for all six tours, 404 for the greyed-out office and for an unknown slug. Viewer rendered in a browser (Tilak Road).
- **Note:** "Book Now" links currently point to the existing site (`mcciapune.com/hallbookings/hall-booking-page/?hall_id=N`) because Hall Booking is not built yet.

## Models for the tour
- `Office`: name, slug, address, card_image, has_tour, order.
- `Panorama`: office, hall_name, image (2:1 equirectangular), thumbnail (auto-made 480x270 on save), book_url, order.
- Manage both in `/admin` (Offices -> add panoramas inline).

## 5. Membership

### `GET /membership/`  (name: `website:membership`, view: `views.membership`)
"Why become a member?" page.
- **Params:** none.
- **Context:** `testimonials` - active `Testimonial` rows ordered by `order`, `id` (fields: quote, name, designation, photo (optional)).
- **Response:** 200 HTML (`templates/website/membership.html`).
- **Model `Testimonial`:** quote, name, designation, photo (ImageField, optional - grey circle shown when empty), is_active, order. Managed in `/admin`.
- **Seed:** `python manage.py seed_testimonials` creates the 6 placeholder testimonials from the design (only if none exist).
- **Not wired yet:** video play button, "How to become a member?" panel content, "Apply Now" (`#`).

## 6. Events

### `GET /events/`  (name: `website:events`, view: `views.events`)
Events listing with sidebar filters.
- **Query params (optional):** `location` - one of `S.B Road`, `Tilak Road`, `Bhosari`, `Hadapsar` (anything else is ignored); `interest` - an Interest name, e.g. `MSMEs`. Both can be combined.
- **Context:** `coming_week` (active events starting now to +7 days), `upcoming` (later than +7 days), `flagship` (active FlagshipEvent rows), `locations`, `interests`, `selected_location`, `selected_interest`. Past events are never shown. Empty sections show "No events found."
- **Response:** 200 HTML (`templates/website/events.html`, card partial `partials/event_card.html`).
- **Models:** `Event` (title, poster, start_at, end_time, location, venue, interests M2M, register_url, is_active), `Interest` (name), `FlagshipEvent` (title, image, link, order, is_active). All in `/admin`.
- **Seed:** `python manage.py seed_events` creates the 7 design placeholder events (dates relative to today) and 4 flagship tiles, only if none exist.
- **Not wired yet:** "Register" links to the event's `register_url`, or `#` when empty.

## 7. Initiatives

### `GET /initiatives/`  (name: `website:initiatives`, view: `views.initiatives`)
- **Params:** none. **Context:** `cards` - active `Initiative` rows in admin order (title, paragraphs, icon, link).
- **Response:** 200 HTML (`templates/website/initiatives.html`, shared partial `partials/info_cards.html`).
- **Model `Initiative`:** title, description (blank line = new paragraph), icon (ImageField), link ("MORE" target, blank = `#`), order, is_active. Managed in `/admin`.
- **Seed:** `python manage.py seed_cards` (13 cards from the design, only into an empty table).

## 8. About Us > Committees

### `GET /about-us/committees/`  (name: `website:committees`, view: `views.committees`)
- Same shape as Initiatives: context `cards` = active `Committee` rows; template `committees.html`; model `Committee` has the same fields as `Initiative`; `seed_cards` also creates the 14 design cards.
- Breadcrumb: HOME > ABOUT US > COMMITTEES ("About Us" is plain text - there is no About Us page yet).

## 9. About MCCIA

### `GET /about-us/`  (name: `website:about`, view: `views.about`)
- **Params:** none. **Context:** `milestones` - `Milestone` rows in admin order (year, title, photo).
- **Response:** 200 HTML (`templates/website/about.html`, script `static/js/about.js`).
- **Static copy** (intro, Inception, 90 Years Strong tagline, Guiding Pillars) lives in the template.
- **Model `Milestone`:** year, title (shown on the photo while selected), photo, order. Managed in `/admin`. `python manage.py seed_milestones` creates the 8 design years (1934, 1935, 1961, 1968, 1985, 1996, 2002, 2006).
- **Behaviour (client side):** clicking a year, a photo, or the arrows selects that milestone (photo un-tints, strip scrolls, timeline dot moves); the left arrow is disabled on the first year, the right on the last.

## 10. Vision and Mission

### `GET /about-us/vision-and-mission/`  (name: `website:vision_mission`, view: `views.vision_mission`)
- **Params:** none. **Context:** `vm` - the first `VisionMission` row (`vision_paragraphs`, `mission_items`) or `None`.
- **Response:** 200 HTML (`templates/website/vision_mission.html`, `static/css/vision.css`).
- **Model `VisionMission`:** `vision` (blank line = new paragraph), `mission` (one bullet per line). Edited in `/admin`. `python manage.py seed_vision_mission` creates the design text.
- The down arrow is an in-page link to the Mission card (`#mission`).

## 11. Services > Visa Recommendation
(Revised in Step 44: static criteria + office contacts in context; VisaContact no longer used.)

### `GET /services/visa-recommendation/`  (name: `website:visa_recommendation`, view: `views.visa_recommendation`)
- **Params:** none. **Context:** `contacts` - active `VisaContact` rows (name, email, topic) in admin order.
- **Response:** 200 HTML (`templates/website/visa_recommendation.html`, `static/css/visa.css`).
- **Static copy:** intro, charges (₹150 per Letter) and office hours are in the template.
- **CRITERIA accordion:** native `<details>`, no JS. Its body text was not in the design (collapsed), so it shows a placeholder line.
- **Model `VisaContact`:** name, email (mailto link), topic, order, is_active. `python manage.py seed_visa_contacts` creates the six design cards.
- Header: **Services** is now a dropdown listing Visa Recommendation.

## 12. Media > Past Events - PIBS

### `GET /media/past-events/pibs/`  (name: `website:past_events_pibs`, view: `views.past_events_pibs`)
- **Params:** none. **Context:** `reports` - active `PastEventReport` rows (title, cover, file) in admin order.
- **Response:** 200 HTML (`templates/website/past_events.html`, `static/css/past.css`).
- **Model `PastEventReport`:** title, cover image, optional `file` (PDF), order, is_active. The DOWNLOAD button downloads `file`; while no file is uploaded it is shown disabled. `python manage.py seed_past_events` creates PIBS 2020-2024.
- The intro paragraph is the Visa text exactly as in the design (looks like a copy-paste placeholder in Figma).

## 13. Media > Blogs

### `GET /media/blogs/`  (name: `website:blogs`, view: `views.blogs`)
- **Params:** none. **Context:** `blogs` - active `Blog` rows (title, image, `tag_list`, `date_label`, link) in admin order.
- **Response:** 200 HTML (`templates/website/blogs.html`, `static/css/blogs.css`).
- **Model `Blog`:** title, image, tags (comma-separated), published_on, link (optional; the card is a link only when set - no blog detail page designed yet), order, is_active. `date_label` renders "Feb 17, 2022" / "March 17, 2022". `python manage.py seed_blogs` creates the nine design cards.
- Header: **Media** is a dropdown listing Blogs and Past Events; **Past Events** opens a nested submenu holding PIBS (flyout on desktop, inline on mobile).

## 14. Services > Advisory

### `GET /services/advisory/`  (name: `website:advisory`, view: `views.advisory`)
- **Params:** none. **Context:** `contacts` - active `AdvisoryContact` rows (name, email, topic) in admin order.
- **Response:** 200 HTML (`templates/website/advisory.html`; shares `visa.css` and the `partials/contact_cards.html` card grid with Visa Recommendation).
- **Models:** `AdvisoryContact` and `VisaContact` now both extend the abstract `ContactCard` (same fields). `python manage.py seed_advisory` creates the six design cards.
- The card grid sits in a scroll area (two rows visible, grey scrollbar appears when more cards are added). Header: Services dropdown now lists **Advisory** and **Visa Recommendation**.

## 15. About Us > Past Presidents

### `GET /about-us/past-presidents/`  (name: `website:past_presidents`, view: `views.past_presidents`)
- **Params:** none. **Context:** `presidents` - active `PastPresident` rows (name, term, photo) in admin order, most recent first.
- **Response:** 200 HTML (`templates/website/past_presidents.html`, `static/css/presidents.css`).
- **Model `PastPresident`:** name, term (free text, e.g. "2018 - 2020"), photo (optional), order, is_active. A card without a photo shows just the navy fade. `python manage.py seed_presidents` creates the nine design cards (photos for the first three only).
- Breadcrumb reads HOME > ABOUT US > OUR EXECUTIVE BOARD, exactly as in the design. Header: About Us dropdown now lists **Past Presidents**.

## 16. About Us > Executive Committee

### `GET /about-us/executive-committee/`  (name: `website:executive_committee`, view: `views.executive_committee`)
- **Params:** none. **Context:** none. **Response:** 200 HTML (`templates/website/executive_committee.html`, `static/css/exec.css`).
- Static page: banner "ELECTED AND CO-OPTED MEMBERS" (MEMBERS in green), intro paragraph (text exactly as in the design - it is the Library paragraph, apparently a placeholder), and one large empty grey panel. The design supplies no content for the panel, so none was added; no model yet.
- Header: About Us dropdown now lists **Executive Committee**.

## 17. Library

### `GET /library/`  (name: `website:library`, view: `views.library`)
- **Params:** none. **Context:** `stats` - `LibraryStat` rows (count, label); `categories` - active `LibraryCategory` rows (name), both in admin order.
- **Response:** 200 HTML (`templates/website/library.html`, `static/css/library.css`; reuses `visa.css` for the contact card).
- **Static copy** in the template: intro, visit note, contact card (Mrs. Anuja Deshpande) and the MCCIA Library address.
- **Models:** `LibraryStat` (count, label, order), `LibraryCategory` (name, order, is_active). `python manage.py seed_library` creates 6000 Books / 100 Periodicals / 515 Reports and the seven categories.
- Category buttons are not links: no category pages were designed.
- Header: new top-level **Library** link (after Initiatives).

## 18. Committee pages

### `GET /about-us/committees/<slug>/`  (name: `website:committee_detail`, view: `views.committee_detail`)
- **Params:** `slug` (e.g. `agriculture`, `defence`, `hr-ir`). Unknown or inactive slug returns **404**.
- **Context:** `committee` (title, `description` = intro paragraph, `activity_list`, `achievement_list`, `title_split` for the banner), `members` (the committee's `CommitteeMember` rows), `menu` (all active committees with `in_menu`, by `menu_order`).
- **Response:** 200 HTML (`templates/website/committee_detail.html`, `static/css/committee.css`, `static/js/committee.js`). The layout is identical for every committee; only title, members, intro, activities and achievements change.
- **Layout:** left side list ("Committees" heading collapses/expands it; the selected option is navy with a small green animated arrow; list scrolls), right side: member cards, intro, "Following Activities..." accordion (open by default) and "Achievements" accordion (closed). An empty accordion shows "Details will be updated shortly."
- **Model changes:** `Committee` gains `slug` (auto from title), `menu_order`, `in_cards` (show on the Committees page), `in_menu` (show in the side list), `activities`, `achievements` (one bullet per line). New `CommitteeMember` (committee, name, email, designation, order), edited inline on the committee in `/admin`.
- **Seed:** `python manage.py seed_committee_details` sets slugs and side-list order, adds Foreign Trade and Higher Education & Skil Development (side list only, not cards; MSME is a card but not in the side list, as in the two designs), and fills Agriculture (2 members, 5 activities).
- The **MORE** link on each Committees card now opens its page (a `link` set in admin still wins).

## 19. Services > Members Lounge Booking

### `GET /services/members-lounge-booking/`  (name: `website:lounge_booking`, view: `views.lounge_booking`)
- **Query params (optional):** `location` - one of `S.B Road`, `Tilak Road`, `Bhosari`, `Hadapsar`; clicking the selected location again clears the filter. An unknown value is ignored.
- **Context:** `lounges` (active `Lounge` rows, filtered), `locations`, `selected_location`, `notices` (active `LoungeNotice` rows).
- **Response:** 200 HTML (`templates/website/lounge_booking.html`, `static/css/lounge.css`, `static/js/lounge.js`). No match shows "No lounges found for this location."
- **Models:** `Lounge` (name, tag, photo, location, address, rental, phone, contact_name, booked_others, book_url, order, is_active) and `LoungeNotice` (text, order, is_active), both in `/admin`. `python manage.py seed_lounges` creates the four design cards and the first notice.
- **UI:** scrolling red notice bar (pauses on hover; static with reduced-motion), left FILTER with a collapsible "By Location" list, 2-column lounge cards, BOOK button (links to `book_url`; `#` until a booking flow exists).
- Header: Services dropdown now lists **Advisory**, **Members Lounge Booking**, **Visa Recommendation**.

## 20. Media > Past Events

### `GET /media/past-events/`  (name: `website:past_events`, view: `views.past_events`)
- **Params:** none. **Context:** `categories` - active `PastEventCategory` rows (title, image, link) in admin order.
- **Response:** 200 HTML (`templates/website/past_events_list.html`, `static/css/pastlist.css`).
- **Model `PastEventCategory`:** title, image (optional), link (blank = card not clickable), order, is_active. `python manage.py seed_past_events_list` creates the nine design cards; only **PIBS** links anywhere (`/media/past-events/pibs/`), the others have no page designed yet.
- Header: Media > Past Events submenu now lists **All Past Events** and **PIBS**.

## 21. Events (revised) - GET /events/
Query: location (repeatable), interest (repeatable), program (one), month (YYYY-MM). Returns 200 HTML; unknown values are ignored. Context: events, locations/interests/programs/months (value, label, checked, count), filters_active. Past events never listed.

## 22. Advisory - GET /services/advisory/
Context: contacts (active AdvisoryContact rows). 200 HTML.

## 23. Members Lounge Booking - GET /services/members-lounge-booking/
Optional ?location=<S.B Road|Tilak Road|Bhosari|Hadapsar>. Context: lounges. 200 HTML.

## 24. Studio Booking - GET /services/studio-booking/
Context: studios (active Studio rows). 200 HTML.

## 25. Certificate of Origin - GET /services/certificate-of-origin/
Static context: steps, documents (label, kind, url), contacts (office, people). 200 HTML.

## 26. Library (revised) - GET /library/
Context: stats (LibraryStat), categories (LibraryCategory). 200 HTML.

## 27. Agriculture Export Facilitation Centre - GET /services/agri-export-facilitation-center/
Static context: slides, mission, topics. 200 HTML.

## 28. Sustainability Desk - GET /services/sustainability-desk/
Static context: help_points, why_points, value_points, faqs. 200 HTML.

## 29. Visitor - GET /services/visitor/
Context: branches, purposes (placeholders). Client-side flow only; no POST endpoint yet. 200 HTML.

## 30. Auto Cluster - GET /initiatives/auto-cluster/
Static context: services (title + images). 200 HTML.

## 31. MSME Helpline and Electronic Cluster
| Method | URL | View | Notes |
|---|---|---|---|
| GET | /initiatives/msme-helpline/ | msme_helpline | 200 HTML. Context: domains, publications, domain_choices |
| POST | /initiatives/msme-helpline/connect/ | msme_connect | Form fields: name*, company, phone* (10-15 digits), domain (list), preferred_date (YYYY-MM-DD, no Sundays), preferred_time (HH:MM), concern. 201 `{"ok":true,"message":...}`; 400 `{"ok":false,"errors":{field:msg}}`; CSRF required. 2nd/4th/5th Saturdays and holidays are not validated (no holiday list). |
| GET | /initiatives/electronic-cluster/ | electronic_cluster | 200 HTML, static |

## 32. Mfg Lean Transfer
GET /initiatives/mfg-lean-transfer/ - view `mfg_lean_transfer`, 200 HTML. Context: clusters (name, companies), total. Static, no forms.

## 33. CEWE
GET /initiatives/cewe/ - view `cewe`, 200 HTML. Static context: space, support, services, contacts. No forms.

## 34. Technology Transfer
GET /initiatives/technology-transfer/ - view `technology_transfer`, 200 HTML. Static context (objectives, activities, projects, technologies, committee). No forms.

## 35. PIBS 2027
GET /initiatives/pibs/ - view `pibs`, 200 HTML. Static context: about, opportunities, highlights, stats, value_points, carousel, videos, tiers, deliverables, contacts, brochure, report. No forms. Also: technology_transfer (section 34) now has a `technologies` list of {title, url} with PDF links.

## 36. Awards
| Method | URL | View | Notes |
|---|---|---|---|
| GET | /awards/ | awards | Landing page, 200 HTML. Static context from website/data/awards.json |
| GET | /awards/<award-slug>/ | award_page | One of 9 award pages (slugs in document.md Step 68), 200 HTML; 404 otherwise |
| GET | /awards/<form-slug>/ | award_page -> award_form | The award's nomination form, 200 HTML (e.g. gs-parkhe-award-form) |
| POST | /awards/<form-slug>/ | award_page -> award_form | multipart form; fields defined in website/data/award_forms.json. 201 `{"ok":true,"message"}`; 400 `{"ok":false,"errors":{field:message}}` for missing required fields, bad e-mail/mobile/fax format, invalid choice, file not pdf/doc/docx/xls/xlsx/jpg/png or over 5 MB. CSRF required. Saves an `AwardNomination` row (admin) and any upload to media/awards/nominations/ |

## 37-39. Expos, PPCR, GCC
GET /stallbookings/pune-expo-page/ (pune_expo), GET /stallbookings/defence-expo-page/ (defence_expo), GET /initiatives/ppcr/ (ppcr), GET /initiatives/gcc/ (gcc). All 200 HTML, static context, no forms.

## 40. Fellowship
GET /initiatives/careers/ - view `fellowship`, 200 HTML, static context (poster alt text, about_pdf, apply_url, query_email). No forms. (Same address as the live page.)

## 41. Pune AFC
GET /initiatives/puneafc/ - view `pune_afc`, 200 HTML, static context (context, about, objectives, parts, contacts). No forms.

## 42. MCCIA Blog
GET /publications/mccia-blog/ - view `mccia_blog`, 200 HTML. Context: posts (32; title, tags, date, url) from website/data/blog_posts.json. No forms.

## 43. Sampada
GET /publications/publication-sampada/ - view `sampada`, 200 HTML. Context: issues (65; label, url, image) from website/data/sampada.json. No forms.

## 44. Annual Report
GET /publications/publication-annual-report/ - view `annual_report`, 200 HTML. Context: reports (7; label, PDF url, cover image) from website/data/annual_reports.json. No forms.

## 45. Publications
GET /publications/other-publication-landing/ - view `publications`, 200 HTML. Context: items (37; label, PDF url, cover image) from website/data/publications.json. No forms.

## 46. Government Updates
GET /mcciamedia/government-updates/ - view `government_updates`, 200 HTML. Context: sections (2; title and rows of date, title, url) from website/data/government_updates.json. No forms.

## Digital Directory
- **URL:** `GET /initiatives/digital-directory-landing-page/`  (name `website:digital_directory`, view `digital_directory`, template `digital_directory.html`)
- **Context:** `directories` - 2 cards (Energy Auditing Firm, IT Directory), local cover images in `static/img/dd/`, links to the live directory search (not built here). 200 HTML.

## Book a Hall
- `GET /hallbookings/hall-landing-page/` (`website:hall_landing`, view `hall_landing`, `hall_landing.html`): 25 halls from `website/data/halls.json` (copied from the live page, images in `static/img/halls/`). Location and room-type filters run in the browser (`static/js/halls.js`). Each "Book" opens the hall page.
- `GET /hallbookings/hall-booking-page/?hall_id=N` (`website:hall_booking`, view `hall_booking`, `hall_booking.html`): date and time pickers, 360 view (Pannellum; the hall's own panorama, else another panorama of the same office, else the hall photo), included and paid facilities, rental by 2/4/8 hrs, computed booking charges (weekend +25%, GST 18%). 404 for an unknown or missing `hall_id`. Nothing is saved; Continue only confirms on screen.
- Virtual Tour "Book Now" buttons now open this page instead of the live site. Header: Services > Book a Hall.
- **Book a Hall update:** the listing takes the live site's `?location_id=1|2|3|4|6` and `?seating_style_id=0|1|2|3` to preselect the filters, and updates the address as filters change. Each hall page loads that hall's own 360 photo (same file as the live page, in `media/HallImage/`). Halls 47, 48 and 41 have no 360 photo on the live site, so they show the flat photo with a note.

## AI Studio
- **URL:** `GET /initiatives/ai-studio/`  (name `website:ai_studio`, view `ai_studio`, template `ai_studio.html`, CSS `static/css/aistudio.css`, JS `static/js/aistudio.js`). Header: Initiatives > AI Studio.
- **Context (static, in the view):** `stats` (4 hero counters), `timeline`, `steps`, `offerings` (3 cards), `programs` (2), `impact` (2 groups), `stories` (6 MSME cards), `insights` (4), `before` / `after`, `faqs` (5), `book_url` (external booking site, new tab), `contact` (email). Images in `static/img/aistudio/`.
- **Behaviour:** counters count up on scroll (no-JS and reduced-motion show the final numbers); FAQs are `<details>`; no database or POST. 200 HTML.

## Committees (update)
- `GET /about-us/committees/<slug>/` (`website:committee_detail`): now shows the 15 committees of the live site, in the live menu order. New admin fields on a committee: `activities_title`, `achievements_title` (list headings); a list with no bullets is hidden. Committee contacts' `email` is optional (mail link hidden when empty). Added Chemical & Pharma; Infrastructure and MSME stay as cards but are out of the menus. The Committees cards page still shows the 14 cards of the design.
