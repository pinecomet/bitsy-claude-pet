# Bitsy – Claude Pet

[![Tests](https://github.com/pinecomet/bitsy-claude-pet/actions/workflows/tests.yml/badge.svg)](https://github.com/pinecomet/bitsy-claude-pet/actions/workflows/tests.yml)

**A tiny pixel desktop pet for [Claude Code](https://claude.com/claude-code) on Windows.** Bitsy walks along the top of your taskbar across all your monitors, does little tricks, parachutes down when you drop him, and tells you in a small speech bubble when Claude Code needs you or has finished, instead of Windows toast notifications.

![Bitsy parachutes onto the taskbar, tells you Claude is done, celebrates, and asks when Claude needs you](docs/bitsy-demo.gif)

> Unofficial fan project. Not made by or affiliated with Anthropic.

## Install

You need **Windows** and **Python 3.8 or newer** ([python.org](https://www.python.org/downloads/), tick *Add python.exe to PATH*).

1. Download `bitsy-claude-pet.zip` from [Releases](../../releases) and unzip it.
2. Double-click **`install.bat`**.

Bitsy is installed to `%USERPROFILE%\Bitsy`, gets a Start menu shortcut and parachutes onto your screen right away. Installing again updates him and keeps your settings.

Extra options, from a terminal in the unzipped folder:

```powershell
.\install.bat -Autostart     # start Bitsy together with Windows
.\install.bat -NoClaude      # without Claude Code notifications
```

To remove him, run **`uninstall.bat`** in `%USERPROFILE%\Bitsy`.

## What Bitsy does

- Walks on top of the taskbar and across multiple monitors (hops up to higher screens, falls off lower ones)
- Seven tricks: sweeping, waving, looking around, dancing, stretching, jumping jacks, sneezing
- Shows Claude Code notifications in a compact speech bubble, and does a little happy jump with confetti when Claude has finished a task
- **Christmas edition** (automatic from 1 December to 6 January): a Santa hat, catching snowflakes, and building a snowman with a top hat and a carrot nose. Every third snowman comes alive with golden magic for a few seconds, then melts

![Bitsy in his Santa hat next to a snowman coming alive](docs/bitsy-christmas.png)

- **New Year** (automatic on 31 December and 1 January): Bitsy launches fireworks that burst above him
- **Snip to Claude** (Ctrl+Alt+S): drag a box around anything on any monitor, type your question, and the picture and question go straight to the Claude app. No saving, no dragging files
- **Usage warning**: Bitsy tells you when you have used 80% and 95% of your Claude usage limit, and when it resets
- **While you were away**: come back after 10 minutes or more (or start Bitsy in the morning) and one bubble tells you which tasks Claude finished and what is waiting for you

## Snip to Claude

![Snip a log error, type a question, and Bitsy sends both to Claude](docs/snip-demo.gif)

Press **Ctrl+Alt+S** (or choose *Snip to Claude* in Bitsy's menu). The screen dims and you drag a box:

| Action | What happens |
|---|---|
| **Drag** | Snips that part of the screen (works across all monitors) |
| **Click** | Snips the whole monitor under your mouse |
| **Enter** | Snips the monitor under your mouse |
| **Esc** or right-click | Cancels |

A small box then asks for your question: press **Enter** and Bitsy pastes the picture and your question into the Claude desktop app and sends it. Press **Esc** to paste just the picture. Using Claude Code in a terminal instead? Press **Alt+V** there to paste the image. A copy is kept in `Pictures\Bitsy snips` (you can turn that off).

Settings are under **Snip settings** in the menu: *Paste straight into the Claude app*, *Keep a copy in Pictures\Bitsy snips*, *Ask a question after snipping*, *Send it right away*, *Open snips folder*. Bitsy hides himself while you snip, so he is never in the picture.

![Bitsy walking, sweeping, waving, dancing, stretching, jumping and sleeping](docs/bitsy.png)

## Controls

| Action | What happens |
|---|---|
| **Click** (or right-click) | Opens the command menu |
| **Drag** | Pick him up and throw him. Dropped from high up, he opens his parachute |
| **Spin him around** | Spin him in a few circles while holding him and he gets dizzy |
| **Selection box** | Drag a selection box under him while he parachutes and he lands on it. Let go and he falls further |
| **Ctrl+Alt+P** | Sends him away, or brings him back above your mouse |
| **Ctrl+Alt+S** | Snip part of the screen and hand it to Claude |

**Command menu**

- **Snip to Claude**
- **Come to me** / **Follow my mouse** / **Jump**
- **Screens**: *Walk across all screens*, *Stay on screen 1/2/3*, *Visit screen …*
- **Stay here**, **Sit down**, **Go to sleep**
- **Do a trick**: any of the tricks above, *Celebrate*, plus *Catch snowflakes* and *Build a snowman* at Christmas time and *Fireworks* at New Year
- **Notifications**: *Only when Claude needs me*, *Also when Claude is done* or *All updates*, *Regular chats too*, *Celebrate when Claude is done*, *Warn me near my usage limit* and *Summary when I come back*
- **Snip settings**: *Paste straight into the Claude app*, *Keep a copy*, *Ask a question after snipping*, *Send it right away*, *Open snips folder*
- **Christmas** and **New Year**: *Automatic*, *Always on* or *Off*
- **Language**: 11 languages (see below)
- **Close all notifications**, **Go away**, **Quit**

**Notifications**: click the ✕ or the bubble to close one; right-click the bubble to close them all.

## Claude Code integration

`install.bat` adds three hooks to `~/.claude/settings.json`. Your existing settings are kept and a backup is saved first (`settings.json.bitsy-backup`). The hooks run in the background, so Claude never waits for them.

- **Notification**: Claude is waiting for your permission or answer
- **Stop**: Claude has finished its task
- **UserPromptSubmit**: Claude starts a new task (only shown with *All updates*)

All three run `notify.py`, which sends the message to Bitsy on `127.0.0.1:47999`. If Bitsy is not running, nothing happens. Other programs can make him talk too:

```python
import json, socket
with socket.create_connection(("127.0.0.1", 47999)) as s:
    s.sendall(json.dumps({"title": "Hello", "text": "I'm Bitsy!"}).encode())
```

**Regular chats (optional):** install the `uiautomation` package (`pip install uiautomation`) and turn on *Notifications → Regular chats too*. Bitsy then also tells you when a regular Claude chat has finished answering. He only reads button names in the Claude desktop window (such as *Stop response*), never what you type or what Claude answers. This may break when the Claude app changes. The same package lets Bitsy read the usage line in the Claude window for the *usage warning*.

**While you were away:** the Claude Code hook keeps a small log next to Bitsy (`events.jsonl`, at most a few hundred lines) with only the time, the kind of event and the project folder name, never your prompts or Claude's answers. Bitsy uses it for the summary when you come back.

To turn off the Claude desktop app's own banner notifications, go to **Settings → Notifications** in the app.

## Customising

At the top of `bitsy.pyw` you can easily change `S` (size), `G` (gravity) and the colours `BODY`, `DARK` and `EYE`. A new trick is a function `act_…(t, pet)` that returns a pose; add it to `ACTIONS` and `ACTION_NAMES`.

## Files

| File | Purpose |
|---|---|
| `bitsy.pyw` | Bitsy himself (Python + tkinter, no extra packages needed) |
| `translations.py` | All texts in 11 languages |
| `notify.py` | Claude Code hook that sends notifications to Bitsy |
| `claude_hooks.py` | Adds the hooks to Claude Code or removes them |
| `install.bat` / `install.ps1` | Install |
| `uninstall.bat` / `uninstall.ps1` | Uninstall |

## Language

Choose the language via click Bitsy → **Language**: English, 中文 (Mandarin Chinese), हिन्दी (Hindi), Español, Français, العربية (Arabic), বাংলা (Bengali), Português, Русский (Russian), اردو (Urdu) and Nederlands (Dutch). English is the default. The setting is remembered. Arabic and Urdu menus are fully right-to-left; inside the speech bubbles the order of numbers and English names in a sentence can look slightly off, because tkinter cannot lay out right-to-left text.

## Tests

Run `python tests/test_bitsy.py` on Windows. The tests also run automatically on GitHub for every change.

## License

MIT, see [LICENSE](LICENSE).

Assisted by Claude (Anthropic).
