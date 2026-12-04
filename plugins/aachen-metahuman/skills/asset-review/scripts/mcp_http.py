#!/usr/bin/env python3.13
"""Direct JSON-RPC client for the in-editor unreal-mcp server (streamable HTTP).

Why this exists: the Claude Code MCP client only connects to `unreal-mcp` if the editor
was already running when the session started. Boot the editor mid-session and the tools
never register -- but the server itself is fine, so talk to it over plain HTTP instead.
It is also strictly better for screenshots: a 1-4 MB base64 frame goes straight to disk
instead of through an agent context.

Three traps, all paid for:
  * `tools/call` needs the `Mcp-Session-Id` header returned by `initialize`.
  * The reply is an SSE stream with neither Content-Length nor chunked framing, which
    urllib's `read()` reports as ZERO bytes.
  * ...and any client that waits for that stream to END pays the server's 15 s keep-alive
    on EVERY call. `curl` does exactly that: it made each CaptureViewport look like a flat
    16.0 s when the editor had already answered in 0.34 s — even CaptureEditorImage, a plain
    window grab, "took" 16.0 s. So: read the socket incrementally and return on the first
    complete `data:` frame. That one change took a 28-shot review from 8 minutes to ~40 s.

Usage:
  mcp_http.py tools/list
  mcp_http.py meta describe_toolset '{"toolset_name":"editor_toolset.toolsets.scene.SceneTools"}'
  mcp_http.py call editor_toolset.toolsets.scene.SceneTools get_current_level '{}'
"""
import http.client
import json
import sys

HOST, PORT, PATH = "127.0.0.1", 8000, "/mcp"


def _post(body, sid=None, timeout=300):
    """POST one JSON-RPC message; return (payload, session_id).

    Returns as soon as the first complete SSE `data:` frame is in — waiting for the
    stream to close would cost the server's 15 s keep-alive on every single call.
    """
    conn = http.client.HTTPConnection(HOST, PORT, timeout=timeout)
    headers = {"Content-Type": "application/json",
               "Accept": "application/json, text/event-stream"}
    if sid:
        headers["Mcp-Session-Id"] = sid
    try:
        conn.request("POST", PATH, json.dumps(body), headers)
        r = conn.getresponse()
        sid_out = r.getheader("Mcp-Session-Id")
        if "text/event-stream" in (r.getheader("Content-Type") or ""):
            payload = None
            while True:
                line = r.readline()
                if not line:
                    break
                s = line.decode("utf-8", "replace").strip()
                if s.startswith("data:"):
                    payload = json.loads(s[5:].strip())
                    break
            return payload, sid_out
        raw = r.read().decode("utf-8", "replace")
        return (json.loads(raw) if raw.strip() else None), sid_out
    finally:
        conn.close()


def session():
    """initialize -> the Mcp-Session-Id every later tools/call must carry."""
    _, sid = _post({"jsonrpc": "2.0", "id": 1, "method": "initialize",
                    "params": {"protocolVersion": "2024-11-05", "capabilities": {},
                               "clientInfo": {"name": "asset-review", "version": "1"}}})
    return sid


def call(name, arguments, sid=None, timeout=300):
    sid = sid or session()
    payload, _ = _post({"jsonrpc": "2.0", "id": 2, "method": "tools/call",
                        "params": {"name": name, "arguments": arguments}},
                       sid=sid, timeout=timeout)
    return payload


def call_tool(toolset, tool, arguments, sid=None, timeout=300):
    args = {"tool_name": tool, "arguments": arguments}
    if toolset:
        args["toolset_name"] = toolset
    return call("call_tool", args, sid=sid, timeout=timeout)


def text_of(resp):
    if not resp or "result" not in resp:
        return json.dumps(resp)[:2000]
    return "\n".join(c.get("text", "") for c in resp["result"].get("content", [])
                     if c.get("type") == "text")


def value_of(resp, tool="tool"):
    """text_of -> parsed returnValue, raising on an MCP error result."""
    txt = text_of(resp)
    if resp and resp.get("result", {}).get("isError"):
        raise RuntimeError(f"{tool} failed: {txt[:400]}")
    try:
        payload = json.loads(txt)
    except Exception:
        return txt
    return payload.get("returnValue", payload)


def main():
    a = sys.argv[1:]
    if not a:
        print(__doc__)
        return 2
    if a[0] == "tools/list":
        payload, _ = _post({"jsonrpc": "2.0", "id": 1, "method": "tools/list", "params": {}})
        print(json.dumps(payload, indent=1))
    elif a[0] == "meta":
        print(text_of(call(a[1], json.loads(a[2]) if len(a) > 2 else {})))
    elif a[0] == "call":
        print(text_of(call_tool(a[1], a[2], json.loads(a[3]) if len(a) > 3 else {})))
    else:
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
