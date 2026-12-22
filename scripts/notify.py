import json
import os
import sys
import zipfile

import requests
from google.auth.transport.requests import Request
from google.oauth2 import service_account

info = json.loads(os.environ["FCM_SERVICE_ACCOUNT"])

# which pack is this: the week it was made for, and 1 = Monday pack, 2 = Thursday pack (stamped by Priwin)
if sys.argv[1:] == ["early"]:
    # early.txt was uploaded: the Monday (early) pack. Mon-Wed it is for this week, Thu-Sun for next week.
    import datetime
    today = datetime.datetime.utcnow().date()
    monday = today - datetime.timedelta(days=today.weekday())
    if today.weekday() >= 3:
        monday += datetime.timedelta(days=7)
    stamp = {"w": monday.isoformat(), "p": 1}
else:
    with zipfile.ZipFile("pack.zip") as z:
        prefs = json.loads(z.read("settings.json"))
    stamp = prefs.get("flex_stamp")
    if not stamp:
        print("pack.zip has no stamp, so no push is sent")
        sys.exit(0)
    stamp = json.loads(stamp)

creds = service_account.Credentials.from_service_account_info(
    info, scopes=["https://www.googleapis.com/auth/firebase.messaging"]
)
creds.refresh(Request())

body = {
    "message": {
        "topic": "slips",
        "data": {"week": str(stamp["w"]), "part": str(stamp["p"])},
        "android": {"priority": "HIGH"},
    }
}
r = requests.post(
    f"https://fcm.googleapis.com/v1/projects/{info['project_id']}/messages:send",
    headers={"Authorization": "Bearer " + creds.token},
    json=body,
    timeout=30,
)
print(r.status_code, r.text)
r.raise_for_status()
