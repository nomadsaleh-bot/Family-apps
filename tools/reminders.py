"""Reminders and alarms for the family's phones, sent at exact times through Pushover (tools/push.py).

The list is kept encrypted in data/reminders.enc (same password and salt as the Nomad app): the repository is public.
Times are Cairo wall-clock times. People: nomad, soleiman, rasheed.

Change the list (any Claude chat; needs FAMILY_APP_PASSWORD from the private secret file):
  python3 tools/reminders.py list                       every reminder with its next time
  python3 tools/reminders.py next [N]                   the next N times anything goes off (default 15)
  python3 tools/reminders.py add --to nomad --at "2026-12-26 09:00" --text "Call the school"
  python3 tools/reminders.py add --to soleiman --kind medicine --times 08:00,20:00 --from 2026-12-26 --until 2027-01-01 \
        --title "💊 Panadol" --text "1 tablet after food"
  python3 tools/reminders.py add --to nomad --kind alarm --times 07:00 --days sun,mon,tue,wed,thu --text "Wake up"
  python3 tools/reminders.py edit <id> --times 09:00            (any add option; --clear-until / --clear-from remove a limit)
  python3 tools/reminders.py pause <id> | resume <id> | remove <id>
  Every change is committed and pushed, then the Reminders workflow is started so a reminder due soon is not missed.
  Add --no-push to only write the file.

Options: --to a,b   --kind alert|ring|alarm|medicine   --at "YYYY-MM-DD HH:MM" (one time)   --times HH:MM,HH:MM
         --days sun,mon,... (default every day)   --monthly 2,3 (days of every month, 1-28, never ends)   --dates YYYY-MM-DD,...   --from / --until YYYY-MM-DD
         --title   --text   --url   --sound (Pushover sound name; alarms default to the long "persistent")   --escalate-to nomad --after 15 --escalate-kind alert|alarm   --cc-kind alert|alarm|none
         A boy's medicine is always an alarm on his phone; by default the parent gets a one-beep note at the same time (cc)
         and an ALARM if the boy hasn't acknowledged after 15 min (so he can call him). If the parent asks for an alarm at medicine time too:
         --cc-kind alarm

Workflow only:
  python3 tools/reminders.py run [--window 15]          send what is due from now to now+window (sleeps until each exact minute)
  python3 tools/reminders.py test <person> [kind]       send a test

Football alerts are not in the list: they are worked out on every run from the club schedule (data/football*.json), so a change of
time, a break or a match day is followed by itself. data/football_alerts.json says who gets them and how many minutes before.
A match only gets an alert once its entry in data/football_events.json has a "start" (and optionally "gather", "place", "kit").

Logs print counts only, never the text of a reminder.
"""
import argparse, base64, datetime as dt, hashlib, hmac, json, os, re, secrets, subprocess, sys, time
from zoneinfo import ZoneInfo
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives import hashes

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import push

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FILE = os.path.join(ROOT, "data", "reminders.enc")
SENT = os.path.join(ROOT, "data", "reminders_sent.json")
TZ = ZoneInfo("Africa/Cairo")
APP = "https://nomadsaleh-bot.github.io/Family-apps/family/"
DAYS = ["mon", "tue", "wed", "thu", "fri", "sat", "sun"]
TITLE = {"alert": "🔔 Reminder", "ring": "🔔 Reminder", "alarm": "⏰ Alarm", "medicine": "💊 Medicine"}
LOOKBACK = dt.timedelta(minutes=20)  # a reminder whose run started late is still sent, once


# ---------- storage ----------
def key():
    page = open(os.path.join(ROOT, "family", "index.html")).read()
    salt = base64.b64decode(json.loads(re.search(r"const ENC = (\{.*?\});", page).group(1))["salt"])
    return PBKDF2HMAC(algorithm=hashes.SHA256(), length=32, salt=salt, iterations=600000).derive(os.environ["FAMILY_APP_PASSWORD"].encode())


def load(k):
    if not os.path.exists(FILE):
        return []
    e = json.load(open(FILE))
    return json.loads(AESGCM(k).decrypt(base64.b64decode(e["iv"]), base64.b64decode(e["data"]), None))


def save(k, items):
    iv = os.urandom(12)
    ct = AESGCM(k).encrypt(iv, json.dumps(items, ensure_ascii=False).encode(), None)
    with open(FILE, "w") as f:
        json.dump({"iv": base64.b64encode(iv).decode(), "data": base64.b64encode(ct).decode()}, f)


# ---------- times ----------
def occurrences(r, start, end):
    """Cairo-time occurrences of reminder r between start and end (aware datetimes), as (utc, local) pairs."""
    out = []
    if r.get("at"):
        loc = dt.datetime.fromisoformat(r["at"]).replace(tzinfo=TZ)
        if start < loc <= end:
            out.append(loc)
    else:
        d0, d1 = start.astimezone(TZ).date(), end.astimezone(TZ).date()
        if r.get("from"):
            d0 = max(d0, dt.date.fromisoformat(r["from"]))
        if r.get("until"):
            d1 = min(d1, dt.date.fromisoformat(r["until"]))
        dates = set(r.get("dates") or [])
        d = d0
        while d <= d1:
            ok = d.isoformat() in dates if dates else d.day in r["monthly"] if r.get("monthly") else DAYS[d.weekday()] in (r.get("days") or DAYS)
            if ok:
                for t in r.get("times", []):
                    h, m = map(int, t.split(":"))
                    loc = dt.datetime(d.year, d.month, d.day, h, m, tzinfo=TZ)
                    if start < loc <= end:
                        out.append(loc)
            d += dt.timedelta(days=1)
    return sorted(out)


# ---------- football ----------
def t12(s):
    h, m = map(int, s.split(":"))
    return f"{h % 12 or 12}:{m:02d} {'AM' if h < 12 else 'PM'}"


def football(day):
    """One-time alerts for the football of one Cairo date, following the same rules as the apps: a one-date change wins,
    then a match or club break replaces the usual session."""
    data = lambda n: json.load(open(os.path.join(ROOT, "data", n + ".json")))
    out, iso = [], day.isoformat()
    for kid, before in data("football_alerts").items():
        mine = lambda n: [x for x in data(n) if x["kid"] == kid]
        events = [e for e in mine("football_events") if e["from"] <= iso <= e["to"]]
        changes = [c for c in mine("football_changes") if c["date"] == iso]
        matches = [e for e in events if e["type"] == "match" and e.get("start")]
        usual = [] if events else [f for f in mine("football") if f["dayNum"] == day.isoweekday() % 7]
        for f in matches + (changes or usual):
            match = f.get("type") == "match"
            there = f.get("gather") or f["start"]
            at = dt.datetime.fromisoformat(f"{iso}T{there}") - dt.timedelta(minutes=before)
            lead = f"{before // 60} hour{'s' if before != 60 else ''}" if before % 60 == 0 else f"{before} minutes"
            text = f"Be there at {t12(there)}" + (f" ({'match' if match else 'practice'} starts at {t12(f['start'])})" if f.get("gather") else "")
            text += "".join(f"\n{icon} {f[k]}" for icon, k in (("📍", "place"), ("👕", "kit"), ("ℹ️", "note")) if f.get(k))
            out.append({"id": f"football-{kid.lower()}", "to": [kid.lower()], "kind": "alert", "at": at.strftime("%Y-%m-%dT%H:%M"),
                        "title": f"{'🏆 Match' if match else '⚽ Football'} in {lead}", "text": text,
                        "url": f"https://nomadsaleh-bot.github.io/Family-apps/{kid.lower()}/"})
    return out


def football_days(now, days):
    return [r for i in range(-1, days + 1) for r in football(now.astimezone(TZ).date() + dt.timedelta(days=i))]


def next_time(r, now):
    if r.get("paused"):
        return None
    for span in (2, 40, 400):
        o = occurrences(r, now, now + dt.timedelta(days=span))
        if o:
            return o[0]
    return None


def fmt(loc):
    return f"{loc:%a} {loc.day} {loc:%b} {loc.strftime('%I:%M %p').lstrip('0')}"


# ---------- git (workflow: claim each send so overlapping runs never send twice) ----------
def git(*a, check=True):
    return subprocess.run(["git", *a], cwd=ROOT, check=check, capture_output=True, text=True)


def sent_state():
    return json.load(open(SENT)) if os.path.exists(SENT) else {}


def claim(fp):
    for attempt in range(5):
        if git("pull", "-q", "--rebase", "origin", "main", check=False).returncode:
            git("rebase", "--abort", check=False)
            git("fetch", "-q", "origin", "main", check=False)
            git("reset", "-q", "--hard", "origin/main", check=False)
        st = sent_state()
        if fp in st:
            return False
        cut = time.time() - 3 * 86400
        st = {f: t for f, t in st.items() if t > cut}
        st[fp] = int(time.time())
        json.dump(st, open(SENT, "w"), indent=0, sort_keys=True)
        git("add", SENT)
        git("commit", "-q", "-m", "Reminder sent", check=False)
        if git("push", "-q", "origin", "HEAD:main", check=False).returncode == 0:
            return True
        git("reset", "-q", "--hard", "HEAD~1", check=False)
        time.sleep(2 + attempt * 3)
    return True  # could not record it: better one duplicate than a missed medicine


# ---------- run ----------
def deliver(r, loc):
    kind = r.get("kind", "alert")
    title = r.get("title") or TITLE[kind]
    text = r.get("text") or title
    rec = []
    for p in r["to"]:
        try:
            rid = push.send(p, title, text, kind, url=r.get("url") or APP, url_title="Open Nomad" if not r.get("url") else (r.get("url_title") or "Open"), sound=r.get("sound"))
            rec.append((p, rid))
        except Exception as e:
            print(f"send failed: {e}")
    cc = r.get("cc") or {}
    if cc.get("to") and cc.get("kind", "alert") != "none" and cc["to"] not in r["to"]:
        who = " and ".join(p.capitalize() for p in r["to"])
        try:
            push.send(cc["to"], f"{title} · {who}", f"{who}'s time: {text}", cc.get("kind", "alert"))
        except Exception as e:
            print(f"copy failed: {e}")
    return rec


def escalate(r, loc, rec):
    esc = r.get("escalate") or {}
    to = esc.get("to")
    if not to or to in r["to"] or not rec:
        return 0
    try:
        if any(push.receipt(rid).get("acknowledged") for _, rid in rec if rid):
            return 0
    except Exception as e:
        print(f"receipt check failed: {type(e).__name__}")
    who = " and ".join(p.capitalize() for p, _ in rec)
    title = r.get("title") or TITLE[r.get("kind", "alert")]
    push.send(to, f"⚠️ No answer from {who}", f"{who} hasn't acknowledged \"{title}\" ({fmt(loc)}).", esc.get("kind", "alarm"))
    return 1


def run(window):
    k = key()
    now = dt.datetime.now(dt.timezone.utc)
    items = [r for r in load(k) if not r.get("paused")]
    try:
        items += football_days(now, 1)
    except Exception as e:  # a mistake in the football files must never stop a medicine
        print(f"football alerts skipped: {type(e).__name__}")
    fp = lambda r, loc: hmac.new(k, f"{r['id']}|{loc.isoformat()}".encode(), hashlib.sha256).hexdigest()[:20]
    done = sent_state()
    due = sorted(((loc, r) for r in items for loc in occurrences(r, now - LOOKBACK, now + dt.timedelta(minutes=window))
                  if fp(r, loc) not in done), key=lambda x: x[0])
    print(f"Reminders: {len(items)} active, {len(due)} due in this window")
    if not due:
        return
    if not push.ready("nomad") and not os.environ.get("PUSHOVER_TOKEN"):
        print("Pushover keys are missing: add the PUSHOVER_TOKEN and PUSHOVER_USER_* secrets")
        return
    pending, sent, failed = [], 0, 0
    for loc, r in due:
        wait = (loc - dt.datetime.now(dt.timezone.utc)).total_seconds()
        if wait > 0:
            time.sleep(wait)
        if not claim(fp(r, loc)):
            continue
        rec = deliver(r, loc)
        sent += len(rec)
        failed += len(r["to"]) - len(rec)
        if r.get("kind") == "medicine" and (r.get("escalate") or {}).get("to"):
            pending.append((loc + dt.timedelta(minutes=int(r["escalate"].get("after", 15))), r, loc, rec))
    esc = 0
    for at, r, loc, rec in sorted(pending, key=lambda x: x[0]):
        wait = (at - dt.datetime.now(dt.timezone.utc)).total_seconds()
        if wait > 0:
            time.sleep(wait)
        esc += escalate(r, loc, rec)
    print(f"Sent {sent}, failed {failed}, escalated {esc}")
    if failed:
        sys.exit(1)


# ---------- editing ----------
def parse_args(argv):
    ap = argparse.ArgumentParser(add_help=False)
    ap.add_argument("cmd")
    ap.add_argument("rest", nargs="*")
    for o in ("to", "kind", "at", "times", "days", "dates", "monthly", "from", "until", "title", "text", "url", "sound", "escalate-to", "escalate-kind", "after", "cc-kind", "window"):
        ap.add_argument("--" + o)
    for f in ("no-push", "clear-until", "clear-from", "all"):
        ap.add_argument("--" + f, action="store_true")
    return ap.parse_args(argv)


def apply(r, a):
    if a.to:
        r["to"] = [p.strip().lower() for p in a.to.split(",")]
        bad = [p for p in r["to"] if p not in push.PEOPLE]
        if bad:
            sys.exit(f"Unknown person: {', '.join(bad)} (use {', '.join(push.PEOPLE)})")
    if a.kind:
        if a.kind not in push.KINDS:
            sys.exit("kind must be alert, ring, alarm or medicine")
        r["kind"] = a.kind
    if a.at:
        r["at"] = dt.datetime.fromisoformat(a.at.replace(" ", "T")).strftime("%Y-%m-%dT%H:%M")
        for f in ("times", "days", "dates", "monthly", "from", "until"):
            r.pop(f, None)
    if a.times:
        r["times"] = [dt.time.fromisoformat(t.strip().zfill(5)).strftime("%H:%M") for t in a.times.split(",")]
        r.pop("at", None)
    if a.days:
        r["days"] = DAYS if a.days in ("daily", "every") else [d.strip().lower()[:3] for d in a.days.split(",")]
    if a.dates:
        r["dates"] = [dt.date.fromisoformat(d.strip()).isoformat() for d in a.dates.split(",")]
    if a.monthly:
        r["monthly"] = sorted({int(d) for d in a.monthly.split(",")})
        if not all(1 <= d <= 28 for d in r["monthly"]):
            sys.exit("--monthly takes days from 1 to 28, so that every month has them")
    picked = [f for f in ("days", "dates", "monthly") if getattr(a, f)]
    if len(picked) > 1:
        sys.exit("Use only one of --days, --dates, --monthly")
    if picked:  # the newest choice replaces the older one
        for f in {"days", "dates", "monthly"} - set(picked):
            r.pop(f, None)
    for f in ("from", "until"):
        v = getattr(a, f)
        if v:
            r[f] = dt.date.fromisoformat(v).isoformat()
    if a.clear_until:
        r.pop("until", None)
    if a.clear_from:
        r.pop("from", None)
    for f in ("title", "text", "url", "sound"):
        v = getattr(a, f)
        if v is not None:
            r[f] = v
    kid_med = r.get("kind") == "medicine" and "nomad" not in r.get("to", [])
    if kid_med and "escalate" not in r:
        r["escalate"] = {"to": "nomad", "after": 15, "kind": "alarm"}
    if kid_med and "cc" not in r:
        r["cc"] = {"to": "nomad", "kind": "alert"}  # parent's rule: he gets a one-beep note at the same time, unless he asks for an alarm
    if a.escalate_to or a.after or a.escalate_kind:
        e = r.get("escalate") or {}
        r["escalate"] = {"to": (a.escalate_to or e.get("to") or "nomad").lower(), "after": int(a.after or e.get("after") or 15),
                         "kind": a.escalate_kind or e.get("kind") or "alarm"}
    if a.cc_kind:
        r["cc"] = {"to": (r.get("cc") or {}).get("to", "nomad"), "kind": a.cc_kind}
    if not r.get("to"):
        sys.exit("Say who it is for: --to nomad|soleiman|rasheed")
    if not r.get("at") and not r.get("times"):
        sys.exit("Give a time: --at \"YYYY-MM-DD HH:MM\" or --times HH:MM")
    return r


def publish(msg):
    git("add", FILE)
    if git("diff", "--cached", "--quiet", check=False).returncode == 0:
        return print("No change to publish")
    git("commit", "-q", "-m", msg)
    for _ in range(4):
        if git("pull", "-q", "--rebase", "origin", "main", check=False).returncode == 0 and git("push", "-q", "origin", "HEAD:main", check=False).returncode == 0:
            break
        time.sleep(3)
    else:
        sys.exit("Could not push: the change is committed locally only")
    s = subprocess.run(["gh", "api", "-X", "POST", "repos/nomadsaleh-bot/Family-apps/actions/workflows/reminders.yml/dispatches", "-f", "ref=main"],
                       capture_output=True, text=True)
    print("Pushed; reminders run started" if s.returncode == 0 else "Pushed; could not start the run (the outside timer will pick it up within 10 minutes)")


def show(r, now):
    nt = next_time(r, now)
    when = r.get("at") and "once" or f"{','.join(r['times'])} " + ("on " + ",".join(r["dates"]) if r.get("dates") else
           "on day " + ",".join(map(str, r["monthly"])) + " of every month" if r.get("monthly") else
           ("daily" if (r.get("days") or DAYS) == DAYS else ",".join(r["days"])))
    lim = " ".join(x for x in (r.get("from") and f"from {r['from']}", r.get("until") and f"until {r['until']}") if x)
    st = "PAUSED" if r.get("paused") else (f"next {fmt(nt)}" if nt else "finished")
    esc = (f" · copy to {r['cc']['to']} ({r['cc'].get('kind','alert')})" if r.get("cc") else "") + \
          (f" · {r['escalate']['to']} told ({r['escalate'].get('kind','alert')}) if no answer after {r['escalate']['after']} min" if r.get("escalate") else "")
    print(f"{r['id']}  {r.get('kind','alert'):8} → {','.join(r['to']):16} {when} {lim}  [{st}]{esc}\n    {r.get('title') or TITLE[r.get('kind','alert')]} · {r.get('text','')}")


def main(argv):
    a = parse_args(argv)
    if a.cmd == "run":
        return run(int(a.window or 15))
    if a.cmd == "test":
        who = a.rest[0] if a.rest else "nomad"
        kind = a.rest[1] if len(a.rest) > 1 else "alert"
        snd = a.rest[2] if len(a.rest) > 2 and a.rest[2] != "default" else None
        if snd:
            push.send(who, f"🔊 Sound sample: {snd}", "Tell Claude if you want this one for alarms.", "alert", sound=snd)
            return print("sound sample sent")
        push.send(who, {"alert": "Nomad alerts are working ✅", "ring": "🔔 Test ring", "alarm": "⏰ Test alarm", "medicine": "💊 Test medicine alarm"}[kind],
                  "Acknowledge it to stop the ringing." if kind != "alert" else "Reminders and Pronote news will arrive like this.", kind)
        return print(f"test {kind} sent")
    k = key()
    items = load(k)
    now = dt.datetime.now(TZ)
    if a.cmd == "list":
        live = [r for r in items if a.all or next_time(r, now) or r.get("paused")]
        for r in sorted(live, key=lambda r: next_time(r, now) or dt.datetime.max.replace(tzinfo=TZ)):
            show(r, now)
        return print(f"{len(live)} reminders" + ("" if a.all else f" ({len(items) - len(live)} finished, --all to see them)"))
    if a.cmd == "next":
        n = int(a.rest[0]) if a.rest else 15
        items = items + football_days(now, 21)
        occ = sorted(((loc, r) for r in items if not r.get("paused") for loc in occurrences(r, now, now + dt.timedelta(days=60))), key=lambda x: x[0])[:n]
        for loc, r in occ:
            print(f"{fmt(loc):22} {r.get('kind','alert'):8} → {','.join(r['to']):16} {r.get('title') or TITLE[r.get('kind','alert')]} · {r.get('text','')}  ({r['id']})")
        return
    if a.cmd == "add":
        r = apply({"id": "r-" + secrets.token_hex(3), "kind": "alert", "created": now.strftime("%Y-%m-%d %H:%M")}, a)
        items.append(r)
        msg = "Reminder added"
    elif a.cmd in ("edit", "pause", "resume", "remove"):
        if not a.rest:
            sys.exit("Give the reminder id (see: list)")
        m = [r for r in items if r["id"] == a.rest[0]]
        if not m:
            sys.exit("No reminder with that id")
        r = m[0]
        if a.cmd == "edit":
            apply(r, a)
        elif a.cmd == "pause":
            r["paused"] = True
        elif a.cmd == "resume":
            r.pop("paused", None)
        else:
            items.remove(r)
        msg = {"edit": "Reminder changed", "pause": "Reminder paused", "resume": "Reminder resumed", "remove": "Reminder removed"}[a.cmd]
    else:
        sys.exit(__doc__)
    save(k, items)
    if a.cmd != "remove":
        show(r, now)
    print(msg)
    if not a.no_push:
        publish(msg)


if __name__ == "__main__":
    main(sys.argv[1:])
