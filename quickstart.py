"""Selvia AI Python quickstart: start a live 3D avatar call and talk to it in your browser.

Run:
    export SELVIA_API_KEY=sk_live_...
    python quickstart.py            # lists your avatars, starts the first one
    python quickstart.py 7          # starts avatar 7

No dependencies: Python 3.8+ standard library only.
"""

import json
import os
import sys
import time
import urllib.error
import urllib.request
import webbrowser

API = os.environ.get("SELVIA_API_BASE", "https://talk.selviaai.com/v1")
KEY = os.environ.get("SELVIA_API_KEY", "")


def selvia(method, route, body=None):
    """Call the Selvia AI API. Returns (status, parsed JSON)."""
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(
        API + route,
        data=data,
        method=method,
        headers={"Authorization": f"Bearer {KEY}", "Content-Type": "application/json"},
    )
    try:
        with urllib.request.urlopen(req, timeout=30) as res:
            raw = res.read()
            return res.status, json.loads(raw) if raw else {}
    except urllib.error.HTTPError as err:
        raw = err.read()
        try:
            return err.code, json.loads(raw)
        except ValueError:
            return err.code, {"raw": raw.decode(errors="replace")}


def list_agents():
    status, data = selvia("GET", "/agent/list")
    if status != 200:
        sys.exit(f"Could not list avatars ({status}): {data}")
    return data if isinstance(data, list) else data.get("agents", [])


def start_session(agent_id):
    """POST /v1/sessions. A 202 "starting" answer means an avatar is warming up: nothing is billed, ask again."""
    for _ in range(10):
        status, data = selvia("POST", "/sessions", {"agent_id": agent_id})
        if status == 202 and data.get("status") == "starting":
            wait = data.get("retry_after", 15)
            print(f"An avatar is starting up, trying again in {wait}s...")
            time.sleep(wait)
            continue
        if status >= 300:
            if status == 409:
                print("Tip: this avatar already has a call running. Stop it first (GET /v1/sessions lists them).")
            sys.exit(f"Could not start a session ({status}): {data}")
        return data
    sys.exit("The avatar did not become ready in time. Please try again.")


def main():
    if not KEY.startswith("sk_"):
        sys.exit("Set SELVIA_API_KEY to a key from the Selvia AI console (API keys).")

    agents = list_agents()
    if not agents:
        sys.exit("No avatars yet. Create one in the Selvia AI console, or from a starter kit.")

    print("Your avatars:")
    for a in agents:
        print(f"  {a['id']:>5}  {a['name']}")

    agent_id = int(sys.argv[1]) if len(sys.argv) > 1 else agents[0]["id"]
    session = start_session(agent_id)
    session_id = session["session_id"]

    print(f"\nLive! Session {session_id}")
    print("Opening the avatar in your browser. Allow the microphone and say hello.")
    print(session["player_url"])
    webbrowser.open(session["player_url"])

    try:
        input("\nPress Enter to end the call...")
    except (KeyboardInterrupt, EOFError):
        print()
    finally:
        # Sessions are billed per minute until they end: always stop them.
        status, data = selvia("POST", f"/sessions/{session_id}/stop")
        if status < 300:
            print(f"Call ended after {data.get('duration_seconds', '?')} seconds.")
        else:
            print(f"Stop answered {status}: {data}")


if __name__ == "__main__":
    main()
