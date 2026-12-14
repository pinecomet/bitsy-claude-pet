"""Zet de Bitsy-hooks in ~/.claude/settings.json of haalt ze weg.

    python claude_hooks.py install <pad-naar-notify.py> <python.exe>
    python claude_hooks.py uninstall

Bestaande instellingen blijven staan; er wordt eerst een back-up gemaakt
(settings.json.bitsy-backup).
"""
import json
import os
import shutil
import sys

SETTINGS = os.path.join(os.path.expanduser("~"), ".claude", "settings.json")
EVENTS = {"Notification": "notification", "Stop": "stop", "UserPromptSubmit": "prompt"}
MARKERS = ("bitsy", "pixelpet/notify.py", "pixelpet\\notify.py")


def is_ours(hook):
    cmd = str(hook.get("command", "")).lower()
    return any(m in cmd for m in MARKERS) and "notify.py" in cmd


def load():
    if not os.path.exists(SETTINGS):
        return {}
    with open(SETTINGS, encoding="utf-8") as f:
        text = f.read().strip()
    return json.loads(text) if text else {}


def strip(settings):
    hooks = settings.get("hooks", {})
    for event in list(hooks):
        groups = []
        for group in hooks[event]:
            inner = [h for h in group.get("hooks", []) if not is_ours(h)]
            if inner:
                group["hooks"] = inner
                groups.append(group)
        if groups:
            hooks[event] = groups
        else:
            del hooks[event]
    if not hooks:
        settings.pop("hooks", None)


def save(settings):
    os.makedirs(os.path.dirname(SETTINGS), exist_ok=True)
    if os.path.exists(SETTINGS):
        shutil.copyfile(SETTINGS, SETTINGS + ".bitsy-backup")
    with open(SETTINGS, "w", encoding="utf-8") as f:
        json.dump(settings, f, indent=2, ensure_ascii=False)
        f.write("\n")


def main():
    action = sys.argv[1] if len(sys.argv) > 1 else ""
    settings = load()
    strip(settings)
    if action == "install":
        notify = sys.argv[2].replace("\\", "/")
        python = sys.argv[3].replace("\\", "/")
        hooks = settings.setdefault("hooks", {})
        for event, arg in EVENTS.items():
            hooks.setdefault(event, []).append({"hooks": [{
                "type": "command",
                "command": f'"{python}" "{notify}" {arg}',
                "timeout": 5,
                "async": True,
            }]})
        save(settings)
        print("Claude Code-meldingen gaan nu via Bitsy.")
    elif action == "uninstall":
        save(settings)
        print("Bitsy-hooks verwijderd uit Claude Code.")
    else:
        print(__doc__)
        sys.exit(1)


if __name__ == "__main__":
    main()
