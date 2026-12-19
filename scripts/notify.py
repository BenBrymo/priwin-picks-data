import json
import os
import sys
import zipfile

import requests
from google.auth.transport.requests import Request
from google.oauth2 import service_account

info = json.loads(os.environ["FCM_SERVICE_ACCOUNT"])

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
