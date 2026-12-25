"""Phone alerts for what's new on Pronote. Sent through Pushover (tools/push.py) once its keys are in the secrets;
until then through ntfy (https://ntfy.sh) to a private, unguessable topic. ntfy is paused as soon as Pushover is set up.

Usage (in the refresh workflow, after fetch_pronote.py):
  FAMILY_APP_PASSWORD=... python3 tools/notify.py <private-dir>          compare, alert, update data/seen.json
  FAMILY_APP_PASSWORD=... python3 tools/notify.py --test                 send a test alert
  FAMILY_APP_PASSWORD=... python3 tools/notify.py --set-topic <topic>    store the topic, encrypted, in data/notify.enc

The repository and its logs are public, so:
  - the topic is kept encrypted (same password and salt as the Nomad app) and never printed;
  - data/seen.json only holds keyed hashes (HMAC) of items already seen, which reveal nothing;
  - logs print counts only. Alerts name the boy and the subject, never marks.
"""
import base64, datetime as dt, hashlib, hmac, json, os, re, sys, urllib.request
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import push
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives import hashes

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CFG = os.path.join(ROOT, "data", "notify.enc")
SEEN = os.path.join(ROOT, "data", "seen.json")
APP = "https://nomadsaleh-bot.github.io/Family-apps/family/"
SUBJ = {"MATHEMATIQUES": "Maths", "FRANCAIS": "Français", "ANGLAIS": "English", "ESPAGNOL": "Espagnol", "HISTOIRE-GEOGRAPHIE": "Histoire-Géo",
        "PHYSIQUE-CHIMIE": "Physique-Chimie", "SVT": "SVT", "TECHNOLOGIE": "Technologie", "EPS": "Sport", "ARTS PLASTIQUES": "Arts plastiques",
        "EDUCATION MUSICALE": "Musique", "ARABE PN": "Arabe", "RELIGION PN": "Religion", "MATIERE SOCIALE PN": "Études sociales", "DOCUMENTATION": "Documentation"}
FP_VERSION = 2
STATUS = {"Prof absent": "teacher absent", "Cours annulé": "class cancelled"}


def key():
    page = open(os.path.join(ROOT, "family", "index.html")).read()
    salt = base64.b64decode(json.loads(re.search(r"const ENC = (\{.*?\});", page).group(1))["salt"])
    return PBKDF2HMAC(algorithm=hashes.SHA256(), length=32, salt=salt, iterations=600000).derive(os.environ["FAMILY_APP_PASSWORD"].encode())


def topic(k):
    if not os.path.exists(CFG):
        return None
    e = json.load(open(CFG))
    return json.loads(AESGCM(k).decrypt(base64.b64decode(e["iv"]), base64.b64decode(e["data"]), None))["topic"]


def send(t, title, lines):
    if push.ready("nomad"):
        push.send("nomad", title, "\n".join(lines), "alert", url=APP, url_title="Open Nomad")
        return
    if not t:
        raise RuntimeError("no alert channel set up")
    body = json.dumps({"topic": t, "title": title, "message": "\n".join(lines), "click": APP, "tags": ["school"]}).encode()
    req = urllib.request.Request("https://ntfy.sh/", data=body, headers={"Content-Type": "application/json"}, method="POST")
    urllib.request.urlopen(req, timeout=20).read()


def day(s):
    d = dt.date.fromisoformat(s)
    return f"{d:%a} {d.day} {d:%b}"


def items(priv):
    L = lambda k: json.load(open(os.path.join(priv, k + ".json")))
    today = dt.date.today().isoformat()
    out = []  # (fingerprint, alert line)
    for h in L("homework"):
        if h["due"] < today:
            continue
        s = SUBJ.get(h["subject"], h["subject"].title())
        out.append((f"hw|{h['kid']}|{h['subject']}|{h['due']}|{h['text'][:120]}", f"{'📝' if h['test'] else '📚'} {h['kid']} · {s} {'test' if h['test'] else 'homework'}, due {day(h['due'])}"))
    for g in L("grades"):
        # Pronote ids change with every login, so a mark is recognised by what it is, not by its id
        out.append((f"gr|{g['kid']}|{g['date']}|{g['subject']}|{g.get('title')}|{g.get('outOf')}|{g.get('score')}|{g.get('status')}", f"🎯 {g['kid']} · new mark in {SUBJ.get(g['subject'], g['subject'].title())}"))
    for c in L("carnet"):
        if re.search(r"absence|retard", c["type"], re.I):
            continue  # parent's rule: absences and lateness are not his to follow
        out.append((f"cn|{c['kid']}|{c['date']}|{c['type']}", f"🗂️ {c['kid']} · {c['type']} ({day(c['date'])})"))
    for t in L("timetable"):
        if t.get("status"):
            out.append((f"tt|{t['kid']}|{t['date']}|{t['start']}|{t['status']}", f"⚠️ {t['kid']} · {SUBJ.get(t['subject'], t['subject'].title())} on {day(t['date'])}: {STATUS.get(t['status'], t['status'])}"))
    return out


def main():
    k = key()
    if sys.argv[1] == "--set-topic":
        iv = os.urandom(12)
        ct = AESGCM(k).encrypt(iv, json.dumps({"topic": sys.argv[2]}).encode(), None)
        json.dump({"iv": base64.b64encode(iv).decode(), "data": base64.b64encode(ct).decode()}, open(CFG, "w"))
        print("topic saved")
        return
    t = topic(k)
    if sys.argv[1] == "--test":
        if not t and not push.ready("nomad"):
            sys.exit("No alert channel set up yet.")
        send(t, "Nomad alerts are working ✅", ["You'll get a message like this when something new shows up on Pronote."])
        print("test alert sent")
        return
    its = items(sys.argv[1])
    fp = lambda s: hmac.new(k, s.encode(), hashlib.sha256).hexdigest()[:20]
    old = json.load(open(SEEN)) if os.path.exists(SEEN) else {}
    first = old.get("v") != FP_VERSION  # no file yet, or the way items are recognised changed: re-seed silently
    seen = set(old.get("fp", []))
    new = [line for f, line in its if fp(f) not in seen]
    # keep what was seen before too, so an item that drops off Pronote and comes back is not "new" again
    json.dump({"v": FP_VERSION, "fp": sorted(seen | {fp(f) for f, _ in its}) if not first else sorted({fp(f) for f, _ in its})}, open(SEEN, "w"))
    if first:
        print(f"Seeded {len(its)} items, no alert on this run.")
        return
    print(f"New items: {len(new)}")
    if os.path.exists(os.path.join(ROOT, "data", "notify.paused")):
        print("alerts paused")
        return
    if new and (t or push.ready("nomad")):
        head = "New on Pronote" if len(new) == 1 else f"{len(new)} new things on Pronote"
        try:
            send(t, head, new[:12] + ([f"…and {len(new) - 12} more in Nomad"] if len(new) > 12 else []))
            print("alert sent")
        except Exception as e:  # an alert failure must not block the refresh
            print(f"alert failed: {type(e).__name__}")


if __name__ == "__main__":
    main()
