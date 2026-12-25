"""Build calendar.ics per boy (school + football), served by GitHub Pages for calendar subscriptions."""
import json, os, hashlib, datetime as dt
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = {k: json.load(open(os.path.join(ROOT, "data", k + ".json"))) for k in ["homework", "agenda", "football", "football_changes", "football_events"]}
SUBJ = {"MATHEMATIQUES": "Maths", "FRANCAIS": "Français", "ANGLAIS": "English", "ESPAGNOL": "Espagnol", "HISTOIRE-GEOGRAPHIE": "Histoire-Géo",
        "PHYSIQUE-CHIMIE": "Physique-Chimie", "SVT": "SVT", "TECHNOLOGIE": "Technologie", "EPS": "Sport", "ARTS PLASTIQUES": "Arts plastiques",
        "EDUCATION MUSICALE": "Musique", "ARABE PN": "Arabe", "RELIGION PN": "Religion", "MATIERE SOCIALE PN": "Études sociales"}
STAMP = dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
def esc(s): return str(s).replace("\\", "\\\\").replace(";", "\\;").replace(",", "\\,").replace("\n", "\\n")
def fold(line):
    b = line.encode(); out = []
    while len(b) > 75:
        cut = 75
        while (b[cut] & 0xC0) == 0x80: cut -= 1
        out.append(b[:cut].decode()); b = b" " + b[cut:]
    out.append(b.decode()); return "\r\n".join(out)
def uid(*p): return hashlib.sha1("|".join(map(str, p)).encode()).hexdigest()[:20] + "@family-apps"
def d8(s): return s.replace("-", "")
def hm(s): return s.replace(":", "") + "00"
def t12(s): h, m = map(int, s.split(":")); return f"{h % 12 or 12}:{m:02d} {'AM' if h < 12 else 'PM'}"
def ev(lines, **kw): lines += ["BEGIN:VEVENT", f"UID:{kw['uid']}", f"DTSTAMP:{STAMP}"] + kw["body"] + ["END:VEVENT"]
DAYS = ["SU", "MO", "TU", "WE", "TH", "FR", "SA"]
def build(kid, today):
    L = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//Family apps//EN", "CALSCALE:GREGORIAN", "METHOD:PUBLISH",
         f"X-WR-CALNAME:{kid} · school & football", "X-WR-TIMEZONE:Africa/Cairo", "REFRESH-INTERVAL;VALUE=DURATION:PT6H", "X-PUBLISHED-TTL:PT6H"]
    for f in [x for x in D["football"] if x["kid"] == kid]:
        t0 = dt.date.fromisoformat(today)
        first = t0 + dt.timedelta(days=(f["dayNum"] - (t0.isoweekday() % 7)) % 7)
        start = f["gather"] or f["start"]
        body = [f"DTSTART;TZID=Africa/Cairo:{first:%Y%m%d}T{hm(start)}"]
        body.append(f"DTEND;TZID=Africa/Cairo:{first:%Y%m%d}T{hm(f['end'])}" if f["end"] else "DURATION:PT1H45M")
        desc = (f"Be there {t12(f['gather'])}, training starts {t12(f['start'])}" if f["gather"] else f"Training {t12(f['start'])}") + (f" until {t12(f['end'])}" if f["end"] else "") + (f". Kit: {f['kit']}" if f["kit"] else "") + (f". {f['note']}" if f["note"] else "")
        # One-date changes from the club replace the usual session that day.
        for c in [x for x in D["football_changes"] if x["kid"] == kid and dt.date.fromisoformat(x["date"]).isoweekday() % 7 == f["dayNum"]]:
            body.append(f"EXDATE;TZID=Africa/Cairo:{d8(c['date'])}T{hm(start)}")
        # Club breaks and match days cancel the usual sessions on those days (no training on a match day).
        for e in [x for x in D["football_events"] if x["kid"] == kid and x["type"] in ("off", "match")]:
            d = dt.date.fromisoformat(e["from"])
            while d <= dt.date.fromisoformat(e["to"]):
                if d.isoweekday() % 7 == f["dayNum"]:
                    body.append(f"EXDATE;TZID=Africa/Cairo:{d:%Y%m%d}T{hm(start)}")
                d += dt.timedelta(days=1)
        body += [f"RRULE:FREQ=WEEKLY;BYDAY={DAYS[f['dayNum']]}", f"SUMMARY:{esc('⚽ Football · ' + f['place'])}", f"LOCATION:{esc(f['place'])}", f"DESCRIPTION:{esc(desc)}"]
        ev(L, uid=uid(kid, "fb", f["dayNum"]), body=body)
    for c in [x for x in D["football_changes"] if x["kid"] == kid]:
        st = c["gather"] or c["start"]
        body = [f"DTSTART;TZID=Africa/Cairo:{d8(c['date'])}T{hm(st)}"]
        body.append(f"DTEND;TZID=Africa/Cairo:{d8(c['date'])}T{hm(c['end'])}" if c["end"] else "DURATION:PT2H")
        desc = (f"Be there {t12(c['gather'])}, training starts {t12(c['start'])}" if c["gather"] else f"Training {t12(c['start'])}") + (f" until {t12(c['end'])}" if c["end"] else "") + (f". {c['note']}" if c.get("note") else "")
        body += [f"SUMMARY:{esc('⚽ Football (changed) · ' + c['place'])}", f"LOCATION:{esc(c['place'])}", f"DESCRIPTION:{esc(desc)}"]
        ev(L, uid=uid(kid, "fbx", c["date"]), body=body)
    for e in [x for x in D["football_events"] if x["kid"] == kid]:
        end = dt.date.fromisoformat(e["to"]) + dt.timedelta(days=1)
        title = ("🏆 " if e["type"] == "match" else "🚫 ") + e["title"] + (f" ({e['when']})" if e.get("when") else "")
        body = [f"DTSTART;VALUE=DATE:{d8(e['from'])}", f"DTEND;VALUE=DATE:{end:%Y%m%d}", f"SUMMARY:{esc(title)}", "TRANSP:TRANSPARENT"]
        if e["type"] == "match" and not e.get("when"):
            body.append(f"DESCRIPTION:{esc('Time not given yet')}")
        ev(L, uid=uid(kid, "fbe", e["type"], e["from"]), body=body)
    for h in [x for x in D["homework"] if x["kid"] == kid]:
        n = SUBJ.get(h["subject"], h["subject"]); due = dt.date.fromisoformat(h["due"])
        title = f"📝 {n} test" if h["test"] else f"📚 {n} homework due"
        body = [f"DTSTART;VALUE=DATE:{due:%Y%m%d}", f"DTEND;VALUE=DATE:{due + dt.timedelta(days=1):%Y%m%d}", f"SUMMARY:{esc(title)}", f"DESCRIPTION:{esc(h['text'])}", "TRANSP:TRANSPARENT"]
        ev(L, uid=uid(kid, "hw", h["due"], h["subject"], h["text"][:40]), body=body)
    for a in [x for x in D["agenda"] if x["who"] in (kid, "Both")]:
        if a.get("time"):
            s, e = [x.strip() for x in a["time"].replace("–", "-").split("-")]
            body = [f"DTSTART;TZID=Africa/Cairo:{d8(a['start'])}T{hm(s)}", f"DTEND;TZID=Africa/Cairo:{d8(a['start'])}T{hm(e)}"]
        else:
            end = dt.date.fromisoformat(a["end"]) + dt.timedelta(days=1)
            body = [f"DTSTART;VALUE=DATE:{d8(a['start'])}", f"DTEND;VALUE=DATE:{end:%Y%m%d}", "TRANSP:TRANSPARENT"]
        icon = "📝" if ("preuve" in a["title"] or "xamen" in a["title"]) else "🏖️" if a["start"] != a["end"] else "📌"
        body.append(f"SUMMARY:{esc(icon + ' ' + a['title'])}")
        ev(L, uid=uid(kid, "ag", a["start"], a["title"]), body=body)
    L.append("END:VCALENDAR")
    return "\r\n".join(fold(l) for l in L) + "\r\n"
if __name__ == "__main__":
    today = dt.date.today().isoformat()
    for kid in ["Rasheed", "Soleiman"]:
        open(os.path.join(ROOT, kid.lower(), "calendar.ics"), "w", newline="").write(build(kid, today))
        print(kid, "ok")
