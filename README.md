# Bitsy – Claude Pet

**A tiny pixel desktop pet for [Claude Code](https://claude.com/claude-code) on Windows.** Bitsy walks along the top of your taskbar across all your monitors, does little tricks, parachutes down when you drop him, and tells you in a small speech bubble when Claude Code needs you or has finished, instead of Windows toast notifications.

![Bitsy walking, sweeping, waving, dancing, stretching, jumping and sleeping](docs/bitsy.png)

[English](#english) · [Nederlands](#nederlands)

> Unofficial fan project. Not made by or affiliated with Anthropic.

## English

**Install** (Windows + [Python 3.8+](https://www.python.org/downloads/)): download `bitsy-claude-pet.zip` from [Releases](../../releases), unzip it, double-click **`install.bat`**. Add `-Autostart` to start Bitsy with Windows, or `-NoClaude` to skip the Claude Code hooks. Remove him with `uninstall.bat`.

**Features**
- Walks on top of the taskbar and across multiple monitors (hops up to higher screens, falls off lower ones)
- Drag and throw him around; parachute when falling from high up
- Spin him around a few times and he gets dizzy (rolling eyes, stars, wobbling)
- Drag a selection box under him while he parachutes down and he lands on it
- Click him for a command menu: *come to me*, *follow my mouse*, *stay on screen 1/2/3*, *visit screen …*, *stay here*, *sit*, *sleep*, *do a trick*
- Seven animations: sweeping, waving, looking around, dancing, stretching, jumping jacks, sneezing
- **Christmas edition** (automatic from 1 December to 6 January): Santa hat, catching snowflakes, and building a snowman with a hat and carrot nose. Every third snowman comes alive with golden magic for a few seconds, then melts
- Claude Code `Notification` and `Stop` hooks show messages in a compact speech bubble (close with ✕)
- Notification settings: only when Claude needs you, also when it's done, or all updates (also when a session starts a new task)
- **Optional:** regular Claude chats too (needs `pip install uiautomation`; reads only button names in the Claude window, never chat text)
- `Ctrl+Alt+P` sends him away or brings him back
- Any program can make him talk: send `{"title": "...", "text": "..."}` as JSON to `127.0.0.1:47999`
- Single Python file, no dependencies besides the standard library (tkinter)

The installer adds the two hooks to `~/.claude/settings.json`, keeping your existing settings and saving a backup first (`settings.json.bitsy-backup`).

## Nederlands

Een klein oranje pixelbeestje dat over je bureaublad loopt en je laat weten wat Claude Code aan het doen is.

Bitsy wandelt bovenop je taakbalk, over al je schermen. Hij doet kunstjes en springt met een parachute als je hem van hoog laat vallen. Als Claude Code je nodig heeft, of klaar is, zegt Bitsy dat in een klein tekstballonnetje. Je krijgt dan geen Windows-melding meer.

### Installeren

Je hebt **Windows** en **Python 3.8 of nieuwer** nodig ([python.org](https://www.python.org/downloads/), vink *Add python.exe to PATH* aan).

1. Download `bitsy-claude-pet.zip` bij [Releases](../../releases) en pak hem uit.
2. Dubbelklik op **`install.bat`**.

Bitsy komt dan in `%USERPROFILE%\Bitsy` te staan. Je vindt hem in het Startmenu, en hij valt meteen met zijn parachute op je scherm.

Extra opties, op te geven in een terminal in de uitgepakte map:

```powershell
.\install.bat -Autostart     # start mee met Windows
.\install.bat -NoClaude      # zonder Claude Code-meldingen
```

Verwijderen kan met **`uninstall.bat`** in `%USERPROFILE%\Bitsy`.

### Wat kan Bitsy?

| Doen | Wat er gebeurt |
|---|---|
| **Kort klikken** (of rechtermuisknop) | Het commandomenu opent |
| **Slepen** | Je pakt hem op. Gooi hem gerust weg. Valt hij van hoog, dan gaat zijn parachute open |
| **Rondjes draaien** | Draai hem een paar keer rond terwijl je hem vasthoudt: hij wordt duizelig |
| **Selectievak** | Trek een selectievak onder hem terwijl hij aan zijn parachute hangt: hij landt erop. Laat je los, dan valt hij verder |
| **Ctrl+Alt+P** | Hij gaat weg, of komt terug boven je muis |

**Commando's in het menu**

- **Kom naar mij** / **Volg mijn muis**
- **Spring**
- **Schermen**: *Loop over alle schermen*, *Blijf op scherm 1/2/3*, *Even naar scherm …*
- **Blijf hier staan**, **Ga zitten**, **Ga slapen**
- **Doe een kunstje**: vegen, zwaaien, rondkijken, dansen, uitrekken, jumping jacks, niezen
- **Meldingen**: *Alleen als Claude mij nodig heeft*, *Ook als Claude klaar is* of *Alle updates*, en *Ook gewone chats* (daarvoor moet `uiautomation` geïnstalleerd zijn: `pip install uiautomation`)
- **Kerst**: *Automatisch* (1 december tot 6 januari), *Altijd aan* of *Uit*
- **Alle meldingen sluiten**, **Ga weg**, **Sluiten**

**Kersteditie**: in de kersttijd draagt Bitsy een kerstmuts, vangt hij sneeuwvlokken en bouwt hij sneeuwpoppen met een hoge hoed en een wortelneus. Elke derde sneeuwpop komt met gouden magie een paar seconden tot leven en smelt daarna. Je kunt beide ook kiezen bij *Doe een kunstje*.

![Bitsy met kerstmuts en een sneeuwpop die tot leven komt](docs/bitsy-kerst.png)

**Meldingen**: klik op het ✕ of op de ballon om er één te sluiten. Met de rechtermuisknop op de ballon sluit je ze allemaal.

### Koppeling met Claude Code

`install.bat` zet twee hooks in `~/.claude/settings.json`. Er wordt eerst een back-up gemaakt (`settings.json.bitsy-backup`).

- **Notification**: Claude wacht op je toestemming of je antwoord.
- **Stop**: Claude is klaar met zijn taak.
- **UserPromptSubmit**: Claude begint aan een nieuwe opdracht (alleen zichtbaar bij *Alle updates*).

Beide roepen `notify.py` aan. Dat script stuurt de melding naar Bitsy op `127.0.0.1:47999`, en draait Bitsy niet, dan gebeurt er niets. Andere programma's kunnen Bitsy ook iets laten zeggen:

```python
import json, socket
with socket.create_connection(("127.0.0.1", 47999)) as s:
    s.sendall(json.dumps({"title": "Hallo", "text": "Ik ben Bitsy!"}).encode())
```

Wil je de bannermeldingen van de Claude-app zelf uitzetten? Dat doe je in de app onder **Instellingen → Meldingen**.

### Aanpassen

Bovenaan `bitsy.pyw` staan een paar instellingen die je makkelijk kunt veranderen: `S` (grootte), `G` (zwaartekracht) en de kleuren `BODY`, `DARK` en `EYE`. Een nieuw kunstje is een functie `act_…(t, pet)` die een houding teruggeeft. Zet hem daarna in `ACTIONS` en `ACTION_NAMES`.

### Bestanden

| Bestand | Waarvoor |
|---|---|
| `bitsy.pyw` | Bitsy zelf (Python + tkinter, geen extra pakketten) |
| `notify.py` | Claude Code-hook die meldingen naar Bitsy stuurt |
| `claude_hooks.py` | Zet de hooks in Claude Code of haalt ze weg |
| `install.bat` / `install.ps1` | Installeren |
| `uninstall.bat` / `uninstall.ps1` | Verwijderen |

### Licentie

MIT, zie [LICENSE](LICENSE).
