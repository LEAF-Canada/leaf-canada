#!/usr/bin/env python3
"""Builds the LEAF Canada website from src/ into real pages.

Edit things in src/ (pages, header, footer, site.css, data.json), then run:
    python3 build.py
"""
import json, html, re, datetime, os
from urllib.parse import quote

ROOT = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(ROOT, "src")
SITE = "https://www.leafcanada.org"
NAME = "Life Eternal Asian Fellowship Canada"
ADDR = {"street": "1989 North Park Dr.", "city": "Brampton", "prov": "ON", "postal": "L6S 5X5"}
PHONE = "+1-647-708-6815"
FACEBOOK = "https://www.facebook.com/people/LEAF-Canada/100076973430224/"
INSTAGRAM = "https://www.instagram.com/leaf.youth/"
IMG = "https://images.unsplash.com/{}?auto=format&fit=crop&w={}&q=70"

# id -> (folder, title, description)
PAGES = {
    "home": ("", "LEAF Canada | South Asian Church in Brampton – Urdu, Punjabi & English",
             "LEAF Canada is a South Asian (Desi) evangelical church in Brampton, Ontario for Pakistani, Indian and all South Asian Christians. Worship in Urdu, Punjabi and English, Sundays at 4:00 PM."),
    "about": ("about-us/", "About Us | LEAF Canada – Pakistani & Indian Christian Church in Brampton",
              "Meet the pastors and leaders of LEAF Canada, a South Asian evangelical church in Brampton, and read our Statement of Faith."),
    "events": ("events/", "Events | LEAF Canada Church, Brampton",
               "Upcoming and past events at LEAF Canada, a South Asian church in Brampton: Christmas outreach dinners, Holy Week and Easter services, and more."),
    "ministries": ("our-ministries/", "Our Ministries | LEAF Canada Church, Brampton",
                   "Sunday worship, prayer meetings, women's ministry, children and youth, and community outreach at LEAF Canada, a South Asian church in Brampton."),
    "sunday-service": ("sunday-service/", "Sunday Service in Urdu, Punjabi & English | LEAF Canada, Brampton",
                       "Join our Sunday worship service at 4:00 PM at Brampton Community Baptist Church, 1989 North Park Dr. Worship and preaching in Urdu, Punjabi and English."),
    "prayer-meetings": ("prayer-meetings/", "Thursday Prayer Meetings on Zoom | LEAF Canada",
                        "Weekly prayer meetings every Thursday at 8:00 PM on Zoom, with worship, a short devotional and prayer for one another."),
    "children-youth": ("children-youth/", "Children & Youth Ministry | LEAF Canada, Brampton",
                       "Sunday school for children and small Bible study groups for South Asian youth at LEAF Canada in Brampton."),
    "donate": ("donate/", "Donate | LEAF Canada Church, Brampton",
               "Support LEAF Canada with your tithes and offerings by Interac e-Transfer to leafcanadas@gmail.com or in person after the Sunday service."),
    "visit": ("visit-us/", "Visit Us | LEAF Canada – 1989 North Park Dr., Brampton",
              "Visit LEAF Canada on Sundays at 4:00 PM at Brampton Community Baptist Church, 1989 North Park Dr., Brampton, ON L6S 5X5. Call 647-708-6815."),
}
PAGES["app"] = ("app/", "Get the LEAF Canada App | LEAF Canada, Brampton",
                 "Add LEAF Canada to your phone's home screen for quick access to service times, events, giving and directions. Free, with no app store needed.")
PAGES["privacy"] = ("privacy/", "Privacy | LEAF Canada", "How the LEAF Canada website uses Google Analytics to count visits, and how to opt out.")
GA_ID = "G-CK186SBEZ9"
# Old pages that now live elsewhere
REDIRECTS = {"youth-ministry/": "children-youth/"}

e = lambda t: html.escape(str(t), quote=True)
data = json.load(open(os.path.join(SRC, "data.json")))
read = lambda p: open(os.path.join(SRC, p)).read()
MON = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()
DAY = "Monday Tuesday Wednesday Thursday Friday Saturday Sunday".split()
today = datetime.date.today().isoformat()


def event_html(ev, past):
    y, m, d = map(int, ev["date"].split("-"))
    day = DAY[datetime.date(y, m, d).weekday()]
    badge = f' <span class="badge">{e(ev["badge"])}</span>' if ev.get("badge") else ""
    contacts = ""
    if ev.get("contacts"):
        contacts = '<p class="who">For info: ' + " · ".join(
            f'<b>{e(n)}</b> <a href="tel:{re.sub(r"[^0-9]", "", t)}">{e(t)}</a>' for n, t in ev["contacts"]) + "</p>"
    poster = ""
    if ev.get("poster"):
        poster = f'<a class="poster" href="{{R}}{e(ev["poster"])}" target="_blank" rel="noopener"><img src="{{R}}{e(ev["poster"])}" alt="{e(ev["title"])} poster" loading="lazy"></a>'
    text = f'<p style="margin:.4em 0 0">{e(ev["text"])}</p>' if ev.get("text") else ""
    cls = "ev" + (" past" if past else "") + (" big" if poster else "")
    return (f'<div class="{cls}" data-date="{ev["date"]}"><div class="d"><b>{d}</b><span>{MON[m-1]} {y}</span></div>'
            f'<div><h3>{e(ev["title"])}<span class="up-only">{badge}</span></h3>'
            f'<div class="meta">{day} · {e(ev["time"])} · {e(ev["place"])}</div>{text}<div class="up-only">{contacts}'
            f'<a class="btn line sm" href="https://www.google.com/maps/search/?api=1&amp;query={quote(ev["place"])}" target="_blank" rel="noopener">Get Directions</a></div></div>'
            f'<div class="up-only">{poster}</div></div>')


def render_dynamic(body):
    evs = data["EVENTS"]
    up = sorted([x for x in evs if x["date"] >= today], key=lambda x: x["date"])
    past = sorted([x for x in evs if x["date"] < today], key=lambda x: x["date"], reverse=True)
    empty = (f'<div class="empty">No events posted right now. Join us any Sunday at 4:00 PM, and follow us on '
             f'<a href="{FACEBOOK}" target="_blank" rel="noopener">Facebook</a> for news.</div>')
    body = body.replace('<div id="up"></div>', '<div id="up">' + ("".join(event_html(x, False) for x in up) or empty) + "</div>")
    body = body.replace('<div id="past"></div>', '<div id="past">' + "".join(event_html(x, True) for x in past) + "</div>")
    body = body.replace('<div class="band mint" id="next" hidden>', '<div class="band mint" id="next"' + ("" if up else " hidden") + ">")
    body = body.replace('<div id="nextev"></div>', '<div id="nextev">' + (event_html(up[0], False) if up else "") + "</div>")
    body = body.replace('<div class="grid" id="mins" style="margin-top:28px"></div>', '<div class="grid" id="mins" style="margin-top:28px">' + "".join(
        f'<article class="card"><div class="photo"><img src="{IMG.format(m["img"], 800)}" alt="" loading="lazy"></div><div class="body">'
        f'<h3>{e(m["t"])}</h3><div class="when">{e(m["w"])}</div><p>{e(m["d"])}</p>'
        f'<a class="btn line" href="{e(m["link"])}">{e(m.get("lbl", "Read More"))}</a></div></article>' for m in data["MINISTRIES"]) + "</div>")
    body = body.replace('<div id="faq"></div>', '<div id="faq">' + "".join(
        f'<details><summary>{e(q)}</summary><p>{e(a)}</p></details>' for q, a in data.get("FAQ", [])) + "</div>")
    body = body.replace('<div id="faith"></div>', '<div id="faith">' + "".join(
        f'<details><summary>{e(h)}</summary>' + "".join(f"<p>{e(p)}</p>" for p in ps) + "</details>" for h, ps in data["FAITH"]) + "</div>")
    # Zoom request buttons -> WhatsApp with a prepared message
    body = re.sub(r'data-zoom="(\w+)" href="[^"]*"',
                  lambda m: f'data-zoom="{m.group(1)}" href="https://wa.me/{data["WHATSAPP"]}?text={quote(data["ZOOM_MSG"][m.group(1)])}"', body)
    return body


def links(text, R):
    for pid, (folder, *_ ) in PAGES.items():
        text = text.replace(f'href="#{pid}"', f'href="{R}{folder}"' if folder or R else f'href="./"')
    text = text.replace('src="assets/', f'src="{R}assets/').replace('href="assets/', f'href="{R}assets/').replace("{R}", R)
    return text


def schema(pid):
    church = {
        "@context": "https://schema.org", "@type": "Church", "@id": SITE + "/#church",
        "name": NAME, "alternateName": ["LEAF Canada", "Life Eternal Asian Fellowship of Canada"],
        "description": PAGES["home"][2], "url": SITE + "/", "logo": SITE + "/assets/logo.png", "image": SITE + "/assets/share.png",
        "telephone": PHONE, "email": "robinwasti@leafcanada.org",
        "address": {"@type": "PostalAddress", "streetAddress": ADDR["street"], "addressLocality": ADDR["city"],
                    "addressRegion": ADDR["prov"], "postalCode": ADDR["postal"], "addressCountry": "CA"},
        "areaServed": ["Brampton", "Peel Region", "Greater Toronto Area"],
        "knowsLanguage": ["ur", "pa", "en"],
        "sameAs": [FACEBOOK, INSTAGRAM],
        "event": {"@type": "Event", "name": "Sunday Worship Service", "description": "Weekly worship in Urdu, Punjabi and English",
                  "eventSchedule": {"@type": "Schedule", "byDay": "https://schema.org/Sunday", "startTime": "16:00", "repeatFrequency": "P1W", "scheduleTimezone": "America/Toronto"},
                  "location": {"@type": "Place", "name": "Brampton Community Baptist Church", "address": f'{ADDR["street"]}, {ADDR["city"]}, {ADDR["prov"]} {ADDR["postal"]}'}},
    }
    out = [church]
    if pid == "home" and data.get("FAQ"):
        out.append({"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in data["FAQ"]]})
    if pid in ("events", "home"):
        for ev in data["EVENTS"]:
            if ev["date"] >= today and ev.get("iso"):
                out.append({"@context": "https://schema.org", "@type": "Event", "name": ev["title"], "startDate": ev["iso"],
                            "eventAttendanceMode": "https://schema.org/OfflineEventAttendanceMode",
                            "eventStatus": "https://schema.org/EventScheduled", "description": ev.get("text", ""),
                            "location": {"@type": "Place", "name": ev["place"].split(",")[0], "address": ev["place"]},
                            "organizer": {"@type": "Organization", "name": NAME, "url": SITE + "/"},
                            **({"image": SITE + "/" + ev["poster"]} if ev.get("poster") else {}),
                            **({"offers": {"@type": "Offer", "availability": "https://schema.org/SoldOut", "price": "0", "priceCurrency": "CAD", "url": SITE + "/events/"}} if ev.get("badge") == "Sold Out" else {})})
    return "\n".join(f'<script type="application/ld+json">{json.dumps(o, ensure_ascii=False)}</script>' for o in out)


LAYOUT = """<!DOCTYPE html>
<html lang="en-CA">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="LEAF Canada">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{site}/assets/share.png">
<meta property="og:locale" content="en_CA">
<meta name="twitter:card" content="summary_large_image">
<meta name="geo.region" content="CA-ON"><meta name="geo.placename" content="Brampton">
<link rel="icon" href="{R}assets/favicon.png">
<link rel="apple-touch-icon" href="{R}assets/apple-touch-icon.png">
<link rel="manifest" href="{R}manifest.webmanifest">
<meta name="theme-color" content="#1C6D17">
<meta name="color-scheme" content="light dark">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-title" content="LEAF Canada">
<meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">
<script async src="https://www.googletagmanager.com/gtag/js?id={ga}"></script>
<script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments)}}gtag("js",new Date());gtag("config","{ga}");</script>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Krona+One&family=Nunito+Sans:wght@300;400;700;800&display=swap">
<link rel="stylesheet" href="{R}assets/site.css?v={cssv}">
{schema}
</head>
<body>
{header}
<main>
<section class="page on" id="{pid}">
{body}
</section>
</main>
{footer}
<script>
{{
const menu=document.getElementById("menu"),nav=document.getElementById("nav");
menu.addEventListener("click",()=>{{const o=nav.classList.toggle("open");menu.setAttribute("aria-expanded",o)}});
document.querySelectorAll("nav a").forEach(a=>{{if(a.href.split("#")[0]===location.href.split("#")[0])a.setAttribute("aria-current","page")}});
document.getElementById("yr").textContent=new Date().getFullYear();
const n=new Date(),today=`${{n.getFullYear()}}-${{String(n.getMonth()+1).padStart(2,"0")}}-${{String(n.getDate()).padStart(2,"0")}}`;
const past=document.getElementById("past"),up=document.getElementById("up");
document.querySelectorAll(".ev[data-date]").forEach(ev=>{{if(ev.dataset.date<today&&!ev.classList.contains("past")){{
  if(ev.closest("#nextev"))document.getElementById("next").hidden=true;
  else if(past){{ev.classList.add("past");ev.classList.remove("big");past.prepend(ev)}}}}}});
if(up&&!up.querySelector(".ev"))up.innerHTML='<div class="empty">No events posted right now. Join us any Sunday at 4:00 PM.</div>';
document.querySelectorAll(".copy").forEach(b=>b.addEventListener("click",async()=>{{try{{await navigator.clipboard.writeText(b.dataset.copy);b.textContent="Copied!"}}catch(e){{b.textContent="Select and copy the email above"}}setTimeout(()=>b.textContent="Copy Email",2500)}}));
if("serviceWorker" in navigator)addEventListener("load",()=>navigator.serviceWorker.register("{R}sw.js").catch(()=>{{}}));
let deferred=null;addEventListener("beforeinstallprompt",ev=>{{ev.preventDefault();deferred=ev}});
const ib=document.getElementById("install");
if(ib)ib.addEventListener("click",async()=>{{if(deferred){{deferred.prompt();await deferred.userChoice;deferred=null}}else document.getElementById("install-help").hidden=false}});
if(matchMedia("(display-mode: standalone)").matches||navigator.standalone){{const i=document.getElementById("installed");if(i)i.hidden=false;document.querySelectorAll(".appbtn").forEach(a=>a.closest("p").hidden=true)}}
const track=(n,p)=>{{try{{gtag("event",n,p||{{}})}}catch(e){{}}}};
document.addEventListener("click",ev=>{{const a=ev.target.closest("a,button");if(!a)return;const h=a.getAttribute("href")||"",label=(a.textContent||"").trim().slice(0,60),page=location.pathname;
  if(a.dataset.zoom)track("zoom_link_request",{{service:a.dataset.zoom,page}});
  else if(/google\\.com\\/maps/.test(h))track("get_directions",{{label,page}});
  else if(h.startsWith("tel:"))track("phone_call",{{number:h.slice(4),page}});
  else if(h.startsWith("mailto:"))track("email_click",{{page}});
  else if(/wa\\.me/.test(h))track("whatsapp_click",{{page}});
  else if(/instagram\\.com/.test(h))track("social_click",{{network:"instagram",page}});
  else if(/facebook\\.com/.test(h))track("social_click",{{network:"facebook",page}});
  else if(a.classList.contains("copy"))track("copy_donation_email",{{page}});
  else if(a.id==="install")track("app_install_click",{{page}});
  else if(a.classList.contains("poster"))track("view_event_poster",{{label:a.querySelector("img")?.alt||"",page}});
  else if(a.closest(".times"))track("quick_link",{{label,page}});
  else if(a.classList.contains("cta"))track("plan_visit_click",{{page}});}},true);
addEventListener("appinstalled",()=>track("app_installed"));
document.querySelectorAll("#faq details").forEach(d=>d.addEventListener("toggle",()=>{{if(d.open)track("faq_open",{{question:d.querySelector("summary").textContent}})}}));
{extra}
}}
</script>
</body>
</html>
"""

# Old one-page links like /#about still work
HASH_FWD = "const old={" + ",".join(f'"{k}":"{v[0]}"' for k, v in PAGES.items() if v[0]) + "};const h=location.hash.slice(1);if(old[h])location.replace(old[h]);"


def build_app_home():
    """The simplified phone app screen (src/app.html) -> app/home/. The installed app opens here."""
    R = "../../"
    maps = "https://www.google.com/maps/search/?api=1&query=" + quote(f'Brampton Community Baptist Church, {ADDR["street"]} {ADDR["city"]} {ADDR["prov"]} {ADDR["postal"]}')
    evs = [{k: v for k, v in ev.items() if k in ("date", "time", "title", "place", "text", "badge", "contacts", "poster")} for ev in data["EVENTS"]]
    page = (read("app.html").replace("{R}", R).replace("{MAPS}", e(maps))
            .replace("{WA_SUNDAY}", e(f'https://wa.me/{data["WHATSAPP"]}?text={quote(data["ZOOM_MSG"]["sunday"])}'))
            .replace("{WA_PRAYER}", e(f'https://wa.me/{data["WHATSAPP"]}?text={quote(data["ZOOM_MSG"]["prayer"])}'))
            .replace("{EVENTS}", json.dumps(evs, ensure_ascii=False).replace("</", "<\\/")))
    os.makedirs(os.path.join(ROOT, "app", "home"), exist_ok=True)
    open(os.path.join(ROOT, "app", "home", "index.html"), "w").write(page)


def build():
    global CSSV
    import hashlib
    CSSV = hashlib.md5(read("site.css").encode()).hexdigest()[:8]
    header, footer = read("header.html"), read("footer.html")
    urls = []
    for pid, (folder, title, desc) in PAGES.items():
        R = "../" if folder else ""
        body = render_dynamic(read(f"pages/{pid}.html"))
        page = LAYOUT.format(ga=GA_ID, cssv=CSSV, title=e(title), desc=e(desc), url=SITE + "/" + folder, site=SITE, R=R, pid=pid,
                             schema=schema(pid), header=header, body=body, footer=footer,
                             extra=HASH_FWD if pid == "home" else "")
        page = links(page, R)
        out = os.path.join(ROOT, folder, "index.html")
        os.makedirs(os.path.dirname(out), exist_ok=True)
        open(out, "w").write(page)
        urls.append(SITE + "/" + folder)
    for old, new in REDIRECTS.items():
        os.makedirs(os.path.join(ROOT, old), exist_ok=True)
        open(os.path.join(ROOT, old, "index.html"), "w").write(
            f'<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>LEAF Canada</title>'
            f'<meta http-equiv="refresh" content="0; url=../{new}"><link rel="canonical" href="{SITE}/{new}">'
            f'<meta name="robots" content="noindex"></head><body><a href="../{new}">Continue to LEAF Canada</a></body></html>\n')
    build_app_home()
    open(os.path.join(ROOT, "assets", "site.css"), "w").write(read("site.css"))
    stamp = datetime.date.today().isoformat()
    open(os.path.join(ROOT, "sitemap.xml"), "w").write(
        '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' +
        "".join(f"  <url><loc>{u}</loc><lastmod>{stamp}</lastmod></url>\n" for u in urls) + "</urlset>\n")
    open(os.path.join(ROOT, "robots.txt"), "w").write(f"User-agent: *\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n")
    print("built", len(urls), "pages")


if __name__ == "__main__":
    build()
