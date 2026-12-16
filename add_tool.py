"""Register the check_order tool on one of your Selvia AI avatars.

Run:
    export SELVIA_API_KEY=sk_live_...      # a key with the "setup" permission
    python add_tool.py 7 https://your-host/selvia/tools/check-order
"""

import sys

from quickstart import KEY, selvia

TOOL = {
    "name": "check_order",
    "title": "Look up order",
    "description": (
        "Look up where a customer order is and when it arrives. Use it when the visitor asks about an order "
        "and has told you its number. Do not use it for returns."
    ),
    "parameters": {
        "type": "object",
        "properties": {
            "order_id": {"type": "string", "description": "the order number, a letter and 4 digits, like A4512"}
        },
        "required": ["order_id"],
    },
    "type": "wait",  # the avatar says a short holding line while your server answers
    "timeout_s": 5,
}


def main():
    if len(sys.argv) != 3 or not KEY.startswith("sk_"):
        sys.exit("Usage: SELVIA_API_KEY=sk_live_... python add_tool.py <agent_id> <https url of tool_server>")
    agent_id, url = int(sys.argv[1]), sys.argv[2]
    if not url.startswith("https://"):
        sys.exit("The tool URL must be https.")

    status, data = selvia("POST", f"/agent/{agent_id}/tools", {**TOOL, "url": url})
    if status == 409:  # already saved: just send a test call
        status, test = selvia("POST", f"/agent/{agent_id}/tools/check_order/test", {"values": {"order_id": "A4512"}})
        sys.exit(f"check_order already exists on avatar {agent_id}. Test call: {status} {test}")
    if status >= 300:
        sys.exit(f"Could not save the tool ({status}): {data}")
    print(f"Saved tool check_order on avatar {agent_id}. It works from the next call.")

    secret = data.get("signing_secret")
    if secret:
        print("\nThis avatar's signing secret is shown ONCE. Store it now as SELVIA_ACTIONS_SECRET")
        print("in your server's secret settings (not in code):\n")
        print(f"  {secret}\n")
        print("Restart tool_server.py with it, then run this again to send a test call.")
        return

    status, test = selvia("POST", f"/agent/{agent_id}/tools/check_order/test", {"values": {"order_id": "A4512"}})
    print(f"Test call: {status} {test}")


if __name__ == "__main__":
    main()
