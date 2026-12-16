"""Give your Selvia AI avatar a tool: it calls this server when a visitor asks about an order.

1. Run this server somewhere Selvia AI can reach over HTTPS (for a quick try: a tunnel to localhost).
2. Register it on your avatar:  python add_tool.py <agent_id> https://your-host/selvia/tools/check-order
3. Store the whsec_... secret that add_tool.py prints in SELVIA_ACTIONS_SECRET and restart this server.

Run:
    pip install fastapi uvicorn
    uvicorn tool_server:app --port 8000                                  # first run
    SELVIA_ACTIONS_SECRET=whsec_... uvicorn tool_server:app --port 8000  # after add_tool.py
"""

import hashlib
import hmac
import json
import os
import time

from fastapi import FastAPI, Request, Response

app = FastAPI()
SECRET = os.environ.get("SELVIA_ACTIONS_SECRET", "").encode()  # whsec_... shown once with the avatar's first tool

# Demo data. Replace with your own database.
ORDERS = {
    "A4512": {"owner": "u_88", "status": "shipped", "arrives": "Friday"},
    "A7731": {"owner": "u_42", "status": "packing", "arrives": "next Tuesday"},
}


def verified(request: Request, body: bytes) -> bool:
    """Check X-Selvia-Signature: HMAC-SHA256 of "<timestamp>.<raw body>" with the signing secret."""
    ts = request.headers.get("X-Selvia-Timestamp", "")
    sig = request.headers.get("X-Selvia-Signature", "")
    expected = "sha256=" + hmac.new(SECRET, ts.encode() + b"." + body, hashlib.sha256).hexdigest()
    fresh = ts.isdigit() and abs(time.time() - int(ts)) < 300
    return fresh and hmac.compare_digest(sig, expected)


@app.post("/selvia/tools/check-order")
async def check_order(request: Request):
    body = await request.body()  # the raw bytes: the signature covers them exactly
    if not SECRET:
        return Response(status_code=503, content="Set SELVIA_ACTIONS_SECRET and restart.")
    if not verified(request, body):
        return Response(status_code=401)
    call = json.loads(body)

    order_id = str(call.get("values", {}).get("order_id", "")).upper().replace(" ", "").replace("-", "")

    if call.get("test"):  # a Test call from the console or the API: answer, but never act
        return {"data": {"order_id": order_id, "status": "shipped (test)"}}

    order = ORDERS.get(order_id)
    # The visitor SAID this number. Only answer for orders that belong to the visitor
    # your app started the session for (external_user_id), never for anyone else's.
    if not order or order["owner"] != call.get("external_user_id"):
        return {"data": {"found": False}}

    return {
        "data": {"order_id": order_id, "status": order["status"], "arrives": order["arrives"]},
        # Tool results are forgotten after one reply. Keep the key facts for the rest of the call:
        "messages": [
            {"text": f"Order {order_id}: {order['status']}, arrives {order['arrives']}.", "scope": "call"}
        ],
    }
