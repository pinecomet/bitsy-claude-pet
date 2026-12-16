"""Claude Code hook: sends a notification to Bitsy (127.0.0.1:47999).

install.ps1 adds it to ~/.claude/settings.json:
    python "<dir>/notify.py" notification   -> Claude is waiting for you
    python "<dir>/notify.py" stop           -> Claude is done
    python "<dir>/notify.py" prompt         -> Claude starts a new task
If Bitsy is not running, nothing happens.
"""
import json
import os
import socket
import sys
import time

kind = sys.argv[1] if len(sys.argv) > 1 else "notification"
try:
    data = json.loads(sys.stdin.buffer.read().decode("utf-8", "replace") or "{}")
except ValueError:
    data = {}

project = os.path.basename((data.get("cwd") or "").rstrip("\\/")) or "Claude"

# Bitsy writes the title and default texts in the chosen language;
# this script only sends what happened.
prompt = ""
if kind == "stop":
    if data.get("stop_hook_active"):
        sys.exit(0)
    text = data.get("last_assistant_message") or ""
    level = "done"
elif kind == "prompt":
    prompt = " ".join(str(data.get("prompt", "")).split())[:90]
    text = ""
    level = "progress"
else:
    text = data.get("message") or ""
    level = "need"

text = " ".join(str(text).split())
if len(text) > 140:
    text = text[:137] + "..."

# Small log so Bitsy can tell you what happened while you were away (or while he was off).
# Only the time, the kind of event and the project folder name; never your prompts or Claude's text.
LOG = os.path.join(os.path.dirname(os.path.abspath(__file__)), "events.jsonl")
try:
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(json.dumps({"t": round(time.time()), "kind": level, "project": project}) + "\n")
    if os.path.getsize(LOG) > 40000:              # keep it small: the last 200 events
        with open(LOG, encoding="utf-8") as f:
            lines = f.readlines()[-200:]
        with open(LOG, "w", encoding="utf-8") as f:
            f.writelines(lines)
except OSError:
    pass

try:
    with socket.create_connection(("127.0.0.1", 47999), timeout=1) as s:
        s.sendall(json.dumps({"kind": level, "source": "code", "project": project,
                              "text": text, "prompt": prompt}).encode("utf-8"))
except OSError:
    pass
sys.exit(0)
