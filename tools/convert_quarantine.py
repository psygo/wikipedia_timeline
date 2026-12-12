#!/usr/bin/env python3
"""Draft for en.wiktionary.org: User:Fanaro009/quarantine, a copy of the entry [[quarantine]] with a timeline of the noun.

Usage: python3 tools/convert_quarantine.py [--module=TimelineRail] [--switcher] [--section] [out.wikitext]

--section writes only the ====Timeline==== section, calling the timeline through the wrapper template {{TimelineRail/outline}}
(Wiktionary does not allow {{#invoke:}} directly in the entry namespace), to paste into the entry by hand. The tool itself
never edits an entry. |toc=no keeps the section titles plain, so the entry's own headings and table of contents are not touched.

The entry is fetched live (Wiktionary text is CC BY-SA 4.0; say so in the edit summary: "copy of [[quarantine]] with a
timeline section"). The timeline goes at the end of the English Noun section, before Verb. Every event is a dated
quotation or dated statement of the entry itself (nothing from outside it), grouped by sense, with the date as the entry
gives it. The verb's quotations are not in it. With --switcher it has the View button (Timeline, List, Table), which needs the pages listed under
Wiktionary in README.md; without it only Module:TimelineRail and its stylesheet are needed. Only en.wiktionary.org is contacted.
"""
import pathlib, subprocess, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from outline_call import invoke

root = pathlib.Path(__file__).resolve().parent.parent
FLAGS = [a for a in sys.argv[1:] if a.startswith('--')]
ARGS = [a for a in sys.argv[1:] if not a.startswith('--')]
MODULE = next((f.split('=', 1)[1] for f in FLAGS if f.startswith('--module=')), 'TimelineRail')
SECTION = '--section' in FLAGS
FLAGS = [f for f in FLAGS if f != '--section']
out = pathlib.Path(ARGS[0]) if ARGS else root / 'drafts' / ('Wiktionary_quarantine__timeline_section.wikitext' if SECTION else 'Wiktionary_User_Fanaro009_quarantine__lua.wikitext')

entry = subprocess.run(['curl', '-s', '--max-time', '40', '-A', 'timeline-draft/1.0',
                        'https://en.wiktionary.org/w/index.php?title=quarantine&action=raw'],
                       capture_output=True, text=True, check=True).stdout

EVENTS = """\
!!== A period of forty days: widows, kings and Venice ==
!!* 1448 ;; Venice's lazaret ;; The entry dates to 1448 the forty-day isolation of ships at [[Venice]]'s [[lazaret]], to avoid new outbreaks of the [[bubonic plague]].
!!* c. 1523 ;; A widow's forty days ;; John Rastell, ''Exposiciones Terminorum Legum Anglorum'': ''querentyne'' is the forty days in which a widow may hold the manor house while her dower is assigned.
!!* 1728 ;; The King's quarantain ;; Ephraim Chambers, ''Cyclopaedia'': "Quarantain of the King" is a truce of forty days appointed by St. Louis, during which no revenge could be taken on the relations or friends of the enemy.
!!* 1818 ;; Forty days of security ;; Alexander Ranken, ''The History of France'': the King's ''quarantain'' gave forty days to the friends or relations of a principal in a private war to grant or find security.
!!== Isolation against disease ==
!!* 1649 ;; Galleys at Toulon ;; ''Moderate Intelligencer'': the galleys at [[Toulon]] are about to finish their ''Quarantaine'' when three more arrive and delay them.
!!* 26 November 1663 ;; Pepys on the word ;; [[Samuel Pepys]], ''Diary'': ships must "perform their Quarantine"; he notes it was set at 30 days, "contrary to the import of the word", and that in general use it now means the thing, not the time spent in doing it.
!!* 1796 ;; Dogs ;; Edward Darwin, ''Zoonomia'': the "dreadful malady" could be ended by making all the dogs of Great Britain perform a kind of quarantine for some weeks.
!!* 1859 ;; Lepers ;; J. M. Jephson, ''Narrative of a Walking Tour in Brittany'': the lepers often sought a voluntary death as the only escape from their "perpetual quarantine".
!!* 1922 ;; Plants ;; ''Encyclopaedia Britannica'', 12th ed.: imported plants were once grown in a quarantine ground under a Government botanist until it was certain they had no disease.
!!* 20 March 2020 ;; Home quarantine ;; ''Taiwan News'': President Tsai thanks everyone who has dutifully followed home quarantine and self-health management.
!!== Figurative uses and a place ==
!!* 1667 ;; A long quarantine ;; John Denham, ''The Second Advice to a Painter'': Sandwich is to "languish a long Quarrentine" in Spain until he is clean.
!!* April 1806 ;; A place of quarantine ;; Reginald Heber, ''Journal'': wood, millet, rye, barley and wheat are brought to the quarantine to barter with the Cossacks for salt.
!!* 27 November 1816 ;; Family events ;; [[Lord Byron]], Letter: "What I wish to put under Quarantine are family events."
!!== Politics ==
!!* 16 December 1891 ;; Diplomatic quarantine ;; ''New York Times'': a great power that establishes "diplomatic quarantine" against smaller states.
!!* 6 October 1937 ;; Roosevelt's quarantine ;; ''New York Herald Tribune'': President Roosevelt advocates "a collective 'quarantine' of aggressor nations", a use the entry's etymology says was popularized by his administration's approach to the Axis powers.
!!* 22 October 1962 ;; Kennedy and Cuba ;; [[John F. Kennedy]], Address to the American People: "a strict quarantine on all offensive military equipment under shipment to Cuba is being initiated", during the [[Cuban Missile Crisis]].
!!== Computing ==
!!* 21 March 1988 ;; Canary ;; ''InfoWorld'': Canary, a "quarantine" program used as a sample to test for a virus.
!!* 2 February 1989 ;; Futile quarantine ;; ''American Banker'': at least one expert says a quarantine can be futile if the software carries a time-activated virus.
!!* December 2004 ;; Quarantined mail ;; ''.Net'', No. 131: if the sender does not click the link, the message stays "in quarantine".
"""

timeline = '====Timeline====\nDated quotations of the noun above, by sense.\n' + invoke(MODULE, 'quarantine', EVENTS, flags=FLAGS) + '\n\n'
if SECTION:
    call = '{{#invoke:%s|outline |id=quarantine\n|text=\n' % MODULE
    if call not in timeline:
        raise SystemExit('--section works without --switcher only')
    out.write_text(timeline.replace(call, '{{TimelineRail/outline\n|id=quarantine\n|toc=no\n|text=\n').rstrip('\n') + '\n')
    print('wrote', out); raise SystemExit(0)
marker = '\n===Verb===\n'
head, sep, rest = entry.partition('==English==')
eng = rest
if sep == '' or eng.count(marker) != 1:
    raise SystemExit('unexpected entry layout (no single ===Verb=== after ==English==)')
page = ('<!-- Copy of [[quarantine]] (CC BY-SA 4.0, see that entry\'s history for attribution) with a timeline section added. -->\n'
        + head + sep + eng.replace(marker, '\n' + timeline.rstrip('\n') + '\n' + marker, 1))
out.write_text(page)
print('wrote', out, len(page), 'bytes')
