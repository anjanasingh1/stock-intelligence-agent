import requests
import time
import logging

# ---------------- CONFIG ----------------
PENDO_TRACK_URL = "https://data.pendo.io/data/track"

# IMPORTANT: This is your server-side integration key (NOT the same as JS agent key)
PENDO_INTEGRATION_KEY = "5f0be63b-8cb9-45ec-9fed-7745617f413b"

# ---------------- LOGGING ----------------
logging.basicConfig(level=logging.INFO)


def track(
    event_name,
    properties=None,
    visitor_id="anjana_dev_user",
    account_id="stock_app"
):
    """
    Send server-side tracking events to Pendo.
    """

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

        response = requests.post(
            PENDO_TRACK_URL,
            json=payload,
            headers={
                "Content-Type": "application/json",
                "x-pendo-integration-key": PENDO_INTEGRATION_KEY,
            },
            timeout=5,
        )

        # ---------------- DEBUG OUTPUT ----------------
        logging.info(f"[Pendo] Event: {event_name}")
        logging.info(f"[Pendo] Status Code: {response.status_code}")
        logging.info(f"[Pendo] Response: {response.text}")

        if response.status_code != 200:
            logging.warning(f"[Pendo] Non-200 response for event {event_name}")

        return response.status_code == 200

    except requests.exceptions.RequestException as e:
        logging.error(f"[Pendo] Request failed: {str(e)}")
        return False

    except Exception as e:
        logging.error(f"[Pendo] Unexpected error: {str(e)}")
        return False
