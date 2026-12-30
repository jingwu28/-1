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


def was_heard(answer):
    # Not just any Chinese: "中文 speech can't be transcribed" is an answer too.
    return "欢迎" in answer or "频道" in answer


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


def tool(tool_name, seconds=60, **arguments):
    result = ask("tools/call", {"name": tool_name, "arguments": arguments}, seconds).get("result", {})
    text = "\n".join(c["text"] for c in result.get("content", []) if c["type"] == "text")
    for i, c in enumerate(c for c in result.get("content", []) if c["type"] == "image"):
        (OUT / f"{tool_name}-{arguments.get('time', i)}.png").write_bytes(base64.b64decode(c["data"]))
    if result.get("isError"):
        raise RuntimeError(f"{tool_name}: {text}")
    return text


sound = OUT.parent / "speech.aiff"
voices = subprocess.run(["say", "-v", "?"], capture_output=True, text=True).stdout
chinese = [v for v in voices.splitlines() if "zh_CN" in v]
say("voices:", [v.split("  ")[0] for v in chinese])
voice = re.split(r"\s{2,}|\s+zh_CN", next((v for v in chinese if v.startswith("Tingting")), chinese[0]))[0]
subprocess.run(["say", "-v", voice, "-o", str(sound), SAID], check=True, timeout=60)

english = OUT.parent / "english.aiff"
subprocess.run(["say", "-v", "Samantha", "-o", str(english), "Hello everyone, welcome to my channel."], timeout=60)
for sample, language in ((sound, "zh-CN"), (english, "en-US")):
    say(f"--- speech recognition, {language}")
    try:
        probe = subprocess.run(["swift", str(pathlib.Path(__file__).parent / "speech-probe.swift"), str(sample), language],
                               capture_output=True, text=True, timeout=150)
        say(probe.stdout + probe.stderr[-1500:])
    except subprocess.TimeoutExpired as e:
        say("took too long:", (e.stdout or b"").decode()[-1500:])

ask("initialize", {"protocolVersion": "2025-06-18", "capabilities": {}, "clientInfo": {"name": "try-captions", "version": "1"}})
say(tool("import_media", paths=[str(sound)])[:400])
media = tool("list_media")
asset = re.search(r'"id"\s*:\s*"([^"]+)"', media).group(1)
heard = ""
for _ in range(3):
    try:
        heard = tool("get_transcript", 90, asset_id=asset)
        if was_heard(heard):
            break
    except Exception as e:
        heard = str(e)
    time.sleep(10)
say("said: ", SAID)
say("heard:", heard)
if not was_heard(heard):
    # This Mac can't hear speech: the words are given to the app as if it had, to see the captions themselves.
    say("--- NOT HEARD. The captions below are from made-up timings of the same words.")
    support = pathlib.Path.home() / "Library/Application Support/MDSS Studio"
    name = next((support / "Waveforms").glob("*.wave")).stem
    words, at = [], 0.1
    for w in ["大家", "好，", "欢迎", "来到", "我的", "频道。", "今天", "我们", "用", "AI", "来", "剪", "一条", "三十", "秒", "的", "短片，",
              "全程", "不用", "自己", "动手。", "你", "准备", "好了", "吗？"]:
        length = 0.19 * len(w.strip("，。？"))
        words.append({"start": round(at, 2), "end": round(at + length, 2), "text": w})
        at += length + (0.35 if w[-1] in "，。？" else 0)
    (support / "Transcripts").mkdir(parents=True, exist_ok=True)
    (support / "Transcripts" / f"{name}.json").write_text(json.dumps({"words": words, "language": ""}, ensure_ascii=False))
    say("read back:", tool("get_transcript", 90, asset_id=asset)[:600])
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
