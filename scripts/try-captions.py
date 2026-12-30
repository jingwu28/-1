#!/usr/bin/env python3
"""Captions Chinese speech in the running app and saves what it looks like: the Mac reads a few sentences
aloud into a file, and the app imports it, hears it, captions it and exports a video."""
import base64
import json
import pathlib
import re
import subprocess
import sys
import time
import urllib.request

OUT = pathlib.Path(sys.argv[1]).resolve()
OUT.mkdir(parents=True, exist_ok=True)
SAID = "大家好，欢迎来到我的频道。今天我们用 AI 来剪一条三十秒的短片，全程不用自己动手。你准备好了吗？"
session = None
log = open(OUT / "captions.txt", "w", encoding="utf-8")


def say(*what):
    print(*what, flush=True)
    print(*what, file=log, flush=True)


def ask(method, params, seconds=60):
    global session
    headers = {"Content-Type": "application/json", "Accept": "application/json, text/event-stream"}
    if session:
        headers["Mcp-Session-Id"] = session
    body = json.dumps({"jsonrpc": "2.0", "id": 1, "method": method, "params": params}).encode()
    request = urllib.request.Request("http://127.0.0.1:47920/mcp", body, headers)
    with urllib.request.urlopen(request, timeout=seconds) as reply:
        session = reply.headers.get("Mcp-Session-Id") or session
        return json.load(reply)


def tool(name, seconds=60, **arguments):
    result = ask("tools/call", {"name": name, "arguments": arguments}, seconds).get("result", {})
    text = "\n".join(c["text"] for c in result.get("content", []) if c["type"] == "text")
    for i, c in enumerate(c for c in result.get("content", []) if c["type"] == "image"):
        (OUT / f"{name}-{arguments.get('time', i)}.png").write_bytes(base64.b64decode(c["data"]))
    if result.get("isError"):
        raise RuntimeError(f"{name}: {text}")
    return text


sound = OUT.parent / "speech.aiff"
voices = subprocess.run(["say", "-v", "?"], capture_output=True, text=True).stdout
chinese = [v for v in voices.splitlines() if "zh_CN" in v]
say("voices:", [v.split("  ")[0] for v in chinese])
voice = re.split(r"\s{2,}|\s+zh_CN", next((v for v in chinese if v.startswith("Tingting")), chinese[0]))[0]
subprocess.run(["say", "-v", voice, "-o", str(sound), SAID], check=True, timeout=60)

ask("initialize", {"protocolVersion": "2025-06-18", "capabilities": {}, "clientInfo": {"name": "try-captions", "version": "1"}})
say(tool("import_media", paths=[str(sound)])[:400])
media = tool("list_media")
asset = re.search(r'"id"\s*:\s*"([^"]+)"', media).group(1)
heard = ""
for _ in range(12):
    try:
        heard = tool("get_transcript", 90, asset_id=asset)
        if re.search(r"[一-鿿]", heard):
            break
    except Exception as e:
        heard = str(e)
    time.sleep(10)
say("said: ", SAID)
say("heard:", heard)
added = tool("add_clip", asset_id=asset, track="A1", start=0)
say("add:  ", added[:300])
clip = re.search(r'"id"\s*:\s*"([^"]+)"', added).group(1)
captions = tool("set_captions", 90, clip_ids=[clip])
say("captions:", captions)
for at in (1.0, 3.0, 5.0, 7.0):
    tool("get_frame", time=at)
subprocess.run(["screencapture", "-x", str(OUT / "captions.png")])
say("spaces between Chinese characters:", len(re.findall(r"[一-鿿] [一-鿿]", captions)))
say("export:", tool("export", 150, name="MDSS test", wait=True)[:600])
