#!/usr/bin/env python3
"""Draft for en.wiktionary.org: User:Fanaro009/niger, a copy of the entry [[niger]] with a timeline section.

Usage: python3 tools/convert_niger.py [--module=TimelineRail] [out.wikitext]

The entry is fetched live (Wiktionary text is CC BY-SA 4.0; say so in the edit summary: "copy of [[niger]] with a
timeline section"). The timeline goes at the end of the Latin Usage notes, before Declension, and only uses what the
entry itself quotes: the two Latin passages (Ovid, Suetonius). Add more events with a source before using it for
anything but a test. Has the View button (Timeline, List, Table). Needs the modules, the stylesheets and the script listed under Wiktionary in README.md, on Wiktionary (a separate wiki,
nothing is shared with Wikipedia): see "Wiktionary" in README.md. Only en.wiktionary.org is contacted.
"""
import pathlib, subprocess, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from outline_call import invoke

root = pathlib.Path(__file__).resolve().parent.parent
FLAGS = [a for a in sys.argv[1:] if a.startswith('--')]
ARGS = [a for a in sys.argv[1:] if not a.startswith('--')]
MODULE = next((f.split('=', 1)[1] for f in FLAGS if f.startswith('--module=')), 'TimelineRail')
out = pathlib.Path(ARGS[0]) if ARGS else root / 'drafts' / 'Wiktionary_User_Fanaro009_niger__lua.wikitext'

entry = subprocess.run(['curl', '-s', '--max-time', '40', '-A', 'timeline-draft/1.0',
                        'https://en.wiktionary.org/w/index.php?title=niger&action=raw'],
                       capture_output=True, text=True, check=True).stdout
if '==Latin==' not in entry:
    raise SystemExit('the entry has no Latin section: the fetch failed or the entry changed')

EVENTS = """\
!!* Late 1st century BC ;; Ovid, ''Amores'' ;; ''Niger'' (here ''nigra'') describes dark hair: ''Leda fuit '''nigra''' conspicienda coma'', "Leda was famed for her black hair" (''Amores'' 2.4).
!!* c. AD 121 ;; Suetonius, ''De vita Caesarum'' ;; ''Niger'' describes the eyes of Julius Caesar, ''nigris uegetisque oculis'', "black and piercing eyes" (''Vita divi Iuli'' 45), and the hair of Nero's ancestor Lucius Domitius, turned "from black to ruddy" (''Vita Neronis'' 1)."""

# the outline inside Module:ViewSwitcher: Timeline (default), List and Table, chosen with the View button
timeline = '====Timeline====\n' + invoke(MODULE, 'niger', EVENTS, flags=['--switcher'] + FLAGS) + '\n\n'

marker = '====Declension===='
head, sep, latin = entry.partition('==Latin==')
if latin.count(marker) != 1 and '==Serbo-Croatian==' not in latin:
    raise SystemExit('unexpected entry layout')
latin_part, sep2, rest = latin.partition('==Serbo-Croatian==')
if latin_part.count(marker) != 1:
    raise SystemExit('expected one "%s" in the Latin section' % marker)
entry = head + sep + latin_part.replace(marker, timeline + marker) + sep2 + rest
page = ('<!-- Copy of [[niger]] (CC BY-SA 4.0, see that entry\'s history for attribution) with a timeline section added. -->\n'
        + entry)
out.write_text(page)
print('wrote', out, len(page), 'bytes')
