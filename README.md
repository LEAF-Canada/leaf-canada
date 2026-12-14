# LEAF Canada website

Website for Life Eternal Asian Fellowship of Canada (leafcanada.org), hosted free on GitHub Pages.

## How to update
1. Edit files in `src/`:
   - `src/pages/*.html` – page content (home, about, events, ministries, sunday-service, prayer-meetings, children-youth, donate, visit)
   - `src/data.json` – events (with optional poster/badge/contacts), ministries, Statement of Faith, WhatsApp Zoom-request messages
   - `src/header.html`, `src/footer.html`, `src/site.css` – shared layout and styles
2. Run `python3 build.py` – it rebuilds every page, `sitemap.xml` and `robots.txt`.
3. Commit and push. GitHub Pages publishes within a minute.

Page addresses match the old Wix site (/about-us, /sunday-service, ...). /youth-ministry forwards to /children-youth.
Each page has its own title/description, Church + Event structured data (schema.org) and a share image (`assets/share.png`).
