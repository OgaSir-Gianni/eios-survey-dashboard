"""Pull survey submissions from KoboToolbox and write data/submissions.json.

Needs three settings (set as GitHub secrets/variables, or environment variables locally):
  KOBO_URL        the address of your Kobo site, e.g. https://kf.kobotoolbox.org
  KOBO_TOKEN      your API key (Kobo: avatar menu > Account settings > Security)
  KOBO_ASSET_UID  the project id from the project URL, the part after /forms/ (starts with "a")

Personal data (the follow-up email address) and device/geolocation fields are removed before saving.
"""
import json, os, sys, urllib.request, urllib.parse
from datetime import datetime, timezone

URL = os.environ.get("KOBO_URL", "").rstrip("/")
TOKEN = os.environ.get("KOBO_TOKEN", "")
UID = os.environ.get("KOBO_ASSET_UID", "")
OUT = os.path.join(os.path.dirname(__file__), "..", "data", "submissions.json")

if not (URL and TOKEN and UID):
    sys.exit("Missing KOBO_URL, KOBO_TOKEN or KOBO_ASSET_UID")

DROP_LEAVES = {"F7_email", "_geolocation", "_submitted_by", "_attachments", "_notes", "_tags",
               "_validation_status", "_xform_id_string", "_status", "deviceid", "username",
               "phonenumber", "instanceID", "uuid", "_uuid", "email"}

def get(url):
    req = urllib.request.Request(url, headers={"Authorization": f"Token {TOKEN}", "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.load(r)

def clean(rec):
    return {k: v for k, v in rec.items() if k.split("/")[-1] not in DROP_LEAVES}

results = []
next_url = f"{URL}/api/v2/assets/{UID}/data/?format=json&limit=1000"
while next_url:
    page = get(next_url)
    results.extend(clean(r) for r in page.get("results", []))
    next_url = page.get("next")

results.sort(key=lambda r: r.get("_submission_time", ""))
os.makedirs(os.path.dirname(OUT), exist_ok=True)
with open(OUT, "w", encoding="utf-8") as f:
    json.dump({"updated": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
               "sample": False, "count": len(results), "results": results},
              f, ensure_ascii=False, indent=1)
print(f"Saved {len(results)} submissions to {os.path.normpath(OUT)}")
