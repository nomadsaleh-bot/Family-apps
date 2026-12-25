"""Encrypt parent-only reminders into data/parent_events.enc (same password and salt as the Nomad app).
Usage: FAMILY_APP_PASSWORD=... python3 tools/parent_events.py <events.json>     (encrypt and save)
       FAMILY_APP_PASSWORD=... python3 tools/parent_events.py --show             (decrypt and print)
Each event: {"date": "YYYY-MM-DD", "title": "...", "detail": "...", "icon": "💶"}"""
import base64, json, os, re, sys
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives import hashes
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "data", "parent_events.enc")
page = open(os.path.join(ROOT, "family", "index.html")).read()
salt = base64.b64decode(json.loads(re.search(r"const ENC = (\{.*?\});", page).group(1))["salt"])
key = PBKDF2HMAC(algorithm=hashes.SHA256(), length=32, salt=salt, iterations=600000).derive(os.environ["FAMILY_APP_PASSWORD"].encode())
if sys.argv[1] == "--show":
    e = json.load(open(OUT))
    print(AESGCM(key).decrypt(base64.b64decode(e["iv"]), base64.b64decode(e["data"]), None).decode())
else:
    events = json.load(open(sys.argv[1]))
    iv = os.urandom(12)
    ct = AESGCM(key).encrypt(iv, json.dumps(events, ensure_ascii=False).encode(), None)
    json.dump({"iv": base64.b64encode(iv).decode(), "data": base64.b64encode(ct).decode()}, open(OUT, "w"))
    print("saved", len(events), "events")
