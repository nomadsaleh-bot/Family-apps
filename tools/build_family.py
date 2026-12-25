"""Build family/index.html: the parent's app with all data AES-256-GCM encrypted (PBKDF2-SHA256, 600k rounds).
Usage: FAMILY_APP_PASSWORD=... [FAMILY_APP_SALT=<base64>] python3 tools/build_family.py <private-data-dir>
The private data dir holds grades.json, homework.json, timetable.json, carnet.json, agenda.json, football.json, resources.json.
Keep the salt fixed so devices that chose "Remember" stay unlocked after each refresh."""
import json, os, re, sys, base64, datetime as dt
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives import hashes
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src = sys.argv[1]
pw = os.environ["FAMILY_APP_PASSWORD"].encode()
OUT = os.path.join(ROOT, "family", "index.html")
def current_enc():
    m = re.search(r"const ENC = (\{.*?\});", open(OUT).read()) if os.path.exists(OUT) else None
    return json.loads(m.group(1)) if m else None
# The salt is not secret (it sits in the page). Reuse the current one so "Remember on this device" keeps working.
cur = current_enc()
salt = base64.b64decode(os.environ.get("FAMILY_APP_SALT") or cur["salt"])
data = {k: json.load(open(os.path.join(src, k + ".json"))) for k in ["grades", "homework", "timetable", "carnet", "agenda", "football", "resources"]}
fc = os.path.join(src, "football_changes.json")
data["footballChanges"] = json.load(open(fc)) if os.path.exists(fc) else json.load(open(os.path.join(ROOT, "data", "football_changes.json")))
data["footballEvents"] = json.load(open(os.path.join(ROOT, "data", "football_events.json")))
data["updatedIso"] = os.environ.get("FAMILY_APP_UPDATED_ISO", "")
data["updated"] = os.environ.get("FAMILY_APP_UPDATED", dt.datetime.now().strftime("%a %-d %b %Y"))
key = PBKDF2HMAC(algorithm=hashes.SHA256(), length=32, salt=salt, iterations=600000).derive(pw)
# Refuse to lock the parent out: the password must open the page that is live now.
if cur and base64.b64decode(cur["salt"]) == salt:
    try:
        AESGCM(key).decrypt(base64.b64decode(cur["iv"]), base64.b64decode(cur["data"]), None)
    except Exception:
        sys.exit("FAMILY_APP_PASSWORD does not open the current Nomad app. Check the NOMAD_PASSWORD secret.")
# Parent-only reminders (e.g. fees) live in data/parent_events.enc, encrypted with the same key: the repo is public.
pe = os.path.join(ROOT, "data", "parent_events.enc")
if os.path.exists(pe):
    e = json.load(open(pe))
    data["parentEvents"] = json.loads(AESGCM(key).decrypt(base64.b64decode(e["iv"]), base64.b64decode(e["data"]), None))
iv = os.urandom(12)
ct = AESGCM(key).encrypt(iv, json.dumps(data, ensure_ascii=False).encode(), None)
enc = {"salt": base64.b64encode(salt).decode(), "iv": base64.b64encode(iv).decode(), "data": base64.b64encode(ct).decode()}
html = open(os.path.join(ROOT, "tools", "family_template.html")).read().replace("__ENC__", json.dumps(enc))
os.makedirs(os.path.join(ROOT, "family"), exist_ok=True)
open(OUT, "w").write(html)
print("family/index.html", len(html), "bytes")
