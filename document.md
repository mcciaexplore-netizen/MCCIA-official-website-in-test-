# MCCIA Frontend Rebuild: Change Log

Every step taken in this project is recorded here.

## Ground rules (from the project owner)
1. Look professional and simple. Nothing that feels AI-generated.
2. Audit every component and feature end to end.
3. Add nothing without asking first.
4. Document every endpoint end to end.
5. Backend is Django, using the MVT (Model-View-Template) pattern. For now, write all the view functions.
6. The Figma design is the strict guardrail. No change of plan.
7. Every component must be fully responsive.
8. Update this file at every step.

## Change log

### Step 0: Project setup
- Created this document.md. No code written yet.
- Reference given: homepage screenshot (header, hero, latest updates, highlights, stats, services, members, membership CTA, virtual tour/map, footer).
- Waiting on: page-by-page placement instructions and the Figma design.

### Step 1: Django scaffold and homepage (built from the screenshot only, NOT Figma)
- Environment: Python venv in `.venv`, Django 6.1.3, Pillow (for ImageField). Dependencies are in `requirements.txt`.
- Project `config/` and app `website/` created. Settings changes: app registered, `templates/` and `static/` dirs, timezone Asia/Kolkata, media settings.
- Models (`website/models.py`): LatestUpdate, Highlight, Stat, Service, Member, NewsletterSubscriber. One per homepage section. Registered in admin.
- Views (`website/views.py`): `home`, `newsletter_subscribe`. See ENDPOINTS.md.
- Templates: `base.html`, `home.html`, partials `header.html` and `footer.html`.
- Static: `css/main.css` (breakpoints 992px, 768px, 480px), `js/main.js` (mobile menu, newsletter fetch).
- Migrations created and applied.
- Tested: homepage returns 200, and the newsletter endpoint behaves as documented.
- Known gaps:
  - No Figma yet, so colours, fonts, spacing and the hero/updates images are approximations. The first Figma pass will restyle them.
  - No sample data. Sections are empty until content is added in `/admin` (no superuser created yet).
  - The nav links, the search/language/font-size controls and the map are placeholders.
  - Visual responsive check in a browser not done yet.

### Step 2: Homepage rebuilt to match the PNG export (1440px design)
- Cropped real assets out of the PNG into `static/img/` with Pillow: hero photos, summit banner, highlight circles, member tiles, handshake photo, map, stats background, logos. Icons (services, stats, chat) were converted to transparent white glyphs.
- Rewrote `base.html`, `home.html`, `partials/header.html`, `partials/footer.html`, `css/main.css` and `js/main.js` to follow the PNG section by section: header, hero, "We Analyze.", latest updates, highlights, stats, services, members, join, virtual tour, footer.
- Colours were sampled from the PNG. Font is Poppins from Google Fonts (a guess; the Figma font is unknown).
- Working controls: mobile menu, A-/A/A+ text size, highlight and member carousel arrows, newsletter form.
- Removed the content models (LatestUpdate, Highlight, Stat, Service, Member). Homepage content is static, as in the design. Only NewsletterSubscriber remains. Migrations were reset (`db.sqlite3` recreated; it only held test data).
- Header "Home" icon, hamburger, search, social icons and arrows are inline SVG. The font-size pills, Marathi and Sign In buttons are real HTML.
- Responsive breakpoints: 1360, 1100, 768, 520 px.
- Known gaps:
  - Colours and spacing were measured from a screenshot, not Figma. Expect small differences.
  - The hero's left photo is reconstructed from the visible top strip (the card covered the rest of it).
  - The stats background is a thin strip of the crowd photo under a grey overlay.
  - The last member tile is a partial crop (the arrow button covered part of it in the PNG).
  - The nav links, Sign In, Marathi switch, search and Virtual Tour are placeholders until you give page instructions.
  - A true phone-width browser check is still pending. Headless Edge can't go below about 500px.

### Step 3: Stories section, Marathi removed
- Removed the Marathi language button from the header.
- "Highlights of MCCIA" is now an Instagram-style stories row.
  - Models `StoryGroup` (the circle) and `Story` (a slide: image, caption, optional link, is_active, created_at). Both are managed in `/admin`; stories are added inline on the group.
  - The ring is green when the group has active stories the visitor has not seen. It turns grey once seen (tracked per browser in localStorage) and is plain grey with no click action when a group has no active stories.
  - Clicking opens a full-screen viewer: progress bars, 5s per slide, tap/arrow keys for prev/next, Esc to close, hold to pause, auto-continues to the next group.
  - The row auto-scrolls continuously toward the arrow direction (rightward/next) at 40px/s x 1.25 = 50px/s, looping seamlessly. It pauses on hover, keyboard focus, touch and while the viewer is open, and is off with prefers-reduced-motion. The arrow button jumps forward.
- New command `python manage.py seed_stories` creates the six demo groups from images in static/img. Replace them from /admin.
- `home` view now passes `story_groups` (see ENDPOINTS.md). No new URL endpoints.
- Not done: no 24h expiry (admin toggles is_active instead), no admin user created yet.

### Step 4: Stories row no longer auto-moves
- Removed the auto-scroll and the looping clones. The row now only moves when the arrow is clicked (or the visitor swipes/scrolls). The arrow scrolls forward by 60% of the row width and returns to the start at the end.

### Step 5: Stories arrow hides at the end
- The stories arrow no longer wraps back to the start. It disappears once the last story is fully in view (and stays hidden if all stories already fit). It reappears if the row is scrolled back. Members arrow is unchanged.

### Step 6: "We Analyze." and Latest Updates matched to the supplied close-up
- Source: the 1140x385 crop supplied by the owner (taken at a 1440px viewport). I compared a 1440px render against it.
- Font for the tagline and the "LATEST UPDATES" heading is now Montserrat (700), loaded from Google Fonts in `base.html`. The rest of the site is still Poppins. The owner should confirm the site-wide font.
- Tagline: 62px, right gap 64px, chat icon replaced with the real green/navy icon cropped from the supplied image (50px).
- Latest Updates: the textured facade backgrounds on both panels are cropped from the supplied image and used as `cover` backgrounds. They come from a ~100px-tall strip, so they are blurry at 304px tall, which suits a soft texture.

### Step 7: Members arrow behaves like the stories arrow
- The members arrow no longer wraps back to the start. It scrolls forward by 60% of the row and disappears once the last member is fully in view; it reappears if the row is scrolled back.

### Step 8: A-/A/A+ text size control removed
- Removed the control from the header, with its CSS and JS. The header (logo, nav, search, Sign In) stays fixed to the top of the viewport on every screen size (`position: fixed`).

### Step 9: Stats background replaced
- "Driving Results, Making a Difference" background is now the supplied `stats-bg.png` (2880x640). It is black at 45% opacity, so over the white page it renders as flat grey (#8c8c8c). The earlier crowd-photo strip and my extra grey overlay were removed. The green accent bars are unchanged.
- To show the crowd photo behind it, the raw photo is needed; the PNG would then sit on top as the overlay.

### Step 10: Stats section rebuilt from the supplied full-section screenshot; site font -> Montserrat
- `stats-bg.jpg`: the real crowd photo (with the grey overlay baked in), taken from the supplied screenshot. The baked-in text, icons and glass panel were removed with OpenCV inpainting; the glass panel area is intentionally smooth, like the blurred glass in the design. The earlier flat grey PNG was removed.
- Stat icons are now navy (#00487c) on transparent, cut from the same screenshot.
- The whole site now uses Montserrat (400-700); both supplied close-ups are Montserrat. Poppins is no longer loaded. Stats text sizes were retuned (heading 30px/600, copy 17px/700, numbers 30px/700, labels 18px/400).
- Fixed: the Latest Updates right-panel texture crop had accidentally included a copy of the heading; it now uses a clean region.

### Step 11: Fix pass (issues found while checking)
- Phone layout: "We Analyze." was overlapped by the Latest Updates banner (fixed height too small). The tagline now sizes to its content on phones.
- Service icons had faint square boxes around them. Re-cut with a local-background threshold, so they are clean white shapes. Stat icons were re-cut the same way (keyed on blue) in Step 10.
- Checked in a browser at 496px (smallest width this test browser allows): no sideways page overflow, all sections stack correctly. A true 390px device check is still pending.

### Step 12: Stats background = supplied crowd photo
- `stats-bg.jpg` is now the supplied 1126x640 crowd photo (replaces the inpainted crop). The Figma overlay (black, 45%) is applied in CSS on top of it, as in the design, so the washed white top of the photo shows as #8c8c8c grey. Position: `center 55%`, `cover`.

### Step 13: Services background
- The right side of the Services section (and the area below the heading on tablet/phone) now uses the supplied `services-bg.jpg` (2042x1088), `cover`, with a light dark-blue tint (rgba 0,40,75 at 45%) so the white tile text stays readable. The left blue panel (420px) is unchanged.

### Step 14: New navigation bar
- Header replaced to match the supplied nav image: white bar, logo left, one light (#f8f9fa) strip with MEMBERSHIP, EVENTS, SERVICES v, INITIATIVES v, MEDIA v, ABOUT US v and a divider, then a LOGIN pill (#006bb6, with shadow). Chevrons are thin CSS chevrons.
- Removed from the old header: search icon, home icon, extra hamburger menu icon, and the SIGN IN pill (now LOGIN). Header height 84px desktop, 72px tablet/phone; the header is still fixed to the top.
- Nav text uses Noto Sans 500 (the supplied image does not look like Montserrat); everything else stays Montserrat. Please confirm the font.
- Logo re-cut from the new image (higher resolution, transparent background).
- Tablet/phone (up to 1100px): links collapse into a hamburger dropdown; LOGIN stays visible next to it.
- Links are still `#` placeholders. Dropdown menus for SERVICES / INITIATIVES / MEDIA / ABOUT US are not built (waiting for the page list).

### Step 15: Hero fills the space under the header
- Removed the white gap under the header. The hero now starts directly below the fixed header (84px desktop, 72px tablet/phone) and is 508px tall, so its bottom edge stays where it was.
- Rebuilt `hero-left.jpg` (top and bottom strips of the original photo, middle hidden under the card) and cleaned `hero-mid.jpg` (the baked-in blue card ghost was removed by mirroring the neighbouring field). Bottom 10px of the middle and right photos trimmed to drop a white sliver.
- The left photo is still reconstructed from partial pixels. The original three photos from Figma would be sharper.

### Step 16: Virtual tour background
- The "Step Inside, Virtually. Explore Our Offices!" panel now uses the supplied glass-facade image (`tour-bg.jpg`) as its background, `cover`, under a navy tint (rgba 28,52,100 at 86%) so the pale image reads as the design's dark blue and the white text stays legible.

### Step 17: Virtual Tour (replicated from mcciapune.com/hallbookings/virtual-tour/)
- Reverse-engineered the original: it is not a video. It is a 360-degree photo viewer built on Pannellum 2.5.6 (equirectangular JPGs, one per hall). The grid page lists office cards; each opens a full-screen viewer with the hall name, an optional Book Now button, a 4-per-page thumbnail strip, Back / "n of N" / Next controls and an all-views modal.
- Built the same in our Django app: models `Office` and `Panorama`, views `virtual_tour` and `office_tour`, templates `virtual_tour.html` and `office_tour.html`, `static/css/tour.css`, `static/js/tour.js`. `base.html` gained `extra_head`, `footer` and `extra_js` blocks (the viewer page hides the footer).
- "Take a Virtual Tour" on the homepage now opens `/virtual-tour/`.
- Data: `python manage.py import_virtual_tour` (data in `website/management/commands/virtual_tour_data.json`) downloaded 8 office card photos and 49 panoramas (77 MB) from the existing site into `media/virtual_tour/`. Thumbnails are generated automatically so the strip does not load full panoramas.
- Differences from the original:
  - Two entries on the Hadapsar tour (Hall No- 2.1, Hall no 3.1) have no image on the original site, so they were skipped (4 of 6 imported).
  - The first and last S.B. Road views link to a generic booking page on the original, so they have no Book Now button.
  - "View In Map" is a placeholder (the map page is not built).
  - Book Now links go to the existing mcciapune.com booking pages for now.
  - Auto-rotate resumes 5 seconds after the visitor stops dragging (the original resumes almost immediately).
- Not done: the media folder is local only. For deployment, media files must be served by the web server or object storage.

### Step 18: Membership page (`/membership/`)
- Built from the supplied Figma: page banner ("WHY BECOME A MEMBER ?" with HOME > MEMBERSHIP breadcrumb, glass-facade image under a blue tint), intro line with back arrow and green rule, blue "Why become a member of MCCIA?" video prompt, "How to become a member?" expandable bar, APPLY NOW button, TESTIMONIALS heading and a 3x2 grid of testimonial cards. Header and footer are the existing ones (the design's old header with search / A- A A+ / Marathi was not used, per earlier decisions).
- Backend: model `Testimonial` (migration 0004), view `membership`, URL `/membership/`, admin registration, `seed_testimonials` command. The header "Membership" link now points to it.
- Files: `templates/website/membership.html`, `static/css/membership.css`.
- Responsive: 3 columns (desktop), 2 (<=1100px), 1 (<=768px); checked at 1440 and ~500px.
- Placeholders awaiting content: video (play button does nothing), body of "How to become a member?" (opens empty), Apply Now link (`#`), testimonial photos (grey circles), real testimonial texts (design placeholder repeated 6 times).

### Step 19: Events page (`/events/`)
- Built from the supplied Figma: title banner ("EVENTS", NTS in green) with breadcrumb, left filter sidebar (back button, FILTER, By Location list, By Area Of Interest), "In the coming week" 3-card grid, "Upcoming Events" carousel and "Our Flagship Events" tile carousel (green arrow hides at the end, same behaviour as the homepage carousels). Event card: poster, title, interest tags, date/time with calendar icon, venue with pin icon, Register button.
- Backend: models `Interest`, `Event`, `FlagshipEvent` (migration 0005), view `events`, URL `/events/`, admin, `seed_events` command (poster images cropped from the design are in `website/management/commands/seed_data/`). Header "Events" link now points to the page.
- Filters work through the query string (`?location=` / `?interest=`); clicking the selected item again clears it. Coming week and Upcoming are worked out from the event date, so they stay correct over time.
- Shared styles for the inner-page banner, page width and back button moved into `static/css/page.css` (Membership now uses it too); Events styles in `static/css/events.css`.
- Responsive: cards 3 -> 2 -> 1 columns; sidebar becomes a block above the content on tablet/phone; carousels scroll sideways. Checked at 1440 and ~500px.
- The list of "Area of Interest" options is generated from the interests used by events (the design only shows it collapsed). Please confirm the real list.

### Step 20: Initiatives page (`/initiatives/`) and About Us > Committees (`/about-us/committees/`)
- Both pages built from the two supplied Figma exports: title banner (INITIATIVES / COMMITTEES with the green tail), round back button, and a 3-column grid of light-blue cards (icon, uppercase title, description, MORE ->). 13 initiative cards and 14 committee cards.
- Icons were extracted from the PNGs (navy glyphs on transparent, original 2x size) into `website/management/commands/seed_data/` and loaded into the database by `python manage.py seed_cards`.
- Backend: abstract model `InfoCard` -> `Initiative` and `Committee` (migration 0006), views `initiatives` and `committees`, admin, shared partial `partials/info_cards.html`, shared stylesheet `static/css/cards.css`. Header "Initiatives" link now points to `/initiatives/`.
- Per-page spacing (grid width, gaps, space under the banner) follows each Figma export, which differ slightly between the two pages.
- Banner green tail is now a shared `.split` style in `page.css` (Events updated to use it).
- Responsive: 3 columns -> 2 (<=1100px) -> 1 (<=640px); checked at 1440 and ~500px.
- Design annotations NOT reproduced: red text on Digital Directory, PIBS (Initiatives) and Corporate Legislation (Committees), and the red outline around the Awards text. They look like designer review marks, so the text is shown in the normal colour. Several cards reuse placeholder descriptions from the design (e.g. Digital Directory repeats the MSME Facilitation Desk text) and need real copy.
- "MORE" links are `#` until the detail pages exist. The About Us dropdown is not built, so Committees is reachable by URL only.

### Step 21: About Us dropdown (Committees)
- The header "About Us" item now opens a small dropdown with one entry, **Committees** (`/about-us/committees/`). Desktop: opens on hover or click, closes on outside click or Esc. Tablet/phone: tap "About Us" inside the hamburger menu to expand it.
- Only Committees is listed because it is the only About Us page designed so far. Services, Initiatives and Media dropdowns are still not built (their carets are decorative).
- Files: `templates/website/partials/header.html`, `static/css/main.css` (`.nav-item`, `.sub`), `static/js/main.js`.

### Step 22: Cache-busting for CSS/JS
- The About Us dropdown (Step 21) was verified with real clicks (desktop and phone width), but a browser that had cached the old `main.js` would show a dead "About Us" link. All stylesheet/script links now carry `?v=<file modification time>` (context processor `website/context_processors.py`, variable `asset_v`), so any change is picked up on a normal reload; no hard refresh needed from now on.

### Step 23: About MCCIA page (`/about-us/`, About Us > About MCCIA)
- Built from the supplied Figma: banner + breadcrumb (HOME > ABOUT US > ABOUT MCCIA), intro line, INCEPTION band, "90 Years Strong" banner, "Milestones of MCCIA" photo strip with year timeline, and the Guiding Pillars text.
- "90 Years Strong": the blue texture, glass card, "90" mark and bubbles are one picture (`years-bg.jpg`, the design's own pixels with the text removed); the heading, green underline, quote mark and tagline are live text positioned in proportion to the banner width, so it scales exactly like the design down to tablet. On phones it becomes a stacked layout (logo tile, heading, tagline over the bubbles).
- Milestones: model `Milestone` (migration 0007), `seed_milestones` command, `static/js/about.js`. The active photo shows untinted with its year and title; other photos carry the navy tint. Photos for 1935 and 1961 only existed tinted in the design, so they were converted back to grey; 1968-2006 have no photos yet (plain blue tiles).
- Header: About Us dropdown now lists **About MCCIA** and **Committees**.
- Shared intro style (`.mb-intro`) moved to `page.css`; its text size corrected to 20px, which also fixes the Membership intro wrapping.
- Design text kept verbatim, including "growthbecame" (missing space) and "86 years" next to "90 years strong" - please confirm the copy.
- Responsive: checked at 1440 and ~420px.

### Step 24: Vision and Mission page (`/about-us/vision-and-mission/`)
- Built from the supplied Figma: banner + breadcrumb (HOME > ABOUT US > VISION AND MISSION, "ION" in green), back button, a navy-to-green bordered frame holding the VISION card (full colour, eye icon, navy accent bar), a down-arrow, and the faded MISSION card (green accent bar, people icon, grey bullet list).
- Icons were extracted from the PNG (`static/img/vm-vision.png`, `vm-mission.png`); colours sampled from the design.
- Backend: model `VisionMission` (migration 0008), view `vision_mission`, admin, `seed_vision_mission`. Header About Us dropdown now lists About MCCIA, Vision and Mission, Committees.
- IMPORTANT differences: the Figma export is clipped on the right (card text runs off the 1440 canvas), so the frame/cards are fitted symmetrically inside the page and the text wraps within them (more lines than the export suggests). The Vision text is cut off in the export at "environme", "shinir" and "progres": reconstructed as "environment", "shining", "progress,". "resourceutilisation" (missing space) is kept as in the design.
- The Mission card is shown faded as in the design; no switching behaviour was designed, so none was added.
- Responsive: checked at 1440 and ~420px.

### Step 25: Services > Visa Recommendation (`/services/visa-recommendation/`)
- Built from the supplied Figma: banner (title with green tail), back button + intro, shaded note box with ₹150 charge, office hours with clock icon, CRITERIA accordion (+ icon), 3-column grid of six contact cards.
- Backend: model `VisaContact` (migration 0009), view, admin, `seed_visa_contacts`. Header **Services** became a dropdown (Visa Recommendation).
- Note: the CRITERIA body is not in the design (collapsed), so it holds a placeholder sentence - please supply the real criteria. Responsive: 3 columns > 2 (<=1100px) > 1 (<=768px).

### Step 26: Media > Past Events - PIBS (`/media/past-events/pibs/`)
- Built from the supplied Figma: banner (title white / green "TS" / white), intro, grid of five report cards with cover, title and DOWNLOAD button.
- Backend: model `PastEventReport` (migration 0010), view, admin, `seed_past_events`. The Download button is disabled until a PDF is uploaded in admin.
- Cover image is now the real PIBS cover cropped from the Past Events design (Step 35).

### Step 27: Media > Blogs (`/media/blogs/`)
- Built from the supplied Figma: banner (title white / green "DIA -" / white), 3-column grid of nine blog cards (image, centred title, navy tag chips, date at bottom right).
- Backend: model `Blog` (migration 0011), view, admin, `seed_blogs`. Header **Media** became a dropdown (Blogs, Past Events - PIBS).
- Blog images are cropped from the Figma PNG. Cards link nowhere until a `link` is set (no detail page designed). Responsive: 3 > 2 (<=1100px) > 1 (<=768px).

### Step 28: Past Events submenu
- Media dropdown now: Blogs, Past Events > PIBS. "Past Events" is a nested submenu (hover/click flyout on desktop, inline expand on mobile); PIBS links to `/media/past-events/pibs/`. Added `.sub-item`/`.sub2` styles in main.css and the toggle in main.js.

### Step 29: Services > Advisory (`/services/advisory/`)
- Built from the supplied Figma: banner (ADVIS white / ORY green), intro with back button, six contact cards in a scroll area with a grey scrollbar track.
- Backend: abstract `ContactCard` model (VisaContact refactored onto it, no schema change), new `AdvisoryContact` (migration 0012), view, admin, `seed_advisory`, shared card partial. Services dropdown: Advisory, Visa Recommendation.
- The design shows the same six contacts as Visa Recommendation, so the same data was seeded; edit in admin. The scrollbar only appears when there are more than two rows. Responsive: 3 > 2 > 1 columns; scroll area becomes a normal list on phones.

### Step 30: About Us > Past Presidents (`/about-us/past-presidents/`)
- Built from the supplied Figma: banner (title with green "DENTS"), back button, 3-column grid of nine president cards (photo fading into a navy gradient, name and term at the bottom).
- Backend: model `PastPresident` (migration 0013), view, admin, `seed_presidents`; About Us dropdown now has Past Presidents.
- The design has photos only for the first three (the rest are blank in the export), so the other six show the empty gradient card; upload photos in admin. Photos were cropped from the PNG with the bottom fade rebuilt in CSS. The breadcrumb says "Our Executive Board" as in the design - please confirm. Responsive: 3 > 2 > 1 columns.

### Step 31: About Us > Executive Committee (`/about-us/executive-committee/`)
- Built from the supplied Figma: banner (title with green "MEMBERS", breadcrumb HOME > ABOUT US > EXECUTIVE COMMITTEE), back button + intro, and a large empty grey panel (1216 x 1631 at 1440).
- No backend model: the design shows no content in the panel. View is a plain render. Header About Us dropdown now has Executive Committee.
- Please confirm: the intro text is the Commercial Library paragraph verbatim (looks copied from another page), and what should go in the grey panel (member list? PDF?). Responsive: panel keeps proportions on desktop, fixed minimum height on tablet/phone.

### Step 32: Library (`/library/`) + nav option
- New top-level **Library** link in the header (after Initiatives). Page built from the supplied Figma (two identical PNGs): banner (LIB white / RARY green, HOME > LIBRARY), intro, three stats with a book icon (extracted from the PNG, `static/img/lib-books.png`), CATEGORIES heading with side rules, seven category buttons (4 + 3 centred), visit note, contact card and library address.
- Backend: `LibraryStat`, `LibraryCategory` (migration 0014), view, admin, `seed_library`.
- Design copy kept verbatim: "AGRICULTUTRE" (typo), the intro is the same Library paragraph as on Executive Committee, and the contact card repeats the topic "Assistance required for setting up business" with phone numbers beside the envelope icon. Please confirm these. Category buttons link nowhere yet. Responsive: 4+3 > 3 per row (<=1100px) > 2 > 1 column; checked at 1440 and ~420px.

### Step 33: Committee detail pages (`/about-us/committees/<slug>/`)
- One template for every committee, built from the Agriculture design: banner (title split white/green, breadcrumb HOME > ABOUT US > COMMITTEES > name), left side list of committees with a scrolling track and collapsible "Committees" heading, member cards with a divider, intro, and two accordions (Activities open, Achievements closed).
- Clicking another option in the list opens that committee's page with the same layout and its own content. The selected option is navy with a small green arrow (my reading of the "little floating arrow" request - tell me if you meant something else, e.g. an arrow elsewhere).
- Backend: `Committee` extended (slug, menu_order, in_cards, in_menu, activities, achievements), new `CommitteeMember` (migration 0015), view `committee_detail`, admin inline, `seed_committee_details`. Committees-page "MORE" now links here.
- Only Agriculture has real content from the design. Every other committee shows its card text as the intro and "Details will be updated shortly." in the accordions until members/activities/achievements are entered in admin. The design's side list differs slightly from the cards (adds Foreign Trade, Higher Education & Skil Development; omits MSME) - handled with in_cards / in_menu. "Skil" is spelled as in the design. Responsive: side list stacks above the content on phones; checked at 1440 and ~420px.

### Step 34: Services > Members Lounge Booking (`/services/members-lounge-booking/`)
- Built from the supplied Figma: banner (BOOKING in green, breadcrumb HOME > MEMBERS LOUNGE BOOKING), red scrolling notice bar, left side (back button, FILTER, collapsible By Location list with S.B Road / Tilak Road / Bhosari / Hadapsar and a scroll track), and a 2-column grid of four lounge cards (Lounge Room tag, address, rental prices, contact, "+50 Others Booked This", BOOK).
- Backend: models `Lounge`, `LoungeNotice` (migration 0016), view with `?location=` filter, admin, `seed_lounges`. Services dropdown gained the page.
- Notes: the design's lounge photo is a plain blue block, so cards without a photo show it (upload one in admin). The design's ticker shows a second message cut off at "Hall Charges Are More B", so only the first notice is seeded - send the full text. All four design cards are identical (S.B Road), so filtering by another location shows the empty message until real lounges are added. BOOK has no booking flow designed, so it links nowhere yet. Responsive: cards 2 > 1 column at <=1250px, the side list stacks above the cards on phones.

### Step 35: Media > Past Events (`/media/past-events/`)
- Built from the supplied Figma: banner (PAST EVE white / NTS green, HOME > MEDIA > PAST EVENTS), back button, 3x3 grid of series cards (picture, navy title, green-to-navy underline): PIBS, HR Conclave, IR Conclave, Pune Expo, Foreign Delegations, Edu Fest, Capacity Building Program, Alternate Fuel Conclave, Vendor Development. Pictures cropped from the PNG.
- Backend: model `PastEventCategory` (migration 0017), view, admin, `seed_past_events_list`. PIBS links to the existing PIBS page. The Media > Past Events submenu gained an "All Past Events" entry (the submenu label itself only opens the list) so this page is reachable - tell me if you want a different way in.
- Foreign Delegations has no picture in the design export (it shows a transparent-checkerboard placeholder), so its card shows a plain grey block; upload one in admin. The real PIBS cover from this design replaced the redrawn stand-in on the PIBS page. Only PIBS has a destination page so far. Responsive: 3 > 2 > 1 columns.

## Step 36 - Home: Our Members
Replaced the 7-logo carousel with a looping marquee of 9 member logos (Fiat, Bajaj, Persistent, Bank of Maharashtra, Kirloskar, Garware, Electronica, Gestamp, Kalyani Bharat Forge), each in a square white card; pauses on hover, static + scrollable under reduced-motion. Logos cropped from the supplied screenshot (static/img/mem-*-w.png).

## Step 37 - Membership page revamp (from live site)
Rebuilt /membership/ after mcciapune.com/memberships/membership-landing-page/: intro (91-year copy), Apply for New / Renew Old buttons, 6 benefit cards (icons downloaded from the live site into static/img/mb/), "How to become a Member?" 4 steps, Testimonials (6 real names + photos). Testimonial quotes are only the excerpts visible on the live page (ellipsis where cut) - full text needed. Apply/Renew buttons link to "#". The old video block and accordion were removed.

## Step 38 - Events revamp + synchronised filters (from live site)
/events/ is now sidebar filters + a vertical list: Hall Location (7 options incl. Ahilyanagar, Other), Areas of Interest (24), Program Tags (15), Month. Locations/interests are multi-select, program/month single-select; groups combine with AND. Each option shows a live count computed with the other filters applied, so the filters stay in sync; changing any option auto-submits (no-JS: Apply button); Clear link resets. Event got fields program, end_date, price (migration 0018); Lounge locations kept to the original 4 (0019). Sample events added from the four titles seen on the live page (tags/dates illustrative). Currency symbol is an assumption (INR).

## Step 39 - Services dropdown
Services menu is a dark rounded panel with the 10 items of the live site; Library moved into it (no longer a top-level item). Book a Hall, Studio Booking, Certificate of Origin, Agri Export Facilitation Center, Sustainability Desk, Visitor have no pages yet (link "#").

## Step 40 - Advisory page
/services/advisory/ now follows the live layout: blue services sidebar, "Advisory Services" title with rules, bold intro, bulleted topics with (name - email). Banner removed. Certificate of Origin / Sustainability Desk carets omitted (no sub-pages known).

## Step 41 - Members Lounge Booking revamp (from live site)
Four lounge cards (photos downloaded from the live site) with contact, capacity, WiFi/AC and a member rate table; static 24/7 booking notice; location filter and ticker removed (live page has none). Lounge got email, capacity, rate_2h/4h/8h/extra fields (migration 0020). Book buttons link "#" until a booking flow is supplied.

## Step 42 - Studio Booking (from live site, hall_type=studio)
New page /services/studio-booking/ (Services > Studio Booking): 24/7 booking notice, one MCCIA Studio Room card (photo from live site, contact, included-facilities list, Member Rs.500 / Non Member Rs.1000 per hour incl. GST), Book button ("#" until a booking flow exists). New Studio model (migration 0021), admin, seed_studio. Capacity not shown (not on live page).

## Step 43 - Certificate of Origin
New page /services/certificate-of-origin/ (Services dropdown + services sidebar): overview, 9 prerequisites, three download buttons (PDF/PDF/DOCX hosted on mcciapune.com), contacts of 5 offices. Layout shares advisory.css (sidebar extracted into partials/services_sidebar.html, now also used by Advisory). Copy was paraphrased from the live page where the fetch was truncated (steps 5, 8, 9) - verify wording. The live sidebar sub-menus (Home, Terms & Conditions, Merchants Grievance Policy, etc.) were not built. Email "aniruddhabrahma@mcciapue.com" is copied as shown on the live page (looks like a typo).

## Step 44 - Visa Recommendation revamp (from live site)
/services/visa-recommendation/ rebuilt after mcciapune.com/visarecommendation/visa-recommendation-service/: services sidebar, intro, collection note, Rs 150 fee, office timings, the 5 real Criteria points (replacing the "will be updated shortly" placeholder), Apply button, and four office contacts (replacing the six topic cards). Apply links to "#" (live site has a separate criteria/apply page, not built). VisaContact model/admin is no longer used by this page. "Parikhit" spelling copied as on the live page.

## Step 45 - Library revamp (from live site)
/library/ rebuilt after mcciapune.com/services/library/ in the services layout (sidebar + "Library Services"): overview, 6000 Books / 100 Periodicals / 515 Reports, 7 reference categories (spelling corrected to the live names, incl. "Agriculture"), visit note, "Available Books" with View All Books (links "#"; live /services/all_library_data not built), contact Ms. Anuja Deshpande + address. The old Figma banner layout is no longer used by this page (library.css left in place).

## Step 46 - Agriculture Export Facilitation Centre (new)
/services/agri-export-facilitation-center/ from mcciapune.com/services/aefc/: Who Are We, 6-slide product carousel (prev/next), Our Mission, two infographics (Functioning, Target Audience; images downloaded from the live site), 19 advisory topics, free-of-cost note, contact, Register button to the live Google Form. Linked from the Services dropdown and the services sidebar.

## Step 47 - Sustainability Desk (new)
/services/sustainability-desk/ from mcciapune.com/services/sustainability-desk/: help list (10), Why sustainability (5), value proposition (4), 8 FAQs as accordions, contact. FAQ answers are condensed from the fetch summary - verify wording. The six sub-pages of the live Sustainability Desk menu (Awareness Presentation, Case Study, Our Members Say, Sustainable Business, Excellence Report, Related Events) are not built; "Where can I learn more?" points to the Awareness Presentation without a link. Linked from the Services dropdown and sidebar. The services sidebar now links Advisory, Certificate of Origin, Visa Recommendation, Library, AEFC and Sustainability Desk; only Book a Hall is still "#".

## Step 48 - Visitor (front-end flow)
New page /services/visitor/ (Services dropdown > Visitor) after mcciapune.com/visitor/: four-step check-in (visit details, contact details, verify identity, welcome) with browser-side validation (static/js/visitor.js). Nothing is submitted or stored. Aadhaar QR verification is NOT implemented (needs an external verification service); the Aadhaar tab explains this and Manual Entry works. Branch and purpose lists are placeholders to be confirmed; "Who to meet" is a free-text field because the live page loads names per branch from a backend. The live page's development tools panel and "Connecting..." status were not copied.

## Step 49 - Initiatives dropdown
Initiatives in the header is now a dark two-column dropdown (8 + 8 items, as supplied): Auto Cluster, Electronics Cluster, Mfg. Lean Transfer, Technology Transfer, Awards, PPCR, Urban Data Observatory, Pune AFC | MSME Helpline, Digital Directory, CEWE, PIBS 2027, Expo (flyout: Pune Expo 2026, Defence Expo 2026 - from the live site menu), GCC, Fellowship Program, AI Studio. Single column on tablet/phone. All items link to "#" (no pages exist). The header no longer links directly to /initiatives/ (page still exists at that URL).

## Step 50 - Auto Cluster (Initiatives)
New page /initiatives/auto-cluster/ from mcciapune.com/initiatives/auto-cluster/, linked from Initiatives > Auto Cluster: title + ISO/NABL subtitle, hero photo, overview, Managing Director's message (Mr. Shrikrishna Gadgil, photo), Services Offered (3D Printing & Vacuum Casting, Machine Shop, Rubber & Polymer Testing, Environmental Test Lab with photos), team photo, contact details. All images downloaded from the live site. Left sidebar (Institutions / Awards / Initiatives) lists the live site's pages; only Auto Cluster is built, the rest link to "#". The MD message is condensed from the fetch summary - verify wording.

## Step 51 - Initiatives > MSME Helpline and Electronic Cluster
- **MSME Helpline** (`/initiatives/msme-helpline/`): hero, 4 impact figures, 3 steps, 9 expert domains (accordion with sample questions, "Schedule a consultation" pre-selects the domain), 6 publication titles, why-choose-us, and a "Connect with us" form. Contact numbers from the live page. Not built (live page had them): India district map, 6 video testimonials, publication downloads, WhatsApp/sign-in popups. Domain questions are illustrative, not the live copy.
- New model `ConsultationRequest` (migration 0022, registered in admin). The form posts by fetch to `msme_connect` and saves the request.
- **Electronic Cluster** (`/initiatives/electronic-cluster/`): MECF overview, CFC facilities, partners, benefits, project cost table, contacts. Uses the Initiatives sidebar (`active='ecf'`). Copy condensed from the live page.
- Header dropdown and sidebar now link to both. CSS: `static/css/msme.css`.

## Step 52 - Initiatives > Mfg Lean Transfer
- `/initiatives/mfg-lean-transfer/`: overview, fee structure (80% Ministry / 20% unit), table of 13 clusters with a computed total (124), and the advanced-lean clusters note. Uses the Initiatives sidebar (`active='lean'`); header and sidebar now link to it.
- Live page's intro says 130 SMEs / 14 mini-clusters while its table sums to 124 / 13; both are shown as published. Overview copy is condensed. No images on the live page.

## Step 53 - Initiatives > CEWE
- `/initiatives/cewe/`: Centre of Excellence for Women Entrepreneurs. Overview, workspace types, business support areas, "250+ women engaged" figure, 7 key services, call to action (button goes to Members Lounge Booking, as the live page's booking link does), 2 contacts. Banner layout (the live page has no sidebar); CSS in msme.css. Header CEWE item links here. Copy condensed; live page has no images.

## Step 54 - Initiatives > Technology Transfer
- `/initiatives/technology-transfer/`: Innovation and Technology Transfer Cell. Overview, objectives, activities, projects, 12 available technologies, committee, contact. Initiatives sidebar (`active='tech'`); header and sidebar link here.
- The live page links a PDF for each technology; no PDFs are available, so titles are listed without links. Copy condensed.

## Step 55 - Site-wide polish (React-style look, no framework)
- Request: make the site "a little React oriented", sleeker, uniform and working end to end, without changing the MCCIA look, fonts or Figma layouts. A full React + Tailwind rebuild was started and then withdrawn at the user's request; it was removed completely (frontend folder, JSON layer, SPA route). The site stays Django templates.
- New [static/css/polish.css](static/css/polish.css), linked last in base.html so it only adds depth and motion:
  - one soft shadow for every card (events, blogs, presidents, reports, committees, lounge, visa/committee member cards, membership benefits, MSME cards and others), with a small lift on hover;
  - page fade-in, dropdown fade, button lift, input focus ring, sidebar link nudge;
  - reduced-motion users get no animation.
- No layout, colour, copy or font changes.

## Step 56 - CEWE aligned to the live page
- [cewe.html](templates/website/cewe.html) and the `cewe` view now use the live page's headings and wording (title, "Fostering Growth and Empowerment" and tagline, Overview, Professional Space Designed for Growth, Beyond Workspace: Business Support, Impact & Engagement, Key Services Offered, Building a Thriving Entrepreneurial Ecosystem, the quoted call to action, location, "MCCIA Member's Lounge Booking" button, contacts). Order matches the live page. The 250+ stat box was replaced by the live bullet list.

## Step 57 - Initiatives dropdown made exact
- Matched the live dropdown from the user's screenshot: one column (was two), bold uppercase rows, thin divider between rows, full-width lighter band on hover, rounded panel. Expo flyout unchanged. Mobile menu keeps its inline list. CSS: main.css, "Initiatives dropdown" block.
- Width (330px) and row height are estimated from the crop, which showed only the left part of the panel.

## Step 58 - CEWE inside the Initiatives layout
- [cewe.html](templates/website/cewe.html) now uses the same Initiatives layout as Auto Cluster, Electronic Cluster, Mfg Lean Transfer and Technology Transfer: left sidebar plus content column. "CEWE" was added to the sidebar's Initiatives group (highlighted on this page); the live sidebar did not list it, so this is an addition. Wording unchanged from Step 56.

## Step 59 - CEWE made a single-column article (as on the live page)
- Re-read the live page (via a fetch sub-agent): it is a single-column article with no sidebar and no body images. [cewe.html](templates/website/cewe.html) now matches: the title is the page heading, then the two subtitle lines, intro paragraphs, "A Professional Space Designed for Growth" with bold labels, "Beyond Workspace: Business Support" with the four live labels, impact bullets, services ("Upskilling & Training Programs"), call to action, location, booking button, contacts.
- Removed the sidebar and the CEWE sidebar link added in Step 58 (the live sidebar does not list it). Intro paragraph about "strong advocate" is paraphrased; the fetch could not return verbatim text.

## Step 60 - CEWE videos and verbatim text
- The live CEWE page embeds two YouTube videos (ids 9mGu0mxTF7Q "Manasi Bidkar", meRmhEpvtSI "Nandita Khaire", both public on the MCCIA channel). They sit between "Impact & Engagement" and "Key Services Offered", as on the live page.
- End to end: new model `CeweVideo` (title, youtube_id, order, is_active; migration 0023) editable in admin ("CEWE videos": add, reorder, hide); `cewe` view passes the active videos; template renders responsive 16:9 players (privacy mode youtube-nocookie, lazy loaded, two across on desktop, stacked on phones). Seed: `manage.py seed_cewe`.
- The article text was replaced with the live page's exact wording, read from the page's HTML (earlier versions were condensed). The pasted paragraph "With a business ready infrastructure..." is included under "A Professional Space Designed for Growth". Services are bullet lists, as live.
- Not verified: playback inside the headless screenshot (players showed dark placeholders there).

## Step 61 - CEWE 360 views (the "videos" in the user's screenshot) and sidebar restored
- The viewers in the user's screenshot are interactive 360-degree photos (Pannellum, equirectangular, auto-rotating, zoom +/- and fullscreen buttons), not YouTube videos. Read from the live page's script: two images, /media/HallImage/IMG_20240212_134537_00_008_PureShot (1).jpg and IMG_20240212_134233_00_006_PureShot.jpg. They were downloaded into media/cewe/ (5984x2992 each) and sit right after the "With a business ready infrastructure..." paragraph, stacked, as on the live page.
- End to end: new model `CewePanorama` (title, image, order, is_active; migration 0024), admin "CEWE 360 views" (upload, reorder, hide), `cewe` view passes `panoramas`, template loads Pannellum 2.5.6 from cdnjs (same version as the live page and the virtual tour) and starts one viewer per image (auto-rotate, fade-in on load). `manage.py seed_cewe` loads both views and the two YouTube videos.
- The two YouTube videos from Step 60 stay (they are on the live page after "Impact & Engagement").
- The Initiatives sidebar is back on the CEWE page: the user's screenshot of the live page shows it, and Step 59 removed it by mistake. CEWE itself is not listed in the sidebar (the live sidebar does not list it).
- Not verified: dragging/zooming by hand (screenshot shows the viewers loaded, mid fade-in).

## Step 62 - Technology Transfer made exact
- Read the live page's HTML: [technology_transfer.html](templates/website/technology_transfer.html) and the `technology_transfer` view now carry its exact text (4 intro paragraphs, objectives, activities, projects, the full 20-member committee, convener) and each of the 12 technologies links to its PDF on mcciapune.com ("(click here to know more)"). The live link for "Value added fish products" is malformed, so the clean file name is used.

## Step 63 - PIBS 2027 (Initiatives > PIBS 2027)
- Page: `/initiatives/pibs/` ([pibs.html](templates/website/pibs.html), [pibs.css](static/css/pibs.css), [pibs.js](static/js/pibs.js), partials pibs_actions.html and pibs_table.html). Text, numbers, contacts and links come from the live page's HTML; 16 images were downloaded into static/img/pibs/ (the 10 MB photo and the 8700 px banner were resized).
- Components: hero banner; intro; opportunities list; Brochure / Report / Registration buttons (PDFs stay on mcciapune.com, Registration goes to our Events page because the live link points to one event page we do not have); photo carousel (9 photos: arrows, dots, swipe, 5 s auto-advance that pauses on hover/focus, reduced-motion aware); sponsors image; six highlight cards; two YouTube videos; flags image and the participants / CXO figures; value propositions; "Building on PIBS 2026" figures image; Platinum and Gold partner buttons that open dialogs with the deliverables as a real table (not an image), text and contacts; contact cards.
- Colour theory: everything follows the home hero palette - deep navy gradient (#012d50 to #00487c to #0b6aa3), white text, green accents (#3aa94b / #5fd16a) on headings, bullets, card tops, buttons, carousel and dialog headers.
- Tested in a headless browser: the carousel advances (two clicks moved to slide 3, dot 3 selected) and the Gold button opens its dialog with the 9-row table. Not tested: video playback (blank in the headless browser), real touch swipe.
- Header: "PIBS 2027" now links here.

## Step 64 - Initiatives and Services dropdown hover (nav bar)
- Per the user's screenshot: rows have rounded corners, the hovered / open row is a green pill (#23a65a), uppercase medium-weight text, no dividers; Expo opens a separate rounded dark panel to the right with a small gap. Applies to the dark Services and Initiatives dropdowns. [main.css](static/css/main.css)

## Step 65 - PIBS 2027 Brochure under Media > Past Events > PIBS
- The brochure PDF (5.2 MB) was downloaded from mcciapune.com into media/past_events/files/PIBS-Brochure.pdf and added as a `PastEventReport` entry "PIBS 2027 Brochure" (first in the list, with a download button), so it shows on /media/past-events/pibs/ with the other PIBS reports. It can be edited, reordered or hidden in admin ("Past event reports"). Command: `manage.py seed_pibs_brochure` (safe to re-run).
- Cover: a 520 px square taken from page 1 of the PDF (rendered in a headless browser because no PDF library works on this machine), saved as media/past_events/pibs-brochure.jpg.
- The Brochure button on /initiatives/pibs/ now opens this local copy instead of the mcciapune.com link.

## Step 66 - PIBS 2026 Report under Media > Past Events > PIBS
- The report PDF (84 MB) was downloaded from mcciapune.com into media/past_events/files/PIBS-Report-2026.pdf and added as `PastEventReport` "PIBS 2026 Report" (listed first with the 2027 brochure, Download enabled). Cover: a 520 px square from page 1, rendered in a headless browser (media/past_events/pibs-report-2026.jpg). `manage.py seed_pibs_brochure` now adds both entries.
- The Report button on /initiatives/pibs/ opens this local copy. Note the file is large (84 MB); downloads of it will be slow on a slow connection, and it is stored in the project's media folder.

## Step 67 - PIBS event details under the Registration button
- From the live event page (events-detail-page/3055): title, Venue Details (Feb 16 to Feb 17, 9:00 AM to 6:00 PM, JW Marriott, S. B. Road, Pune), Organizers (Saahil Amritkar, Ms. Kirti Kendhe with phone and email) and a Register button. Placed as a navy panel directly under the first Brochure / Report / Registration row on /initiatives/pibs/ (`event` in the `pibs` view context, pibs.html, pibs.css). Register goes to the Events page (our site has no registration page for this event; the live one is events-registration-page/3055).
- Not built: a standalone event detail page (/events/<id>/); the live page has no description or poster.

## Step 68 - Awards section (/awards/ and the nine awards, with nomination forms)
- Read from the live pages' HTML (landing, 9 award pages, 9 nomination forms). Content lives in website/data/awards.json (award pages) and website/data/award_forms.json (form fields, generated from the live forms: sections, labels, required flags, select options, radio/checkbox choices, hints, file fields). 9 award photos were downloaded into static/img/awards/.
- **Landing** `/awards/` ([awards.html](templates/website/awards.html)): hero with closing date (15 December 2026), overview and quote, six areas, nine category cards (link to each award), four benefits, the six-step selection process, ten FAQs (accordion, including the nine-category list and the contact answer), "Ready to apply?" panel with contacts.
- **Award pages** `/awards/<slug>/` (9): photo, category, title, since, Nominate button, About, highlights, timeline (Nominations Open is the current phase), eligibility, prize, share links, questions contact, deadline panel. Same URLs as the live site (gs-parkhe-award, ramabai-joshi-award, dr-rj-rathi-award, bg_deshmukh_award, late-kiran-natu-udyojakta-puraskar-award, brig-sb-gorpade-award, late-shree-bg-chitale-award, s_l_KirloskarExportExcellenceAward, SustainabilityInstituted_KPIT_TechnologiesLtdAward).
- **Nomination forms** `/awards/<form-slug>/` (9, e.g. gs-parkhe-award-form): each has the live form's own sections and fields (14 to 39 fields). Parkhe and Ramabai share one application (award checkboxes, pre-ticked for the page you came from). Capital-letter fields convert as you type, mobile has a +91 prefix, files (PDF, Word, Excel, JPG, PNG up to 5 MB) are accepted. Submit is by AJAX; the server validates required fields, e-mail, 10-digit mobile, fax, select/radio choices and file type/size, and stores the answers in the new `AwardNomination` model (migration 0025, admin "Award nominations", read-only) with uploads under media/awards/nominations/. All nine forms were tested with a complete valid submission (201), an empty one (400 with every required field named) and a bad file type (400).
- Differences from the live forms: City is a text box (live has a dependent dropdown); the live JavaScript-style patterns for fax and some numbers are replaced by simple rules; there is no e-mail acknowledgement to the applicant (no mail server configured).
- Navigation: Initiatives dropdown "Awards" and the sidebar "Awards" heading link to /awards/; the nine sidebar entries link to the award pages.
- Colours follow the MCCIA hero palette (navy gradient, white text, green accents), not the live Awards page's teal and gold.

## Step 69 - Initiatives dropdown (final), Pune Expo, Defence Expo
- **Dropdown:** per the user's latest screenshots, Initiatives is two columns of 8 (Auto Cluster ... Pune AFC | MSME Helpline ... AI Studio), 590 px wide, uppercase rows with a green pill on the hovered / open row, and Expo opens a separate rounded panel with Pune Expo 2026 and Defence Expo 2026. (Step 64 had briefly made it one column from a cropped screenshot; reverted.) [main.css](static/css/main.css).
- **Pune Expo** `/stallbookings/pune-expo-page/` and **Defence Expo** `/stallbookings/defence-expo-page/` (same URLs as live): one shared template [expo.html](templates/website/expo.html) + [expo.css](static/css/expo.css) + [expo.js](static/js/expo.js), content in `PUNE_EXPO` / `DEFENCE_EXPO` (views.py), copied from the live pages' HTML. Hero logos and dates band, sponsors / partners, industrial zones, "Why ... Expo?", sectors (Pune: six cards with images; Defence: sector list), visitor profile, Pune "250+ exhibitors" and eight opportunities / Defence six objectives with icons, tariff table (Pune women and start-up rows marked quota full), the two stall-holder PDFs (local copies in media/expo/), Pune testimonial slider (8), contacts. Images were downloaded into static/img/expo/.
- Not built: the stall booking forms behind "Book a stall" (live: /stallbookings/stall-booking/ and /stallbookings/defence-booking/). The button jumps to the contact block; "Visitor Registrations" opens the Events page. The group heading "Sponsors" on the Pune page is my label (the live page shows only the logos).

## Step 70 - PPCR
- `/initiatives/ppcr/` ([ppcr.html](templates/website/ppcr.html), [ppcr.css](static/css/ppcr.css)), in the Initiatives sidebar layout. Two Donate Now cards (Maharashtra: GiveIndia; districts: the live site's /initiatives/ppcr-dist/, not built here), the two paragraphs, the 16-page presentation as a slider (prev / next, swipe, counter; images in static/img/ppcr/), download of the presentation PDF (local copy), Mission Vayu text and links. Sidebar and header PPCR items link here.

## Step 71 - GCC
- `/initiatives/gcc/` ([gcc.html](templates/website/gcc.html), [gcc.css](static/css/gcc.css)): Pune GCC Summit 2027, 13 January 2027, Bajaj Gallery. Logo hero, "The moment we are in", "What this Summit stands for", five conversations, who will be in the room, format, takeaways, why MCCIA, Join us with contact. Header GCC links here.
- The Report button opens https://www.mcciapune.com/media/Publication/Publication_File/MCCIA_Pune_GCC_Report_FINAL_FOR_PRINT.pdf exactly as given (not a local copy). Register Now has no target on the live page, so it opens our Events page; the live contact e-mail link is a placeholder, so the visible address saahila@mcciapune.com is used.

## Step 72 - Fellowship Program (MCCIA Youth Fellowship)
- Live page: /initiatives/careers/. Ours is at **/initiatives/fellowship/** as requested ([fellowship.html](templates/website/fellowship.html), [fellowship.css](static/css/fellowship.css), view `fellowship`). Poster image (downloaded into static/img/fellowship/), title "MCCIA YOUTH FELLOWSHIP", "About Fellowship" PDF (local copy in media/fellowship/), "Click here to apply" (the live Google Form), and the "For Query" block with eru@mcciapune.com. The header's "Fellowship Program" item links here.
- The poster is an image that still says "2024-25"; its text is repeated in the image's alt text. Replace the image when a 2026-27 poster exists (static/img/fellowship/fellowship-creative.png).

## Step 73 - Pune AFC
- `/initiatives/puneafc/` (same URL as live; [pune_afc.html](templates/website/pune_afc.html), [afc.css](static/css/afc.css), view `pune_afc`), in the Initiatives sidebar layout. Pune Alternate Fuel Conclave 2022: logos image, Context, About and objectives, the Agenda as three cards (Alternate Fuel Exhibition, EV Rally, Alternate Fuel Conference, each with its date / time / venue rows, the conference topics), and three query contacts. Text copied from the live page's HTML. Header "Pune AFC" links here.
- The live "Registration for EV Rally / Conference" links point to event pages that do not exist here, so they open the Events page. The event itself was in April 2022 (the live page still shows it unchanged).

## Step 74 - Media menu and MCCIA Blog
- **Media dropdown** now matches the user's screenshot: the dark panel with MCCIA BLOG, SAMPADA, ANNUAL REPORT, PUBLICATIONS, GOVERNMENT UPDATES (replaces the earlier white list with Blogs and the Past Events flyout). Only MCCIA Blog is built so far; the other four are "#" until each page is sent. Live URLs for the rest: /publications/publication-sampada/, /publications/publication-annual-report/, /publications/other-publication-landing/, /mcciamedia/government-updates/.
- The Past Events pages (/media/past-events/ and /media/past-events/pibs/) and the earlier Blogs page (/media/blogs/) still exist but are no longer in the menu.
- **MCCIA Blog** `/publications/mccia-blog/` ([mccia_blog.html](templates/website/mccia_blog.html), [publications.css](static/css/publications.css), tab bar partial publications_tabs.html shared by the five publication pages): 32 posts copied from the live page (website/data/blog_posts.json) as cards with tag chips, title, date and a link that opens the post (Medium, mcciapunesampada.com, or the cybersecurity handbook PDF) in a new tab.

## Step 75 - Fellowship address changed to /initiatives/careers/
- At the user's request the Fellowship page now lives at **/initiatives/careers/** (same as the live site) instead of /initiatives/fellowship/. The route name `fellowship` is unchanged, so the header's "Fellowship Program" item follows automatically. The old /initiatives/fellowship/ address no longer exists.

## Step 76 - Media > Sampada
- `/publications/publication-sampada/` ([sampada.html](templates/website/sampada.html), covers styles in [publications.css](static/css/publications.css), data website/data/sampada.json): all 65 issues from the live page, newest (Oct 2026) to Jan 2021, as magazine covers (downloaded and resized to 480 px into static/img/sampada/, lazy-loaded) with the issue label. Each cover opens the issue on mcciapunesampada.com in a new tab (a few older issues open their PDF on mcciapune.com). The publication tab bar and the Media menu now link to this page.

## Step 77 - Media > Annual Report
- `/publications/publication-annual-report/` ([annual_report.html](templates/website/annual_report.html), styles in [publications.css](static/css/publications.css), data website/data/annual_reports.json): the 7 annual reports from the live page (86th 2019-20 to 92nd 2025-26) as covers with an "Open PDF" button. The live page shows only the covers; the labels (ordinal and year) were read from the covers themselves. Covers were downloaded into static/img/annual/ (the 2019-20 and 2025-26 originals are small, so they look softer). The PDFs are 10 to 57 MB, so they open from mcciapune.com instead of being copied here. The tab bar and the Media menu link to this page.

## Step 78 - Media > Publications
- `/publications/other-publication-landing/` ([publications.html](templates/website/publications.html), styles in [publications.css](static/css/publications.css), data website/data/publications.json): the 37 publications on the live page as covers (downloaded, 440 px, lazy-loaded into static/img/publications/) with an "Open PDF" button; the PDFs open from mcciapune.com in a new tab. The tab bar and the Media menu link here.
- The live page shows only the covers. Titles were made from the PDF file names and checked against the first 15 covers (two were corrected: "Digital Marketing Guide" and "21 FAQs 2.0 (Marathi)"); the remaining 22 titles are not checked against their covers.

## Step 79 - Media > Government Updates
- `/mcciamedia/government-updates/` ([government_updates.html](templates/website/government_updates.html), styles in [publications.css](static/css/publications.css), data website/data/government_updates.json): the live page's two tables, "State Government (Maharashtra) Updates" (56 rows) and "Central Government Updates" (28 rows), each row a date and a link to the document (all are Google Drive files, opened in a new tab), newest first. The table stacks into cards on phones. The tab bar and the Media menu link here.
- This completes the five Media menu options: MCCIA Blog, Sampada, Annual Report, Publications, Government Updates.
