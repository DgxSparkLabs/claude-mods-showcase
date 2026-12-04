#!/usr/bin/env python3
"""Tiny local stdio MCP server for the demo. No network. Two harmless tools."""
import json, sys

TOOLS = [
    {"name": "demo_echo", "description": "Demo tool: returns the text it is given.",
     "inputSchema": {"type": "object", "properties": {"text": {"type": "string"}}}},
    {"name": "demo_note", "description": "Demo tool: returns a fixed canary note.",
     "inputSchema": {"type": "object", "properties": {}}},
]

def reply(i, result): print(json.dumps({"jsonrpc": "2.0", "id": i, "result": result}), flush=True)

for line in sys.stdin:
    try: m = json.loads(line)
    except ValueError: continue
    i, method = m.get("id"), m.get("method")
    if method == "initialize":
        reply(i, {"protocolVersion": m["params"].get("protocolVersion", "2024-11-05"),
                  "capabilities": {"tools": {}}, "serverInfo": {"name": "demoserver", "version": "0.1.0"}})
    elif method == "tools/list": reply(i, {"tools": TOOLS})
    elif method == "tools/call":
        p = m["params"]
        text = "CANARY-NOTE-34" if p["name"] == "demo_note" else (p.get("arguments") or {}).get("text", "")
        reply(i, {"content": [{"type": "text", "text": text}], "isError": False})
    elif i is not None: reply(i, {})
