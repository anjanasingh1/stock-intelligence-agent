import requests
import time


PENDO_TRACK_URL = "https://data.pendo.io/data/track"
PENDO_INTEGRATION_KEY = "5f0be63b-8cb9-45ec-9fed-7745617f413b"


def track(event_name, properties=None, visitor_id="system", account_id="system"):
    try:
        payload = {
            "type": "track",
            "event": event_name,
            "visitorId": visitor_id,
            "accountId": account_id,
            "timestamp": int(time.time() * 1000),
        }
        if properties:
            payload["properties"] = properties

        requests.post(
            PENDO_TRACK_URL,
            json=payload,
            headers={
                "Content-Type": "application/json",
                "x-pendo-integration-key": PENDO_INTEGRATION_KEY,
            },
            timeout=5,
        )
    except Exception:
        pass
