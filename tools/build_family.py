"""Build family/index.html: the parent's app with all data AES-256-GCM encrypted (PBKDF2-SHA256, 600k rounds).
Usage: FAMILY_APP_PASSWORD=... FAMILY_APP_SALT=<base64> python3 tools/build_family.py <private-data-dir>
The private data dir holds grades.json, homework.json, timetable.json, carnet.json, agenda.json, football.json, resources.json.
Keep the salt fixed so devices that chose "Remember" stay unlocked after each refresh."""
import json, os, sys, base64, datetime as dt
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives import hashes
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src = sys.argv[1]
pw = os.environ["FAMILY_APP_PASSWORD"].encode()
salt = base64.b64decode(os.environ["FAMILY_APP_SALT"])
data = {k: json.load(open(os.path.join(src, k + ".json"))) for k in ["grades", "homework", "timetable", "carnet", "agenda", "football", "resources"]}
data["updated"] = os.environ.get("FAMILY_APP_UPDATED", dt.datetime.now().strftime("%a %-d %b %Y"))
key = PBKDF2HMAC(algorithm=hashes.SHA256(), length=32, salt=salt, iterations=600000).derive(pw)
iv = os.urandom(12)
ct = AESGCM(key).encrypt(iv, json.dumps(data, ensure_ascii=False).encode(), None)
enc = {"salt": base64.b64encode(salt).decode(), "iv": base64.b64encode(iv).decode(), "data": base64.b64encode(ct).decode()}
html = open(os.path.join(ROOT, "tools", "family_template.html")).read().replace("__ENC__", json.dumps(enc))
os.makedirs(os.path.join(ROOT, "family"), exist_ok=True)
open(os.path.join(ROOT, "family", "index.html"), "w").write(html)
print("family/index.html", len(html), "bytes")
