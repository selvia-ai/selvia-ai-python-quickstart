# Selvia AI Python quickstart

Start a live call with a realistic 3D Selvia AI avatar from Python, talk to it in your browser, then give it a tool so it can look things up in your own systems mid-conversation.

<!-- Short demo clip can go here: on GitHub, edit this README and drag in a 20-30 second MP4. -->
[![Watch a Selvia AI avatar guide a visitor around a website](https://img.youtube.com/vi/wt56vGtWegA/hqdefault.jpg)](https://www.youtube.com/watch?v=wt56vGtWegA)

*Watch the full demo on YouTube: a Selvia AI avatar guiding a visitor around a website.*

## Run it in 30 seconds

You need Python 3.8+ and a free Selvia AI account. The free plan includes 60 minutes a month (up to 5 minutes per call). No packages to install.

1. Open [API keys in the Selvia AI console](https://console.selviaai.com/dashboard/developers) and create a key with the **read** and **sessions** permissions.
2. Run:

```bash
git clone https://github.com/selvia-ai/selvia-ai-python-quickstart.git
cd selvia-ai-python-quickstart
export SELVIA_API_KEY=sk_live_your_key
python quickstart.py
```

3. Your browser opens the avatar. Allow the microphone and say hello. Press Enter in the terminal to end the call.

`python quickstart.py 7` starts avatar 7 instead of your first one.

## Real use cases

- **Website receptionist:** start calls from your Python backend and show the avatar on your site to greet and help visitors.
- **Order status:** the `check_order` tool in this repo looks up the order the visitor names and answers only for that visitor.
- **Kiosk:** start a call from a small Python script on a kiosk in a shop, clinic or lobby, and open the avatar full screen.

## How it fits together

```mermaid
flowchart LR
    P["quickstart.py<br/>(or your backend, holds the API key)"] -- "POST /v1/sessions" --> A["Selvia AI API"]
    A -- "player_url" --> P
    P -- "opens player_url" --> V["Visitor's browser"]
    A -. "live avatar video and voice" .-> V
    A -- "signed tool call" --> T["tool_server.py<br/>(your data)"]
    T -- "answer" --> A
```

## What quickstart.py does

| Step | API call |
|---|---|
| List your avatars | `GET /v1/agent/list` |
| Start a live call | `POST /v1/sessions` with `{"agent_id": 7}` returns `session_id` and `player_url` |
| Avatar still warming up | `202 {"status": "starting", "retry_after": 15}`: nothing billed, the script waits and retries |
| End the call | `POST /v1/sessions/{id}/stop` (calls are billed per minute until they end) |

## Give the avatar a tool

`tool_server.py` is a small FastAPI server the avatar calls when a visitor asks "where is my order?". The avatar decides when to call it from the tool's description, says a short holding line, and answers with your data.

```bash
pip install -r requirements.txt
uvicorn tool_server:app --port 8000          # expose it over HTTPS, e.g. with a tunnel
python add_tool.py 7 https://your-host/selvia/tools/check-order
# add_tool.py prints the avatar's signing secret ONCE. Then:
SELVIA_ACTIONS_SECRET=whsec_... uvicorn tool_server:app --port 8000
python add_tool.py 7 https://your-host/selvia/tools/check-order   # sends a test call
```

The server shows the parts that matter in production (full details in the [endpoint and signatures guide](https://selviaai.com/docs/api/connect/your-endpoint)):

- **Signature check** on the raw body (`X-Selvia-Signature`, HMAC-SHA256, 5-minute window).
- **Test calls** (`"test": true`) are answered without doing anything real.
- **Ownership check:** the order number is what the visitor *said*, so it only answers for the visitor your app started the call for (`external_user_id`).
- **Call-scope message:** tool results are forgotten after one reply, so the key facts are sent back as a message the avatar keeps for the whole call.

For the tool to know who the visitor is, start the call with your own id: `POST /v1/sessions` with `{"agent_id": 7, "external_user_id": "u_88"}`.

## Keep in mind

- Keep `SELVIA_API_KEY` and the `whsec_...` secret on your server, never in browser code or in git.
- Answer tool calls fast: the avatar waits for you. Well under a second is ideal.

## Troubleshooting

- **Errors when listing avatars or starting a call:** check `SELVIA_API_KEY` is set in the same terminal, copied whole, and has the **read** and **sessions** permissions.
- **The avatar can't hear you:** allow the microphone when the browser asks.
- **`409 concurrency_limit`:** an earlier call with that avatar is still running. End it, or wait for it to end.
- **The call ends after 5 minutes:** that's the free plan's limit per call.
- **`tool_server.py` answers 503:** `SELVIA_ACTIONS_SECRET` isn't set yet. Run `add_tool.py` once to get it, then restart the server with it.
- **`tool_server.py` answers 401:** the secret doesn't match the avatar's, or your server's clock is more than 5 minutes off.
- **The tool is never called:** your server must be reachable over public HTTPS, not `localhost`. Use a tunnel while testing.

## Next steps

- [Selvia AI API docs](https://selviaai.com/docs/api/quickstart): sessions, messages, tools, hooks and render mode.
- [`selvia-ai-js-quickstart`](https://github.com/selvia-ai/selvia-ai-js-quickstart): put the avatar on a web page.
- [`selvia-ai-react-demo`](https://github.com/selvia-ai/selvia-ai-react-demo): a reusable `<SelviaAvatar />` component.
- [`selvia-ai-mcp-examples`](https://github.com/selvia-ai/selvia-ai-mcp-examples): build avatars by chatting with Claude, ChatGPT or Cursor.
- [Selvia AI MCP setup docs](https://selviaai.com/docs/api/mcp): connect Claude, ChatGPT or Cursor over MCP. The public read-only server, `https://talk.selviaai.com/mcp/public`, needs no key.

## License

MIT
