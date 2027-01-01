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
NAME = "Life Eternal Asian Fellowship of Canada"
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
                       "Sunday School for children and small Bible study groups for South Asian youth at LEAF Canada in Brampton."),
    "donate": ("donate/", "Donate | LEAF Canada Church, Brampton",
               "Support LEAF Canada with your tithes and offerings by Interac e-Transfer to leafcanadas@gmail.com or in person after the Sunday service."),
    "visit": ("visit-us/", "Visit Us | LEAF Canada – 1989 North Park Dr., Brampton",
              "Visit LEAF Canada on Sundays at 4:00 PM at Brampton Community Baptist Church, 1989 North Park Dr., Brampton, ON L6S 5X5. Call 647-708-6815."),
}
PAGES["app"] = ("app/", "Get the LEAF Canada App | LEAF Canada, Brampton",
                 "Add LEAF Canada to your phone's home screen for quick access to service times, events, giving and directions. Free, with no app store needed.")
PAGES["privacy"] = ("privacy/", "Privacy | LEAF Canada", "How the LEAF Canada website uses Google Analytics to count visits, and how to opt out.")
# ---- Urdu pages ----
PAGES["ur-home"] = ("ur/", "LEAF Canada | برامپٹن میں اردو، پنجابی اور انگریزی میں عبادت کرنے والی جنوبی ایشیائی کلیسیا",
                    "LEAF Canada برامپٹن، اونٹاریو میں ایک جنوبی ایشیائی ایونجیلیکل کلیسیا ہے۔ ہر اتوار شام 4:00 بجے اردو، پنجابی اور انگریزی میں عبادت۔")
PAGES["ur-sunday-service"] = ("ur/sunday-service/", "اتوار کی عبادت اردو، پنجابی اور انگریزی میں | LEAF Canada، برامپٹن",
                              "ہر اتوار شام 4:00 بجے برامپٹن کمیونٹی بیپٹسٹ چرچ، 1989 North Park Dr. میں ہماری عبادت میں شامل ہوں۔")
PAGES["ur-visit"] = ("ur/visit-us/", "تشریف لائیں | LEAF Canada – 1989 North Park Dr.، برامپٹن",
                     "LEAF Canada میں ہر اتوار شام 4:00 بجے تشریف لائیں: برامپٹن کمیونٹی بیپٹسٹ چرچ، 1989 North Park Dr.، Brampton۔ فون 647-708-6815۔")
UR_PAIR = {"home": "ur-home", "sunday-service": "ur-sunday-service", "visit": "ur-visit"}
EN_PAIR = {v: k for k, v in UR_PAIR.items()}
GA_ID = "G-CK186SBEZ9"
# Google Business Profile ("Life Eternal Asian Fellowship of Canada" on Google Maps)
PLACE_ID = "ChIJaxXJesY9K4gRPnGDV6Bg3aM"
CHURCH_DIRECTIONS = "https://www.google.com/maps/dir/?api=1&destination=" + quote("Life Eternal Asian Fellowship of Canada") + "&destination_place_id=" + PLACE_ID
CHURCH_MAP = "https://www.google.com/maps/search/?api=1&query=" + quote("Life Eternal Asian Fellowship of Canada") + "&query_place_id=" + PLACE_ID
CHURCH_EMBED = "https://www.google.com/maps?q=" + quote("Life Eternal Asian Fellowship of Canada, 1989 N Park Dr, Brampton, ON") + "&output=embed"


def church_links(text):
    """Point every directions link / map for the church address at the Google Business Profile."""
    text = re.sub(r'https://www\.google\.com/maps/search/\?api=1&(?:amp;)?query=1989(?:\+|%20)North(?:\+|%20)Park[^"\']*', html.escape(CHURCH_DIRECTIONS), text)
    text = re.sub(r'https://www\.google\.com/maps\?q=1989\+North\+Park[^"\']*?output=embed', html.escape(CHURCH_EMBED), text)
    return text


def directions_for(place):
    return CHURCH_DIRECTIONS if "1989 North Park" in place or "1989 N Park" in place else "https://www.google.com/maps/search/?api=1&query=" + quote(place)
YT_CHANNEL = "UCfeJwE07gi8BBLKZIKp2q4w"          # LEAF Canada YouTube channel ID
YT_URL = "https://www.youtube.com/@LeafCanada-371/streams"
PAGES["live"] = ("live/", "Watch Live | LEAF Canada Sunday Service Live Stream",
                 "Watch the LEAF Canada Sunday service live online every Sunday at 4:00 PM, and watch past services in Urdu, Punjabi and English.")
PRAYER_EMAIL = "robinwasti@leafcanada.org"   # prayer request form sends here
REVIEW_URL = "https://g.page/r/CT5xg1egYN2jEBM/review"
PAGES["prayer-request"] = ("prayer-request/", "Prayer Request | LEAF Canada Church, Brampton",
                           "Send a private prayer request to the pastors of LEAF Canada, a South Asian church in Brampton.")
# Old pages that now live elsewhere
REDIRECTS = {"youth-ministry/": "children-youth/"}

e = lambda t: html.escape(str(t), quote=True)
data = json.load(open(os.path.join(SRC, "data.json")))
read = lambda p: open(os.path.join(SRC, p)).read()
MON = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()
DAY = "Monday Tuesday Wednesday Thursday Friday Saturday Sunday".split()
today = datetime.date.today().isoformat()



# ---------- Add to Calendar ----------
CAL_DIR = os.path.join(ROOT, "assets", "cal")


def _parse_times(date, tstr, default_hours=2):
    """'4:00 PM' or '4:00 – 7:00 PM' -> (start datetime, end datetime)."""
    y, m, d = map(int, date.split("-"))
    parts = re.findall(r"(\d{1,2}):(\d{2})\s*([AP]M)?", tstr, re.I)
    ampm_last = (parts[-1][2] or "PM").upper() if parts else "PM"
    def to_dt(h, mi, ap):
        h = int(h) % 12 + (12 if (ap or ampm_last).upper() == "PM" else 0)
        return datetime.datetime(y, m, d, h, int(mi))
    if not parts:
        start = datetime.datetime(y, m, d, 16, 0)
        return start, start + datetime.timedelta(hours=default_hours)
    start = to_dt(*parts[0])
    end = to_dt(*parts[1]) if len(parts) > 1 else start + datetime.timedelta(hours=default_hours)
    if end <= start:
        end += datetime.timedelta(days=1)  # e.g. 10:00 PM – 12:00 AM
    return start, end


def _ics_escape(t):
    return str(t).replace("\\", "\\\\").replace(";", "\\;").replace(",", "\\,").replace("\n", "\\n")


def write_ics(name, title, start, end, place, desc, rrule=None):
    os.makedirs(CAL_DIR, exist_ok=True)
    f = lambda dt: dt.strftime("%Y%m%dT%H%M%S")
    lines = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//LEAF Canada//Website//EN", "CALSCALE:GREGORIAN", "METHOD:PUBLISH",
             "BEGIN:VEVENT", f"UID:{name}@leafcanada.org", "DTSTAMP:" + start.strftime("%Y%m%dT%H%M%S") + "Z",
             f"DTSTART;TZID=America/Toronto:{f(start)}", f"DTEND;TZID=America/Toronto:{f(end)}",
             "SUMMARY:" + _ics_escape(title), "LOCATION:" + _ics_escape(place), "DESCRIPTION:" + _ics_escape(desc),
             "URL:" + SITE + "/"]
    if rrule:
        lines.append("RRULE:" + rrule)
    lines += ["BEGIN:VALARM", "TRIGGER:-PT1H", "ACTION:DISPLAY", "DESCRIPTION:" + _ics_escape(title), "END:VALARM", "END:VEVENT", "END:VCALENDAR"]
    open(os.path.join(CAL_DIR, name + ".ics"), "w").write("\r\n".join(lines) + "\r\n")
    return f"assets/cal/{name}.ics"


def cal_links(name, title, start, end, place, desc, rrule=None):
    ics = write_ics(name, title, start, end, place, desc, rrule)
    f = lambda dt: dt.strftime("%Y%m%dT%H%M%S")
    g = ("https://calendar.google.com/calendar/render?action=TEMPLATE&text=" + quote(title) + "&dates=" + f(start) + "/" + f(end)
         + "&ctz=America/Toronto&location=" + quote(place) + "&details=" + quote(desc + "\n" + SITE + "/") + (("&recur=" + quote("RRULE:" + rrule)) if rrule else ""))
    return ics, g


def cal_buttons(name, title, start, end, place, desc, rrule=None, cls="btn line sm"):
    ics, g = cal_links(name, title, start, end, place, desc, rrule)
    return (f'<details class="cal"><summary class="{cls}">Add to Calendar</summary><div class="calmenu">'
            f'<a href="{e(g)}" target="_blank" rel="noopener" data-cal="google">Google Calendar</a>'
            f'<a href="{{R}}{ics}" download data-cal="ics">Apple / Outlook / Phone</a></div></details>')


def slug(t):
    return re.sub(r"[^a-z0-9]+", "-", t.lower()).strip("-")


SERVICE_CAL = None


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
        poster = f'<a class="poster up-only" href="{{R}}{e(ev["poster"])}" target="_blank" rel="noopener" aria-label="View the {e(ev["title"])} poster"><img src="{{R}}{e(ev["poster"])}" alt="{e(ev["title"])} poster" loading="lazy"><span class="zoom" aria-hidden="true">⤢</span></a>'
    text = f'<p>{e(ev["text"])}</p>' if ev.get("text") else ""
    cls = "ev" + (" past" if past else "") + (" big" if poster and not past else "")
    calb = ""
    if not past:
        st, en = _parse_times(ev["date"], ev["time"])
        calb = cal_buttons(ev["date"] + "-" + slug(ev["title"]), ev["title"], st, en, ev["place"], ev.get("text", ""))
    return (f'<div class="{cls}" data-date="{ev["date"]}"><div class="d"><b>{d}</b><span>{MON[m-1]} {y}</span></div>'
            f'<div class="head"><h3>{e(ev["title"])}<span class="up-only">{badge}</span></h3>'
            f'<div class="meta">{day} · {e(ev["time"])}<span class="place"><span class="sep"> · </span>{e(ev["place"])}</span></div></div>'
            f'{poster}'
            f'<div class="body">{text}<div class="up-only">{contacts}'
            f'<div class="evbtns"><a class="btn line sm" href="{e(directions_for(ev["place"]))}" target="_blank" rel="noopener">Get Directions</a>{calb}</div></div></div></div>')


def render_dynamic(body):
    for c in data.get("CANCELLED", []):
        if c["date"] >= today and c["day"] == "thursday" and "<h1>Prayer Meetings</h1>" in body:
            note = (f'<div class="wrap" style="padding:0 clamp(16px,4vw,50px)"><div class="notice" data-until="{c["date"]}">⚠️ {e(c["en"])}</div></div>'
                    '<script>document.querySelectorAll(".notice[data-until]").forEach(n=>{const d=new Date(),t=d.getFullYear()+"-"+String(d.getMonth()+1).padStart(2,"0")+"-"+String(d.getDate()).padStart(2,"0");if(n.dataset.until<t)n.parentNode.remove()})</script>')
            body = body.replace('<div class="band">', note + '\n  <div class="band">', 1)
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
    if "{{CAL_SUNDAY}}" in body or "{{CAL_PRAYER}}" in body:
        nd = lambda wd: datetime.date.today() + datetime.timedelta(days=(wd - datetime.date.today().weekday()) % 7)
        su, th = nd(6), nd(3)
        body = body.replace("{{CAL_SUNDAY}}", cal_buttons("weekly-sunday-service", "LEAF Canada Sunday Worship",
            datetime.datetime(su.year, su.month, su.day, 16), datetime.datetime(su.year, su.month, su.day, 18),
            "Brampton Community Baptist Church, 1989 North Park Dr., Brampton, ON L6S 5X5",
            "Weekly worship in Urdu, Punjabi and English.", "FREQ=WEEKLY;BYDAY=SU", cls="btn line"))
        body = body.replace("{{CAL_PRAYER}}", cal_buttons("weekly-prayer-meeting", "LEAF Canada Prayer Meeting (Zoom)",
            datetime.datetime(th.year, th.month, th.day, 20), datetime.datetime(th.year, th.month, th.day, 21),
            "Online (Zoom)", "Weekly prayer meeting on Zoom. Message us on WhatsApp at 647-708-6815 for the link.", "FREQ=WEEKLY;BYDAY=TH", cls="btn line"))
    body = body.replace('<div class="band verse" id="verse">', '<script type="application/json" id="verses">' + json.dumps(data.get("VERSES", {}), ensure_ascii=False).replace("</", "<\\/") + '</script>\n  <div class="band verse" id="verse">')
    body = body.replace("{{YT_URL}}", YT_URL).replace("{{YT_PLAYLIST}}", "UULV" + YT_CHANNEL[2:]).replace("{{YT_CHANNEL}}", YT_CHANNEL)
    body = body.replace("{{PRAYER_EMAIL}}", PRAYER_EMAIL).replace("{{REVIEW_URL}}", REVIEW_URL)
    body = body.replace('<div id="faq"></div>', '<div id="faq">' + "".join(
        f'<details><summary>{e(q)}</summary><p>{e(a)}</p></details>' for q, a in data.get("FAQ", [])) + "</div>")
    body = body.replace('<div id="faith"></div>', '<div id="faith">' + "".join(
        f'<details><summary>{e(h)}</summary>' + "".join(f"<p>{e(p)}</p>" for p in ps) + "</details>" for h, ps in data["FAITH"]) + "</div>")
    # Zoom request buttons -> WhatsApp with a prepared message
    body = re.sub(r'data-zoom="(\w+)" href="[^"]*"',
                  lambda m: f'data-zoom="{m.group(1)}" href="https://wa.me/{data["WHATSAPP"]}?text={quote(data["ZOOM_MSG"][m.group(1)])}"', body)
    return body


def links(text, R):
    text = text.replace("{{REVIEW_URL}}", REVIEW_URL)
    for pid, (folder, *_ ) in PAGES.items():
        text = text.replace(f'href="#{pid}"', f'href="{R}{folder}"' if folder or R else f'href="./"')
    text = text.replace('src="assets/', f'src="{R}assets/').replace('href="assets/', f'href="{R}assets/').replace("{R}", R)
    return text


def schema(pid):
    church = {
        "@context": "https://schema.org", "@type": "Church", "@id": SITE + "/#church",
        "name": NAME, "alternateName": ["LEAF Canada", "Life Eternal Asian Fellowship Canada"],
        "description": PAGES["home"][2], "url": SITE + "/", "logo": SITE + "/assets/logo.png", "image": SITE + "/assets/share.png",
        "hasMap": CHURCH_MAP, "telephone": PHONE, "email": "robinwasti@leafcanada.org",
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
<html lang="{lang}" dir="{dir}">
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
<meta property="og:locale" content="{locale}">
{alts}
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
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Krona+One&family=Nunito+Sans:wght@300;400;700;800{urfont}&display=swap">
{langfont}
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
  else if(/g\\.page|google\\.com\\/maps\\/place.*review/.test(h)&&/review/.test(h))track("google_review_click",{{page}});
  else if(/instagram\\.com/.test(h))track("social_click",{{network:"instagram",page}});
  else if(/facebook\\.com/.test(h))track("social_click",{{network:"facebook",page}});
  else if(a.classList.contains("copy"))track("copy_donation_email",{{page}});
  else if(a.id==="install")track("app_install_click",{{page}});
  else if(a.classList.contains("poster"))track("view_event_poster",{{label:a.querySelector("img")?.alt||"",page}});
  else if(a.closest(".times"))track("quick_link",{{label,page}});
  else if(a.classList.contains("cta"))track("plan_visit_click",{{page}});}},true);
if(/[?&]sent=1/.test(location.search)&&document.getElementById("sent")){{document.getElementById("sent").hidden=false;document.getElementById("prayer-form").hidden=true;track("prayer_request_sent")}}
const pf=document.getElementById("prayer-form");if(pf)pf.addEventListener("submit",()=>track("prayer_request_submit"));
addEventListener("appinstalled",()=>track("app_installed"));
document.querySelectorAll("#faq details").forEach(d=>d.addEventListener("toggle",()=>{{if(d.open)track("faq_open",{{question:d.querySelector("summary").textContent}})}}));
// ---- poster pop-up ----
document.addEventListener("click",ev=>{{const a=ev.target.closest("a.poster");if(!a||ev.ctrlKey||ev.metaKey)return;ev.preventDefault();
  let d=document.getElementById("lb");if(!d){{d=document.createElement("dialog");d.id="lb";d.innerHTML='<button type="button" class="lbx" aria-label="Close">✕</button><img alt="">';document.body.appendChild(d);
    d.addEventListener("click",e=>{{if(e.target===d||e.target.classList.contains("lbx"))d.close()}})}}
  const im=d.querySelector("img");im.src=a.href;im.alt=a.querySelector("img").alt;d.showModal()}});
// ---- live service window: Sundays 3:45-6:30 PM Toronto time ----
(()=>{{const tz=new Date(new Date().toLocaleString("en-US",{{timeZone:"America/Toronto"}}));const mins=tz.getHours()*60+tz.getMinutes();
const live=tz.getDay()===0&&mins>=225+720&&mins<=390+720;if(live)document.documentElement.classList.add("is-live");
const lp=document.getElementById("live-player");if(!lp)return;
const show=()=>{{document.getElementById("live-frame").src="https://www.youtube.com/embed/live_stream?channel={yt}&autoplay=1&mute=1";lp.hidden=false;document.getElementById("offair").hidden=true;
  document.getElementById("live-text").textContent=live?"We're live now — welcome!":"Showing our live stream (if we're not live yet, check back at 4:00 PM)";track("watch_live",{{live}})}};
if(live)show();document.getElementById("check-live").addEventListener("click",show);
const cd=document.getElementById("countdown");const upd=()=>{{const t=new Date(new Date().toLocaleString("en-US",{{timeZone:"America/Toronto"}}));const n=new Date(t);n.setHours(16,0,0,0);n.setDate(n.getDate()+((7-n.getDay())%7));if(n<=t)n.setDate(n.getDate()+7);
  const s=Math.floor((n-t)/1000),d=Math.floor(s/86400),h=Math.floor(s%86400/3600),m=Math.floor(s%3600/60);cd.innerHTML=`<span>Next service in</span><b>${{d}}d ${{h}}h ${{m}}m</b><span>Sunday, 4:00 PM</span>`}};upd();setInterval(upd,30000);
}})();
// ---- seasonal theme + verse of the week ----
(()=>{{const vj=document.getElementById("verses");const V=vj?JSON.parse(vj.textContent):null;
const now=new Date(),y=now.getFullYear(),md=(now.getMonth()+1)*100+now.getDate(),day=d=>Math.floor(d/864e5);
const easter=yr=>{{const a=yr%19,b=Math.floor(yr/100),c=yr%100,d=Math.floor(b/4),e=b%4,f=Math.floor((b+8)/25),g=Math.floor((b-f+1)/3),h=(19*a+b-d-g+15)%30,i=Math.floor(c/4),k=c%4,l=(32+2*e+2*i-h-k)%7,m=Math.floor((a+11*h+22*l)/451),mo=Math.floor((h+l-7*m+114)/31),da=((h+l-7*m+114)%31)+1;return new Date(yr,mo-1,da)}};
const diff=day(now-easter(y)+now.getTimezoneOffset()*-6e4);
const oct1=new Date(y,9,1),tg=new Date(y,9,1+((8-oct1.getDay())%7)+7),tdiff=Math.round((now-tg)/864e5);
let s=null;
if(md>=1231||md<=106)s="newyear";else if(md>=1201)s="christmas";
else if(diff>=-7&&diff<0)s="holyweek";else if(diff>=0&&diff<=7)s="easter";
else if(tdiff>=-3&&tdiff<=1)s="thanksgiving";
if(s)document.documentElement.classList.add("season-"+s);
if(!V)return;const set=(id,t)=>{{const el=document.getElementById(id);if(el)el.textContent=t}};
if(s&&V.seasons[s]){{const S=V.seasons[s];set("vlabel",S.label);set("vtext","“"+S.text+"”");set("vref",S.ref);
  const eb=document.querySelector(".hero .eyebrow");if(eb&&S.eyebrow&&document.documentElement.lang.startsWith("en"))eb.textContent=S.eyebrow;
  const b=document.getElementById("vbtn");if(b&&S.btn){{b.textContent=S.btn[0];const tgt=document.querySelector('nav a[href$="'+S.btn[1].slice(1).replace("visit","visit-us")+'/"]');if(tgt)b.href=tgt.getAttribute("href")}}}}
else{{const jan1=new Date(y,0,1),wk=Math.floor((day(now)-day(jan1)+jan1.getDay())/7);const v=V.weekly[(y*53+wk)%V.weekly.length];set("vtext","“"+v[0]+"”");set("vref",v[1])}}
}})();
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
    maps = CHURCH_DIRECTIONS
    evs = []
    for ev in data["EVENTS"]:
        x = {k: v for k, v in ev.items() if k in ("date", "time", "title", "place", "text", "badge", "contacts", "poster")}
        x["dir"] = directions_for(ev["place"])
        if ev["date"] >= today:
            st, en = _parse_times(ev["date"], ev["time"])
            x["ics"], x["gcal"] = cal_links(ev["date"] + "-" + slug(ev["title"]), ev["title"], st, en, ev["place"], ev.get("text", ""))
        evs.append(x)
    nd = lambda wd: datetime.date.today() + datetime.timedelta(days=(wd - datetime.date.today().weekday()) % 7)
    su, th = nd(6), nd(3)
    sun_ics, sun_g = cal_links("weekly-sunday-service", "LEAF Canada Sunday Worship", datetime.datetime(su.year, su.month, su.day, 16),
        datetime.datetime(su.year, su.month, su.day, 18), "Brampton Community Baptist Church, 1989 North Park Dr., Brampton, ON L6S 5X5",
        "Weekly worship in Urdu, Punjabi and English.", "FREQ=WEEKLY;BYDAY=SU")
    thu_ics, thu_g = cal_links("weekly-prayer-meeting", "LEAF Canada Prayer Meeting (Zoom)", datetime.datetime(th.year, th.month, th.day, 20),
        datetime.datetime(th.year, th.month, th.day, 21), "Online (Zoom)",
        "Weekly prayer meeting on Zoom. Message us on WhatsApp at 647-708-6815 for the link.", "FREQ=WEEKLY;BYDAY=TH")
    page = (read("app.html").replace("{R}", R).replace("{MAPS}", e(maps))
            .replace("{WA_SUNDAY}", e(f'https://wa.me/{data["WHATSAPP"]}?text={quote(data["ZOOM_MSG"]["sunday"])}'))
            .replace("{WA_PRAYER}", e(f'https://wa.me/{data["WHATSAPP"]}?text={quote(data["ZOOM_MSG"]["prayer"])}'))
            .replace("{EVENTS}", json.dumps(evs, ensure_ascii=False).replace("</", "<\\/"))
            .replace("{PUSH_APP_ID}", data.get("PUSH", {}).get("app_id", ""))
            .replace("{CANCELLED}", json.dumps(data.get("CANCELLED", []), ensure_ascii=False).replace("</", "<\\/"))
            .replace("{VERSES}", json.dumps(data.get("VERSES", {}), ensure_ascii=False).replace("</", "<\\/"))
            .replace("{SUN_ICS}", R + sun_ics).replace("{SUN_G}", e(sun_g)).replace("{THU_ICS}", R + thu_ics).replace("{THU_G}", e(thu_g))
            .replace("{REVIEW_URL}", REVIEW_URL).replace("{GA}", GA_ID).replace("{EMBED}", html.escape(CHURCH_EMBED)).replace("{YT}", YT_CHANNEL))
    os.makedirs(os.path.join(ROOT, "app", "home"), exist_ok=True)
    open(os.path.join(ROOT, "app", "home", "index.html"), "w").write(page)


def build():
    global CSSV
    import hashlib
    CSSV = hashlib.md5(read("site.css").encode()).hexdigest()[:8]
    header, footer = read("header.html"), read("footer.html")
    ur_header, ur_footer = read("ur/header.html"), read("ur/footer.html")
    urls = []
    for pid, (folder, title, desc) in PAGES.items():
        R = "../" * folder.count("/")
        ur = pid.startswith("ur-")
        pair = EN_PAIR.get(pid) if ur else UR_PAIR.get(pid)
        lang_link = "#" + (pair or ("home" if ur else "ur-home"))
        alts = ""
        if pair:
            en_f, ur_f = (PAGES[pair][0], folder) if ur else (folder, PAGES[pair][0])
            alts = (f'<link rel="alternate" hreflang="en-CA" href="{SITE}/{en_f}">\n<link rel="alternate" hreflang="ur" href="{SITE}/{ur_f}">\n'
                    f'<link rel="alternate" hreflang="x-default" href="{SITE}/{en_f}">')
        body = render_dynamic(read(f"ur/pages/{pid}.html" if ur else f"pages/{pid}.html"))
        page = LAYOUT.format(yt=YT_CHANNEL, ga=GA_ID, cssv=CSSV, title=e(title), desc=e(desc), url=SITE + "/" + folder, site=SITE, R=R, pid=pid,
                             schema=schema(pid), header=(ur_header if ur else header).replace("{{LANG_LINK}}", lang_link), body=body, footer=(ur_footer if ur else footer),
                             lang="ur" if ur else "en-CA", dir="rtl" if ur else "ltr", locale="ur_PK" if ur else "en_CA", alts=alts,
                             urfont="&family=Noto+Nastaliq+Urdu:wght@400;700" if ur else "", langfont="" if ur else '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Noto+Nastaliq+Urdu:wght@700&text=%D8%A7%D8%B1%D8%AF%D9%88&display=swap">',
                             extra=HASH_FWD if pid == "home" else "")
        page = church_links(links(page, R))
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
