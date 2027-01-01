"""Daily push reminders for the LEAF Canada app (run by .github/workflows/reminders.yml).

Each morning this books today's notifications with OneSignal:
  * one morning reminder (11:00 AM by default) listing everything happening today
  * one reminder 15 minutes before each service, prayer meeting and event

It reads src/data.json: EVENTS, CANCELLED and PUSH (app_id, morning, minutes_before).
The OneSignal API key comes from the ONESIGNAL_API_KEY repository secret, never from a file.
Run with --test to send one test notification right away.
"""
import datetime as dt
import json
import os
import re
import sys
import urllib.error
import urllib.request
import uuid
from zoneinfo import ZoneInfo

TZ = ZoneInfo("America/Toronto")
SITE = "https://www.leafcanada.org"
APP = SITE + "/app/home/"
ICON = SITE + "/assets/icon-192.png"
CHURCH = "Brampton Community Baptist Church"

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
data = json.load(open(os.path.join(ROOT, "src", "data.json"), encoding="utf-8"))
cfg = data.get("PUSH", {})
APP_ID = cfg.get("app_id", "").strip()
KEY = os.environ.get("ONESIGNAL_API_KEY", "").strip()
MINUTES = int(cfg.get("minutes_before", 15))
MORNING = cfg.get("morning", "11:00")

# Weekly gatherings: weekday (Mon=0), start time, title, where, link in the app
WEEKLY = [
    dict(day="sunday", wd=6, at=(16, 0), title="Sunday Worship", place=CHURCH, url=APP + "#live",
         soon="starts in {m} minutes. Join us in person or tap to watch live."),
    dict(day="thursday", wd=3, at=(20, 0), title="Prayer Meeting", place="Online on Zoom", url=APP + "#home",
         soon="starts in {m} minutes on Zoom. Tap to request the Zoom link."),
]


def clock(t):
    return t.strftime("%I:%M %p").lstrip("0")


def parse_start(date, tstr):
    """'4:00 PM' or '10:00 PM – 12:00 AM' -> start datetime (Toronto time)."""
    y, m, d = map(int, date.split("-"))
    parts = re.findall(r"(\d{1,2}):(\d{2})\s*([AP]M)?", tstr, re.I)
    if not parts:
        return dt.datetime(y, m, d, 16, 0, tzinfo=TZ)
    h, mi, ap = parts[0]
    ap = (ap or parts[-1][2] or "PM").upper()
    return dt.datetime(y, m, d, int(h) % 12 + (12 if ap == "PM" else 0), int(mi), tzinfo=TZ)


def todays_items(day):
    items = []
    cancelled = {(c["day"], c["date"]) for c in data.get("CANCELLED", [])}
    for ev in data.get("EVENTS", []):
        if ev["date"] == day.isoformat():
            place = ev.get("place", "").split(",")[0].rstrip(".")
            items.append(dict(title=ev["title"], start=parse_start(ev["date"], ev["time"]), place=place,
                              url=APP + "#events", soon="starts in {m} minutes at " + place + "."))
    for w in WEEKLY:
        if day.weekday() != w["wd"] or (w["day"], day.isoformat()) in cancelled:
            continue
        start = dt.datetime(day.year, day.month, day.day, *w["at"], tzinfo=TZ)
        if any(abs((i["start"] - start).total_seconds()) < 3600 for i in items):
            continue  # a special event already replaces this gathering
        items.append(dict(title=w["title"], start=start, place=w["place"], url=w["url"], soon=w["soon"]))
    return sorted(items, key=lambda i: i["start"])


def send(heading, text, url, when=None, key=None):
    body = {
        "app_id": APP_ID,
        "included_segments": ["Total Subscriptions"],
        "target_channel": "push",
        "headings": {"en": heading},
        "contents": {"en": text},
        "url": url,
        "chrome_web_icon": ICON,
        "firefox_icon": ICON,
    }
    if when:
        body["send_after"] = when.isoformat()
    if key:
        body["idempotency_key"] = str(uuid.uuid5(uuid.NAMESPACE_URL, "leafcanada2:" + APP_ID + ":" + key))
    # Try OneSignal's standard "everyone" segments in turn (names differ between accounts)
    variants = [("Key", "Total Subscriptions", {}), ("Key", "Subscribed Users", {"target_channel": None}),
                ("Key", "Subscribed Users", {"target_channel": None, "isAnyWeb": True}),
                ("Key", "All", {"target_channel": None, "isAnyWeb": True})]
    for auth, seg, tweak in variants:
        body["included_segments"] = [seg]
        for k, v in tweak.items():
            if v is None: body.pop(k, None)
            else: body[k] = v
        if key:
            body["idempotency_key"] = str(uuid.uuid5(uuid.NAMESPACE_URL, "leafcanada6:" + APP_ID + ":" + seg + str(sorted(tweak)) + ":" + key))
        req = urllib.request.Request("https://api.onesignal.com/notifications", data=json.dumps(body).encode(),
                                     headers={"Authorization": auth + " " + KEY, "Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                out = r.read().decode()
        except urllib.error.HTTPError as err:
            out = err.read().decode()
        print(" ", seg, tweak, "|", heading, "|", when or "now", "|", out[:200])
        if json.loads(out or "{}").get("id"):
            return


def main():
    if not APP_ID or not KEY:
        print("Reminders are not set up yet (needs PUSH.app_id in src/data.json and the ONESIGNAL_API_KEY secret).")
        return
    now = dt.datetime.now(TZ)
    if "--test" in sys.argv:
        send("LEAF Canada", "Reminders are working! You'll get a reminder on the day of each service and event.", APP)
        return
    day = now.date()
    items = todays_items(day)
    print("Today", day, "->", [(i["title"], clock(i["start"])) for i in items] or "nothing scheduled")
    mh, mm = map(int, MORNING.split(":"))
    morning = dt.datetime(day.year, day.month, day.day, mh, mm, tzinfo=TZ)
    later = [i for i in items if i["start"] > morning + dt.timedelta(minutes=30)]
    if later and morning > now:
        if len(later) == 1:
            i = later[0]
            heading, text = "Today: " + i["title"], clock(i["start"]) + " · " + i["place"] + ". We hope to see you!"
        else:
            heading = "Today at LEAF Canada"
            text = " · ".join(i["title"] + " " + clock(i["start"]) for i in later)
        send(heading, text, later[0]["url"], morning, key=day.isoformat() + ":morning")
    for i in items:
        when = i["start"] - dt.timedelta(minutes=MINUTES)
        if when > now:
            send(i["title"], i["title"] + " " + i["soon"].format(m=MINUTES), i["url"], when,
                 key=day.isoformat() + ":soon:" + i["title"])


if __name__ == "__main__":
    main()
