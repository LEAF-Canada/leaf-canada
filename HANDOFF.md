# LEAF Canada Website – Handoff Notes

Give this file to Claude (upload it to a Claude Project) so any Claude account can help maintain the site.

## The basics
- **Website:** www.leafcanada.org (test address: https://leaf-canada.github.io/leaf-canada/)
- **Hosting:** GitHub Pages, free. Account: **LEAF-Canada** on github.com. Repository: **LEAF-Canada/leaf-canada**.
- **Domain:** leafcanada.org, registered at **GoDaddy** (renews yearly).
- **Church email:** Microsoft 365 / Outlook. Its DNS records live in GoDaddy — never delete the MX, TXT, autodiscover, selector1/selector2 or _dmarc records.
- **Google:** Business Profile and Search Console are tied to leafcanada.org. Sitemap: www.leafcanada.org/sitemap.xml

## Statistics
- **Google Analytics** ID `G-CK186SBEZ9` (set in `build.py` as `GA_ID`). Reports at analytics.google.com.
- Button clicks are counted as events: `get_directions`, `zoom_link_request`, `phone_call`, `email_click`, `whatsapp_click`, `social_click`, `copy_donation_email`, `app_install_click`, `app_installed`, `view_event_poster`, `quick_link`, `plan_visit_click`, `faq_open`.
- Privacy page at /privacy/ explains this. Home page has a FAQ (in `src/data.json` under "FAQ") that Google can show in search results.

## How the site is built
- Content lives in the **`src/`** folder. The pages people see are built from it automatically.
  - `src/pages/home.html`, `about.html`, `events.html`, `ministries.html`, `sunday-service.html`, `prayer-meetings.html`, `children-youth.html`, `donate.html`, `visit.html` – each page's content
  - `src/data.json` – **events**, ministries list, Statement of Faith, and the WhatsApp messages for Zoom requests
  - `src/header.html`, `src/footer.html`, `src/site.css` – menu, footer and styles shared by every page
- When a file in `src/` changes on GitHub, a GitHub Action runs `build.py` and rebuilds every page within about a minute. **Never edit the built `index.html` files directly** – they get overwritten.
- Page addresses match the old Wix site: /about-us/, /events/, /our-ministries/, /sunday-service/, /prayer-meetings/, /children-youth/, /donate/, /visit-us/, /app/ (old /youth-ministry/ forwards to /children-youth/).

## The app
- The site is an installable web app (no app store). People install it from **/app/** (Android: Install button; iPhone: Safari → Share → Add to Home Screen).
- Files: `manifest.webmanifest` (name, colours, icons), `sw.js` (offline support), icons in `assets/icon-*.png`. The app always shows the latest website content, so there is nothing to update separately.
- The installed app opens a **simplified phone screen at /app/home/** with four tabs: Home (service times + next event), Events, Zoom (WhatsApp link requests), Contact (map, phone numbers, e-Transfer). Its layout is in **`src/app.html`**; events come from `src/data.json` automatically. A link at the bottom opens the full website.
- When you change which pages the app saves for offline use in `sw.js`, raise the version in `const CACHE = "leaf-v4"` so phones pick it up.

## How to make a change (works with a free Claude account)
1. Ask Claude for the change, e.g. "Add an Easter service on April 5, 2027 at 4 PM to the events."
2. Claude gives you the full new version of **one file in `src/`** (usually `src/data.json` or one page in `src/pages/`).
3. On github.com, open that file in LEAF-Canada/leaf-canada, click the **pencil (Edit)** icon, select all, paste the new version, and click **Commit changes**.
4. Wait about 2 minutes, then refresh the website (Ctrl + Shift + R).

**Adding an event poster:** on GitHub, open the `assets/events/` folder → **Add file → Upload files**, upload the image (JPG, ideally under 500 KB), then have Claude add `"poster": "assets/events/your-file-name.jpg"` to that event in `src/data.json`.

## Events format (in `src/data.json`, under "EVENTS")
```json
{"date": "2026-12-13", "time": "6:30 PM", "title": "Christmas Outreach Dinner",
 "place": "Gore Meadows Community Centre, 10150 The Gore Rd, Brampton, ON L6P 0A6",
 "text": "Short description.", "badge": "Sold Out",
 "contacts": [["Pastor Robin Wasti", "647-708-6815"]],
 "poster": "assets/events/2026-christmas-outreach-dinner.jpg",
 "iso": "2026-12-13T18:30:00-05:00"}
```
Only `date`, `time`, `title` and `place` are required. Events move from Upcoming to Past by themselves after their date.

## Church details used on the site
- Life Eternal Asian Fellowship Canada (LEAF Canada), South Asian evangelical church, Brampton
- Sundays 4:00 PM, Main Sanctuary, Brampton Community Baptist Church, 1989 North Park Dr., Brampton, ON L6S 5X5
- Prayer meetings: Thursdays 8:00 PM on Zoom (Zoom link is requested by WhatsApp, not posted publicly)
- Phone/WhatsApp: 647-708-6815 · Email: robinwasti@leafcanada.org
- Giving: Interac e-Transfer to leafcanadas@gmail.com (Autodeposit on), or in person
- Facebook: facebook.com/people/LEAF-Canada/100076973430224 · Youth Instagram: instagram.com/leaf.youth
- Association: Southern Baptist Convention (sbc.net)

## Style decisions
- Colours from the old Wix site: dark green #1C6D17, mint #DBEFC2, lime #88C638, forest #2D4213
- Fonts: Krona One (headings, all caps), Nunito Sans (text)
- Photos: generic free Unsplash stock photos for now; to be replaced with the church's own photos
- "Desi" is capitalized. The Statement of Faith is word-for-word from the old site.

## Ideas for later
- CanadaHelps donation form (LEAF is a registered charity) as a "Give by card" option
- Replace stock photos with real church photos
