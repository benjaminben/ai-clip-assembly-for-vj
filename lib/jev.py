"""Ask Jev, TypeSafe's hosted model, about one JPEG image. Python's built-in libraries only.

In: a prompt (the questions, as in prompts/*.json) and the image's JPEG bytes.
Out: Jev's answers, e.g. {"emotion": {"type": "choice", "choice": "joy", "confidence": 0.8, ...}}.
The API key comes from the JEV_API_KEY environment variable, or from the .env file in tutorial/.
"""
import base64
import json
import os
import time
import urllib.error
import urllib.request
from pathlib import Path


# --- Settings -----------------------------------------------------------------

URL = "https://api.typesafe.ai/v1/systemone"
MODEL = "jev-1.14.0"
ENV_FILE = Path(__file__).resolve().parents[1] / ".env"


# --- Steps --------------------------------------------------------------------

def api_key() -> str:
    """JEV_API_KEY from the environment, else from tutorial/.env."""
    if os.environ.get("JEV_API_KEY"):
        return os.environ["JEV_API_KEY"]
    lines = ENV_FILE.read_text().splitlines() if ENV_FILE.exists() else []
    for line in lines:
        name, _, value = line.partition("=")
        if name.strip() == "JEV_API_KEY" and value.strip():
            return value.strip().strip("\"'")
    raise SystemExit("No Jev key: copy .env.example to .env and fill in JEV_API_KEY")


def ask(prompt: dict, jpeg: bytes, retries: int = 5) -> dict:
    """Send one image and the prompt's questions to Jev; return its answers."""
    body = {
        "model": MODEL,
        "state": {"frame": "image1"},  # the prompt says `frame`; it points at the image below
        "assets": {"image1": {"type": "image", "format": "jpg",
                              "data_base64": base64.b64encode(jpeg).decode("ascii")}},
        "questions": prompt,
    }
    request = urllib.request.Request(URL, data=json.dumps(body).encode(), method="POST", headers={
        "Content-Type": "application/json",
        "Authorization": f"Bearer {api_key()}",
        "TypeSafe-Danger-Zone-Images": "true",
    })
    for attempt in range(retries):
        try:
            with urllib.request.urlopen(request, timeout=60) as response:
                return json.load(response)["answers"]
        except urllib.error.HTTPError as error:
            busy = error.code in (429, 529)  # rate limited or overloaded: wait and try again
            if not busy or attempt == retries - 1:
                raise SystemExit(f"Jev {error.code}: {error.read().decode()[:400]}")
            time.sleep(2 ** attempt)
