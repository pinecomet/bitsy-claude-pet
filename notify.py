"""Claude Code-hook: stuurt een melding naar Bitsy (127.0.0.1:47999).

Wordt door install.ps1 in ~/.claude/settings.json gezet:
    python "<map>/notify.py" notification   -> Claude wacht op jou
    python "<map>/notify.py" stop           -> Claude is klaar
    python "<map>/notify.py" prompt         -> Claude begint aan een opdracht
Draait Bitsy niet, dan gebeurt er niets.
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
    text = data.get("last_assistant_message") or "Ik ben klaar."
    title = f"Klaar · {project}"
    level = "done"
elif kind == "prompt":
    prompt = " ".join(str(data.get("prompt", "")).split())
    text = f"Ik ga aan de slag: \u201c{prompt[:90]}\u201d" if prompt else "Ik ga aan de slag."
    title = f"Bezig · {project}"
    level = "progress"
else:
    level = "need"
    text = data.get("message") or "Claude heeft je nodig."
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
