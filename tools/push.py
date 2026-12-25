"""Phone alerts through Pushover (https://pushover.net). The one place that talks to the alert service, so it can be swapped.

Keys come from the environment (GitHub secrets in the workflows), never from the repository:
  PUSHOVER_TOKEN            the "Nomad" application's API token
  PUSHOVER_USER_NOMAD       each person's user key (NOMAD, SOLEIMAN, RASHEED)

Kinds:
  alert     normal notification (default sound, one beep)
  ring      one long ring (persistent sound, high priority), nothing to tap
  alarm     emergency priority with the long "persistent" ringing sound: rings (also on a silent iPhone once critical alerts
            are on) and repeats every 30 s until acknowledged, for 10 minutes
  medicine  like alarm, repeats for 25 minutes (Pushover stops after 50 repeats); the reminders runner checks the receipt and rings the parent if nobody tapped

Nothing here prints message text: the repository's logs are public.
"""
import json, os, time, urllib.parse, urllib.request

API = "https://api.pushover.net/1"
PEOPLE = ("nomad", "soleiman", "rasheed")
KINDS = {
    "alert": {"priority": 0},
    "ring": {"priority": 1, "sound": "persistent"},
    "alarm": {"priority": 2, "retry": 30, "expire": 600, "sound": "persistent"},
    "medicine": {"priority": 2, "retry": 30, "expire": 1500, "sound": "persistent"},
}


def user_key(person):
    return os.environ.get("PUSHOVER_USER_" + person.upper(), "").strip()


def ready(person="nomad"):
    return bool(os.environ.get("PUSHOVER_TOKEN", "").strip() and user_key(person))


def _post(path, fields):
    data = urllib.parse.urlencode(fields).encode()
    for attempt in range(3):
        try:
            with urllib.request.urlopen(urllib.request.Request(API + path, data=data, method="POST"), timeout=20) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            if e.code < 500:
                raise RuntimeError(f"Pushover refused the request ({e.code})") from None
        except OSError:
            pass
        time.sleep(5 * (attempt + 1))
    raise RuntimeError("Pushover could not be reached")


def send(person, title, message, kind="alert", url=None, url_title=None, tag=None, sound=None):
    """Send to one person. Returns the receipt id for alarm/medicine, else None."""
    if not ready(person):
        raise RuntimeError(f"No Pushover key for {person}")
    f = {"token": os.environ["PUSHOVER_TOKEN"].strip(), "user": user_key(person), "title": title[:250], "message": (message or title)[:1024]}
    f.update(KINDS[kind])
    if url:
        f["url"], f["url_title"] = url[:512], (url_title or "Open")[:100]
    if tag:
        f["tags"] = tag
    if sound:
        f["sound"] = sound
    return _post("/messages.json", f).get("receipt")


def receipt(rid):
    q = urllib.parse.urlencode({"token": os.environ["PUSHOVER_TOKEN"].strip()})
    with urllib.request.urlopen(f"{API}/receipts/{rid}.json?{q}", timeout=20) as r:
        return json.load(r)


def cancel(rid):
    return _post(f"/receipts/{rid}/cancel.json", {"token": os.environ["PUSHOVER_TOKEN"].strip()})
