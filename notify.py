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

kind = sys.argv[1] if len(sys.argv) > 1 else "notification"
try:
    data = json.loads(sys.stdin.buffer.read().decode("utf-8", "replace") or "{}")
except ValueError:
    data = {}

project = os.path.basename((data.get("cwd") or "").rstrip("\\/")) or "Claude"

if kind == "stop":
    if data.get("stop_hook_active"):
        sys.exit(0)
    text = data.get("last_assistant_message") or "I'm done."
    title = f"Done · {project}"
    level = "done"
elif kind == "prompt":
    prompt = " ".join(str(data.get("prompt", "")).split())
    text = f"On it: \u201c{prompt[:90]}\u201d" if prompt else "On it."
    title = f"Working · {project}"
    level = "progress"
else:
    level = "need"
    text = data.get("message") or "Claude needs you."
    title = data.get("title") or f"Claude · {project}"

text = " ".join(str(text).split())
if len(text) > 140:
    text = text[:137] + "..."

try:
    with socket.create_connection(("127.0.0.1", 47999), timeout=1) as s:
        s.sendall(json.dumps({"title": title, "text": text, "kind": level,
                              "source": "code"}).encode("utf-8"))
except OSError:
    pass
sys.exit(0)
