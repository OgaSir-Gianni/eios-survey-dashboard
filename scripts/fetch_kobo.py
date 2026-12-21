"""Pull survey submissions from KoboToolbox and write data/submissions.json.

Needs three settings (set as GitHub secrets/variables, or environment variables locally):
  KOBO_URL        the address of your Kobo site, e.g. https://kf.kobotoolbox.org
  KOBO_TOKEN      your API key (Kobo: avatar menu > Account settings > Security)
  KOBO_ASSET_UID  the project id from the project URL, the part after /forms/ (starts with "a")

Personal data (the follow-up email address) and device/geolocation fields are removed before saving.
"""
import json, os, sys, urllib.request, urllib.error
from datetime import datetime, timezone

URL = os.environ.get("KOBO_URL", "").strip().rstrip("/")
TOKEN = os.environ.get("KOBO_TOKEN", "").strip()
UID = os.environ.get("KOBO_ASSET_UID", "").strip().strip("/")
OUT = os.path.join(os.path.dirname(__file__), "..", "data", "submissions.json")

missing = [n for n, v in (("KOBO_URL", URL), ("KOBO_TOKEN", TOKEN), ("KOBO_ASSET_UID", UID)) if not v]
if missing:
    sys.exit("Missing: " + ", ".join(missing) + ". Add them under Settings > Secrets and variables > Actions.")
if "/" in UID or not UID.startswith("a"):
    sys.exit(f"KOBO_ASSET_UID should be just the project id (starts with 'a', no slashes), e.g. aK7xQ2abc123. Got {len(UID)} characters.")

DROP_LEAVES = {"F7_email", "_geolocation", "_submitted_by", "_attachments", "_notes", "_tags",
               "_validation_status", "_xform_id_string", "_status", "deviceid", "username",
               "phonenumber", "instanceID", "uuid", "_uuid", "email"}


def get(url):
    req = urllib.request.Request(url, headers={"Authorization": f"Token {TOKEN}", "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.load(r)


def explain(err, what):
    code = err.code
    if code == 401:
        return f"Kobo rejected the API key (401). Check KOBO_TOKEN: Kobo > avatar > Account settings > Security > API key."
    if code == 403:
        return f"The API key works but this account is not allowed to see {what} (403). Use the key of the project owner, or share the project with this account."
    if code == 404:
        return (f"Kobo could not find {what} (404). Either KOBO_ASSET_UID is wrong (it must be exactly the id after /forms/ in the "
                f"project address, e.g. aK7xQ2abc123) or KOBO_URL points at a different Kobo site than the one holding the project.")
    return f"Kobo returned HTTP {code} for {what}."


# 1. Does the project exist and can we see it?
try:
    asset = get(f"{URL}/api/v2/assets/{UID}/?format=json")
except urllib.error.HTTPError as e:
    sys.exit(explain(e, "the project"))
except urllib.error.URLError as e:
    sys.exit(f"Could not reach {URL}: {e.reason}. Check KOBO_URL.")

print(f"Project found: {asset.get('name', '?')}")
if not asset.get("has_deployment"):
    sys.exit("The project exists but has never been deployed, so it has no data yet. In Kobo, open the project and click DEPLOY.")
if not asset.get("deployment__active", True):
    print("Note: the project is archived/undeployed; fetching the data collected so far.")
print(f"Submissions reported by Kobo: {asset.get('deployment__submission_count', '?')}")

# 2. Fetch the submissions, page by page.
def clean(rec):
    return {k: v for k, v in rec.items() if k.split("/")[-1] not in DROP_LEAVES}

results = []
next_url = f"{URL}/api/v2/assets/{UID}/data/?format=json&limit=1000"
try:
    while next_url:
        page = get(next_url)
        results.extend(clean(r) for r in page.get("results", []))
        next_url = page.get("next")
except urllib.error.HTTPError as e:
    sys.exit(explain(e, "the project's data"))

results.sort(key=lambda r: r.get("_submission_time", ""))
os.makedirs(os.path.dirname(OUT), exist_ok=True)
with open(OUT, "w", encoding="utf-8") as f:
    json.dump({"updated": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
               "sample": False, "count": len(results), "results": results},
              f, ensure_ascii=False, indent=1)
print(f"Saved {len(results)} submissions to {os.path.normpath(OUT)}")
