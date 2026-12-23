"""Fetch both boys' data from Pronote (one parent account) and write the app data files.

Usage: PRONOTE_USER=... PRONOTE_PASS=... [PRONOTE_PIN=...] python3 tools/fetch_pronote.py <private-dir>

Writes:
  <private-dir>/{grades,homework,timetable,carnet,resources}.json  (full data, never committed)
  data/{homework,timetable,resources}.json                           (kid-safe, used by the boys' apps)
agenda.json and football.json are kept as they are (school calendar and club schedule are not in Pronote's API).

Logs print counts only: the repository is public, so its Actions logs are public too.
"""
import datetime as dt, json, os, re, sys
import pronotepy

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
URL = os.environ.get("PRONOTE_URL", "https://e020000a.index-education.net/pronote/parent.html")
KIDS = {"rasheed": "Rasheed", "soleiman": "Soleiman"}
TEST_WORDS = re.compile(r"\b(évaluation|evaluation|contrôle|controle|interro|test|quiz|ds|devoir surveillé|examen|épreuve)\b", re.I)
CAIRO = dt.timezone(dt.timedelta(hours=2))


def num(s):
    try:
        return float(str(s).replace(",", "."))
    except (TypeError, ValueError):
        return None


def hm(t):
    return t.strftime("%H:%M") if t else None


def kid_of(child):
    n = (child.name or "").lower()
    for key, name in KIDS.items():
        if key in n:
            return name
    c = (getattr(child, "class_name", "") or "")
    return "Rasheed" if c.startswith("6") else "Soleiman" if c.startswith("3") else None


def login():
    kw = {}
    if os.environ.get("PRONOTE_PIN"):
        kw = {"account_pin": os.environ["PRONOTE_PIN"], "device_name": "Nomad app (GitHub)"}
    try:
        c = pronotepy.ParentClient(URL, username=os.environ["PRONOTE_USER"], password=os.environ["PRONOTE_PASS"], **kw)
    except pronotepy.MFAError:
        sys.exit("Pronote asks for a PIN (double authentication). Add the PRONOTE_PIN secret.")
    except Exception as e:  # message only, no data
        sys.exit(f"Pronote login failed: {type(e).__name__}. Check PRONOTE_USER and PRONOTE_PASS.")
    if not c.logged_in:
        sys.exit("Pronote login failed: wrong username or password.")
    return c


def main(priv):
    today = dt.datetime.now(CAIRO).date()
    c = login()
    out = {k: [] for k in ["grades", "homework", "timetable", "carnet", "resources"]}
    seen_res = set()
    for child in c.children:
        kid = kid_of(child)
        if not kid:
            continue
        c.set_child(child)

        # Homework: from a week ago to the end of the school year (holiday homework included).
        for h in c.homework(today - dt.timedelta(days=7)):
            files = [f.name for f in h.files]
            out["homework"].append({"kid": kid, "due": h.date.isoformat(), "subject": (h.subject.name or "").upper(),
                                    "text": h.description.strip(), "files": files, "done": bool(h.done),
                                    "test": bool(TEST_WORDS.search(h.description or ""))})
            for f in h.files:
                if getattr(f, "type", 1) == 0 and f.url.startswith("http") and (kid, f.url) not in seen_res:
                    seen_res.add((kid, f.url))
                    out["resources"].append({"kid": kid, "date": h.date.isoformat(), "subject": (h.subject.name or "").upper(), "name": f.name, "url": f.url})

        # Timetable: the next school day that has lessons (today included), up to 3 weeks ahead (covers holidays).
        for i in range(0, 22):
            d = today + dt.timedelta(days=i)
            ls = [l for l in c.lessons(d) if l.subject]
            if ls:
                for l in sorted(ls, key=lambda x: x.start):
                    out["timetable"].append({"kid": kid, "start": hm(l.start), "end": hm(l.end), "subject": (l.subject.name or "").upper(),
                                             "teacher": l.teacher_name, "room": l.classroom,
                                             "status": l.status or ("Cours annulé" if l.canceled else None), "date": d.isoformat()})
                break

        # Teachers' material: links in lesson content over the last 2 weeks.
        try:
            for l in c.lessons(today - dt.timedelta(days=14), today):
                ct = l.content
                if not ct or not l.subject:
                    continue
                for f in ct.files:
                    url = f.url if getattr(f, "type", 1) == 0 else None
                    if url and url.startswith("http") and (kid, url) not in seen_res:
                        seen_res.add((kid, url))
                        out["resources"].append({"kid": kid, "date": l.start.date().isoformat(), "subject": (l.subject.name or "").upper(), "name": f.name or ct.title or "Link", "url": url})
        except Exception:
            pass

        # Grades and school-life record, every period, without duplicates.
        gids = set(); cids = set()
        for p in c.periods:
            try:
                grades = p.grades
            except Exception:
                grades = []
            for g in grades:
                if g.id in gids:
                    continue
                gids.add(g.id)
                s, o, a = num(g.grade), num(g.out_of) or 20, num(g.average)
                out["grades"].append({"kid": kid, "date": g.date.isoformat(), "subject": (g.subject.name or "").upper(),
                                      "title": (g.comment or None), "score": s, "outOf": o, "classAvg": a,
                                      "score20": round(s / o * 20, 2) if s is not None and o else None,
                                      "classAvg20": round(a / o * 20, 1) if a is not None and o else None,
                                      "status": None if s is not None else (g.grade or None), "id": f"{kid[0]}{g.id}"})
            for kind in ("absences", "delays", "punishments"):
                try:
                    items = getattr(p, kind)
                except Exception:
                    items = []
                for x in items:
                    if (kind, x.id) in cids:
                        continue
                    cids.add((kind, x.id))
                    if kind == "absences":
                        f, t = x.from_date, x.to_date
                        out["carnet"].append({"kid": kid, "date": f.date().isoformat(), "type": "Absence justifiée" if x.justified else "Absence à justifier",
                                              "detail": f"{f:%-H}h{f:%M}–{t:%-H}h{t:%M}" if f.date() == t.date() else f"{f:%d/%m}–{t:%d/%m}", "action": not x.justified})
                    elif kind == "delays":
                        out["carnet"].append({"kid": kid, "date": x.date.date().isoformat(), "type": "Retard justifié" if x.justified else "Retard non justifié",
                                              "detail": f"{x.minutes} min", "action": not x.justified})
                    else:
                        given = x.given.date() if isinstance(x.given, dt.datetime) else x.given
                        out["carnet"].append({"kid": kid, "date": given.isoformat(), "type": x.nature or "Punition",
                                              "detail": ", ".join(x.reasons or []), "action": False})

    if not out["timetable"] and not out["homework"] and not out["grades"]:
        sys.exit("Pronote returned no data for either boy; keeping the previous version.")

    out["grades"].sort(key=lambda g: g["date"], reverse=True)
    out["carnet"].sort(key=lambda g: g["date"], reverse=True)
    out["homework"].sort(key=lambda h: (h["due"], h["kid"]))
    os.makedirs(priv, exist_ok=True)
    for k, v in out.items():
        json.dump(v, open(os.path.join(priv, k + ".json"), "w"), ensure_ascii=False, indent=1)
    for k in ["agenda", "football"]:
        json.dump(json.load(open(os.path.join(ROOT, "data", k + ".json"))), open(os.path.join(priv, k + ".json"), "w"), ensure_ascii=False, indent=1)
    for k in ["homework", "timetable", "resources"]:  # kid-safe files for the boys' apps
        json.dump(out[k], open(os.path.join(ROOT, "data", k + ".json"), "w"), ensure_ascii=False, indent=1)
    print("Fetched:", ", ".join(f"{k} {len(v)}" for k, v in out.items()))


if __name__ == "__main__":
    main(sys.argv[1])
