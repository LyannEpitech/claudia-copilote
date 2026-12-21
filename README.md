# Claudia, a voice co-pilot for Elite Dangerous

**English** · [Français](README.fr.md)

Claudia talks, listens and shows information while you play Elite Dangerous, in English or French. She reads the files the game writes itself (journals, ship status) and never touches the game's memory or files.

A player project, **not affiliated with Frontier Developments**. Elite Dangerous is a trademark of Frontier Developments plc.

> **Game rules: read this before turning on voice orders.** Voice orders send key presses to the game. Frontier has not approved Claudia. The game's licence agreement forbids "automation software" without defining exactly where the line is. See [What Frontier's rules say](#what-frontiers-rules-say). This part is off by default and everything else works without it.

> **Early version (0.1.0).** Used in game on a single Windows 11 PC, **in French**: voice, wake word, orders, overlay, announcements and the link with Claude. **The English version has only been checked by automated tests**: the English voice, a real microphone and the English game client have not been tried. **Also untested: a full installation on a fresh PC** (downloads included) and installation through the plugin. Please report problems in the Issues.

## What it does

| Feature | Without Claude Code | With Claude Code |
| --- | --- | --- |
| Announcements: arrival, plants, distance between samples, oxygen, attack, fuel | yes | yes |
| Overlay on top of the game | yes | yes |
| Simple voice orders (one game key) | yes | yes |
| Route copied to the clipboard stop by stop | yes | yes |
| Free questions, searches, spoken answers | **no** | yes |
| Trade loops, ship builds, engineers, materials | **no** | with [ed-mcp](#optional-more-tools-with-ed-mcp) |

Conversation relies on an open Claude Code session, which reads your voice messages and answers. Without it, a free question is transcribed and gets no reply.

## Requirements

- Windows 10 or 11, Elite Dangerous in borderless mode (the overlay cannot cover exclusive full screen)
- Python 3.12 and Git
- A microphone
- About 2 GB of disk space. Everything runs on the CPU.
- Claude Code for conversation

## Install with Claude

In Claude Code, on the PC that runs the game:

```
/plugin marketplace add LyannEpitech/claudia-copilote
/plugin install claudia-copilote@claudia-copilote
```

Then ask "install Claudia", or type `/claudia-copilote:claudia install`. Claude fetches the project, announces each download and waits for your written approval. Updates are never automatic: Claude suggests a `git pull` and you decide.

## Install by hand

Clone the repository, then in its folder:

```powershell
.\scripts\installer.ps1 -Language en
```

The script asks before each step. Models are not in the repository: the Piper voice (about 63 MB) and Whisper small (about 465 MB) are downloaded from huggingface.co.

## Optional: more tools with ed-mcp

[ed-mcp](https://github.com/pilotso11/ed-mcp) is an independent project by Seth Osher (MIT licence). It gives Claude extra tools: stations and their services, trade loops, ship builds, engineers and materials. Claudia works without it, using her own scripts.

It needs Claude Code and Node.js 22 or later. The skill offers it and waits for your written approval. By hand, in PowerShell:

```powershell
claude mcp add ed-mcp -s user '--' cmd /c npx -y ed-mcp@0.12.0
```

Then open a new Claude Code session. The version is fixed on purpose: this is the one we use. npm downloads it from npmjs.org. To remove it: `claude mcp remove ed-mcp -s user`.

Inara, EDSM and Frontier accounts are optional. Enter your own keys on the settings page it opens, never in the chat.

## Use

```powershell
.\scripts\start.ps1
.\scripts\stop.ps1
```

Hold the key to the left of `1`, under Escape (`` ` `` on a US keyboard), speak, release.

Two options are off at first:

```powershell
.\.venv\Scripts\python.exe -m claudia.options wake on
.\.venv\Scripts\python.exe -m claudia.options orders on
```

- `wake`: the microphone stays open and reacts when a sentence contains "Claudia". Say "Claudia, stop listening" to turn it off.
- `orders`: turns on the orders below. Say "Claudia, turn off the orders" to turn them off; this needs `wake` to be on. Otherwise use `orders off`.

Preview the overlay with made-up values, with the game open in front:

```powershell
.\.venv\Scripts\python.exe -m claudia.affichage.overlay demo
```

### Language

At first Claudia follows Windows: French if Windows is in French, English otherwise. To change it:

```powershell
.\.venv\Scripts\python.exe -m claudia.options language en
```

Then restart the services. Each language has its own voice: download a missing one with `.\scripts\installer.ps1 -Step voix -Language en`.

### Voice orders

With the key, the order alone is enough. With the wake word: "Claudia, gear down". Several wordings are understood.

| Order | Effect |
| --- | --- |
| gear down / gear up | landing gear |
| lights on / lights off | ship lights |
| night vision on / night vision off | night vision |
| target the ship ahead / the next enemy / the highest threat | selects a target, never fires |
| deploy / retract weapons, hardpoints | hardpoints, without firing |
| power to engines / shields / weapons | one pip, repeat if needed |
| balance power | even distribution |
| launch a heat sink | heat sink |
| next jump, jump, engage FSD | charges the jump to the target |
| enter / exit supercruise | supercruise |
| throttle to 100, 75, 50 percent, cut the throttle | speed |
| target the next system | next stop on the route |
| next fire group | next fire group |
| open / close the galaxy map, the system map | maps |

Each action needs a keyboard key (or a mouse side button) in the game options.

### Tools

Run them with `.\.venv\Scripts\python.exe -m …` from the project folder. Module names are in French.

| Module | Purpose |
| --- | --- |
| `claudia.services status` | what is running |
| `claudia.navigation.itin` | route by stops (`set`, `csv`, `show`, `skip`, `stop`) |
| `claudia.affichage.objectif` | station or planet to reach, with the next action |
| `claudia.affichage.fiche` | free text on screen |
| `claudia.affichage.pointeur` | ring and label on a spot of the game window, in % of its size (`pointeur 70 40 "text" [s]`, `stop`) |
| `claudia.journal.cible` | verdict on the ships targeted today (Claudia also says it live, once per ship, after the scan) |
| `claudia.journal.equipement` | modules sold at the station; price 0 means mercenary loot, not credits |
| `claudia.veille` | one listener for Claude: voice messages and moments to chat, in a single stream |
| `claudia.journal.bilan` | bodies and signals in the current system |
| `claudia.journal.cap` | distance and heading to a point |
| `claudia.navigation.connu` | systems on the route missing from EDSM and Spansh |
| `claudia.navigation.stratum`, `sur`, `loin` | planet searches around you (output in French) |

## Settings

The game folders and the most recent key bindings file are found automatically. These environment variables override them:

| Variable | Purpose | Default |
| --- | --- | --- |
| `CLAUDIA_LANGUAGE` | `en` or `fr` | saved choice, otherwise the Windows language |
| `CLAUDIA_JOURNAUX` | game journal folder | `Saved Games\Frontier Developments\Elite Dangerous` |
| `CLAUDIA_RACCOURCIS` | folder of the `.binds` files | `%LOCALAPPDATA%\Frontier Developments\Elite Dangerous\Options\Bindings` |
| `CLAUDIA_MICRO` | part of the microphone name | Windows default microphone |
| `CLAUDIA_TOUCHE` | Windows virtual key code of the talk key | key to the left of `1` |
| `CLAUDIA_VOIX` | Piper voice file | `modeles\en_US-ljspeech-medium.onnx`, or `fr_FR-siwis-medium.onnx` in French |
| `CLAUDIA_VOCABULAIRE` | names to recognise better, separated by commas | empty |
| `CLAUDIA_ETAT` | runtime data folder | `etat` |

## What Frontier's rules say

Checked on 13 December 2026. This is not legal advice, and rules can change.

- **The licence agreement** ([version published on Steam](https://store.steampowered.com/eula/359320_eula_0), clauses 3(c) to 3(e)) forbids cheats, automation software and unauthorised software designed to modify or defeat the game experience. It also forbids unauthorised software that harvests information about the game, and robots. It names neither voice commands nor tools that read the journal. Clause 8.1 lets Frontier end the licence if you breach it.
- **On the official forum**, a reply presented as coming from Frontier defines automation as [more than one in-game action per button press](https://forums.frontier.co.uk/threads/automating-multiple-fleet-carrier-jumps.627374/). We only saw this text through a search engine and could not confirm its author.
- **In 2015**, a player posted a copy of [a support reply](https://steamcommunity.com/app/359320/discussions/0/615086038682588277/?ctp=2) saying voice macros were accepted. It is old and second-hand: do not rely on it.

What Claudia does about it: one sentence sends **at most one key press**, never a key sequence, never firing or piloting, and only when you ask. We believe this stays within that definition, with no guarantee. Announcements and the overlay send no keys, but Frontier has not approved them either. For a firm answer, ask [Frontier support](https://customersupport.frontier.co.uk/).

## Privacy

- **Microphone**: sound is transcribed on your PC and not saved to disk. In continuous listening, a sentence without "Claudia" is forgotten without being written.
- **On your disk**: the `etat` folder, ignored by Git, keeps the text of messages addressed to Claudia, her replies and the last screenshot. You can empty it when everything is stopped; this also clears the saved language and options.
- **To Claude**: only if a session is listening. Each message goes with the game state (position, balance, latest journal events). The game area is captured if the game is in front, with whatever is shown on top of it, and Claude can open the image.
- **To Spansh and EDSM**: only if you start a search or the `route` service. Claudia's own scripts send system names, coordinates and search filters, never your commander name. Like any site, they see your IP address.
- **If you add ed-mcp**: it reads the journal, sends system and station names and search settings to Spansh, and contacts npmjs.org and GitHub. If you link an account, it also sends your key or login and your commander name to that service. See [its privacy page](https://github.com/pilotso11/ed-mcp/blob/main/PRIVACY.md).
- **To huggingface.co, pypi.org and GitHub**: for installation and updates.

## Limits

- One order sends one key press. No autopilot, no firing, no loops, no key sequences.
- Nothing is sent if the game is not in front, during a jump, or if a menu is open (except for the maps).
- The key bindings file is read, never changed.
- Speech recognition makes mistakes. Check system names.
- Species names are recognised with the game in English or French. In other game languages, some values and distances will be missing.
- The game does not report the suit battery: on-foot reminders are based on time, oxygen and distance.
- A system missing from EDSM and Spansh may still have been visited.
- Plant values are base values and may change with the game.

## Layout

Code, comments and file names are in French; what Claudia says and shows exists in both languages.

```
claudia/config.py       paths, settings, language
claudia/services.py     start and stop
claudia/voix/           microphone, wake word, transcription, speech, link with Claude
claudia/ordres/         sentence -> game key (anglais.py: English sentences)
claudia/affichage/      window on top of the game
claudia/journal/        journal reading, announcements, summaries
claudia/navigation/     route, Spansh, EDSM
skills/claudia/         instructions for Claude
tests/                  tests without microphone, keys or game
```

Services are separate processes that talk through files in the `etat` folder:

```
microphone -> voix.service -> recognised order -> game key
                           -> other sentence   -> inbox.txt -> veille (voix.ecoute + journal.bavard) -> Claude Code
game journal -> announcements, overlay
announcements, Claude -> out/*.txt -> voix.service -> speakers
```

## Tests

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests
```

They do not open the microphone, send no keys and use neither the network nor the models.

## Third-party components

None of the following is copied into the repository.

- [Piper](https://github.com/OHF-Voice/piper1-gpl) (`piper-tts`): GPL-3.0-or-later
- `en_US-ljspeech-medium` voice: LJ Speech dataset, public domain, according to its model card
- `fr_FR-siwis-medium` voice: SIWIS dataset, CC BY 4.0, according to its model card
- [faster-whisper](https://github.com/SYSTRAN/faster-whisper) and the `Systran/faster-whisper-small` model: MIT
- [ed-mcp](https://github.com/pilotso11/ed-mcp) by Seth Osher (optional): MIT
- [Spansh](https://spansh.co.uk) and [EDSM](https://www.edsm.net): public services run by players, please use them sparingly

## Licence

Copyright (C) 2026 claudia-copilote contributors.

Free software under the GNU GPL, version 3 or later (`GPL-3.0-or-later`), with no warranty. Full text: [LICENSE](LICENSE).
