# Bitsy – Claude Pet

Een klein oranje pixelbeestje dat over je bureaublad loopt en je laat weten wat Claude Code aan het doen is.

![Bitsy loopt, veegt, zwaait, danst, rekt zich uit, springt en slaapt](docs/bitsy.png)

Bitsy wandelt bovenop je taakbalk, over al je schermen. Hij doet kunstjes en springt met een parachute als je hem van hoog laat vallen. Als Claude Code je nodig heeft, of klaar is, zegt Bitsy dat in een klein tekstballonnetje. Je krijgt dan geen Windows-melding meer.

> Onofficieel fanproject. Bitsy is niet gemaakt door Anthropic en heeft geen band met Anthropic.

## Installeren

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

## Wat kan Bitsy?

| Doen | Wat er gebeurt |
|---|---|
| **Kort klikken** (of rechtermuisknop) | Het commandomenu opent |
| **Slepen** | Je pakt hem op. Gooi hem gerust weg. Valt hij van hoog, dan gaat zijn parachute open |
| **Ctrl+Alt+P** | Hij gaat weg, of komt terug boven je muis |

**Commando's in het menu**

- **Kom naar mij** / **Volg mijn muis**
- **Spring**
- **Schermen**: *Loop over alle schermen*, *Blijf op scherm 1/2/3*, *Even naar scherm …*
- **Blijf hier staan**, **Ga zitten**, **Ga slapen**
- **Doe een kunstje**: vegen, zwaaien, rondkijken, dansen, uitrekken, jumping jacks, niezen
- **Alle meldingen sluiten**, **Ga weg**, **Sluiten**

**Meldingen**: klik op het ✕ of op de ballon om er één te sluiten. Met de rechtermuisknop op de ballon sluit je ze allemaal.

## Koppeling met Claude Code

`install.bat` zet twee hooks in `~/.claude/settings.json`. Er wordt eerst een back-up gemaakt (`settings.json.bitsy-backup`).

- **Notification**: Claude wacht op je toestemming of je antwoord.
- **Stop**: Claude is klaar met zijn taak.

Beide roepen `notify.py` aan. Dat script stuurt de melding naar Bitsy op `127.0.0.1:47999`, en draait Bitsy niet, dan gebeurt er niets. Andere programma's kunnen Bitsy ook iets laten zeggen:

```python
import json, socket
with socket.create_connection(("127.0.0.1", 47999)) as s:
    s.sendall(json.dumps({"title": "Hallo", "text": "Ik ben Bitsy!"}).encode())
```

Wil je de bannermeldingen van de Claude-app zelf uitzetten? Dat doe je in de app onder **Instellingen → Meldingen**.

## Aanpassen

Bovenaan `bitsy.pyw` staan een paar instellingen die je makkelijk kunt veranderen: `S` (grootte), `G` (zwaartekracht) en de kleuren `BODY`, `DARK` en `EYE`. Een nieuw kunstje is een functie `act_…(t, pet)` die een houding teruggeeft. Zet hem daarna in `ACTIONS` en `ACTION_NAMES`.

## Bestanden

| Bestand | Waarvoor |
|---|---|
| `bitsy.pyw` | Bitsy zelf (Python + tkinter, geen extra pakketten) |
| `notify.py` | Claude Code-hook die meldingen naar Bitsy stuurt |
| `claude_hooks.py` | Zet de hooks in Claude Code of haalt ze weg |
| `install.bat` / `install.ps1` | Installeren |
| `uninstall.bat` / `uninstall.ps1` | Verwijderen |

## Licentie

MIT, zie [LICENSE](LICENSE).
