#!/usr/bin/env python3
"""Draft: "Timeline of tennis" as a user page, built with the live modules (TimelineRail, OutlineList, OutlineTable,
ViewSwitcher).

Usage: python3 tools/convert_tennis.py [--module=TimelineRail/sandbox] [out.wikitext]

The events come from [[History of tennis]] on English Wikipedia (CC BY-SA 4.0). The wording is a condensed rewrite; the
footnote that follows the named phrase ("ref") in that article is copied to the event. The pictures are the article's
own (Commons, public domain or CC BY / CC BY-SA) and a few more from Commons; each is checked to exist by
tools/check_wikitext.py. Say in the edit summary that text and sources are adapted from [[History of tennis]].
"""
import pathlib, re, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from outline_call import invoke
from wp_refs import ArticleRefs

root = pathlib.Path(__file__).resolve().parent.parent
FLAGS = [a for a in sys.argv[1:] if a.startswith('--')]
ARGS = [a for a in sys.argv[1:] if not a.startswith('--')]
MODULE = next((f.split('=', 1)[1] for f in FLAGS if f.startswith('--module=')), 'TimelineRail')
out = pathlib.Path(ARGS[0]) if ARGS else root / 'drafts' / 'User_Fanaro009_Timeline_of_tennis__lua.wikitext'

refs = ArticleRefs('History of tennis', prefix='tn')

# ---------------------------------------------------------------- the events
# Section: (title, introduction or None, [event]). Event: (date, title, text, phrase of the article, [(file, caption)]).
# `phrase` names the sentence of the article whose footnote is used (None: no footnote).
S = [
 ('Origins', 'Before the racket, a game played with the hand, in France.', [
  ('12th century', 'Jeu de paume',
   'Most historians believe tennis began in northern France. The ball is struck with the palm of the hand, hence the name [[jeu de paume]], "game of the palm". At first it is played with a bare hand, later with a glove, and may have been played in monastery cloisters, although the courts look more like medieval courtyards and streets.',
   'Most historians believe that tennis originated', []),
  ('Mid-14th century', 'The word "tennis"',
   'The word enters English from the Anglo-Norman <i>tenez</i>, "hold!" or "receive!", the call of the server to his opponent. Its first appearance in English literature is in [[John Gower]]\'s poem "In Praise of Peace", dedicated to [[Henry IV of England|Henry IV]] (1400).',
   'The word tennis came into use', []),
  ('c. 1500', 'Tennis in literature',
   'A tennis ball is one of the three gifts of the shepherds to the newborn Christ in <i>[[The Second Shepherds\' Play]]</i>, and in <i>[[The Turke and Gowin]]</i> Sir Gawain plays tennis against 17 giants.',
   'References to tennis are found in literature', [('Real-tennis-rackets-balls.jpg', 'Real tennis racquets and balls, at the [[Falkland Palace Royal Tennis Club]].')]),
  ('1437', 'The death of James I of Scotland',
   'At the [[Blackfriars, Perth|Blackfriars]] in Perth, tennis indirectly kills [[James I of Scotland|King James I]]: the drain through which he hoped to escape assassins had been blocked to stop tennis balls from being lost.',
   'In 1437 at the', []),
  ('1509–1547', 'Henry VIII',
   'Royal interest in the game in England began with [[Henry V of England|Henry V]] (1413–22), but [[Henry VIII of England|Henry VIII]] made the biggest impact. In 1530 he plays with gusto on the court he has built at [[Hampton Court Palace|Hampton Court]]. It is believed that [[Anne Boleyn]] was watching a game of real tennis when she was arrested.',
   'In England, royal interest in the game began', [('Henry VIII after Holbein.jpg', '[[Henry VIII of England|Henry VIII]], after [[Hans Holbein the Younger|Holbein]].'),
                                                     ('Royal Tennis Court, Hampton Court Palace - geograph.org.uk - 1107628.jpg', 'The [[Royal Tennis Court, Hampton Court|Royal Tennis Court]] at Hampton Court Palace.')]),
  ('1515–1559', 'French royal players',
   '[[Francis I of France]] (1515–47) builds courts and encourages play among courtiers and commoners; his successor [[Henry II of France|Henry II]] (1547–59) is also an excellent player. By the 16th century the glove has become a racquet, the game has moved to an enclosed court and the rules have stabilised: real tennis.',
   'Francis I of France', []),
  ('1555', 'The first book about tennis',
   'The Italian priest Antonio Scaino da Salò writes <i>Trattato del Giuoco della Palla</i>, the first known book about tennis.',
   'In 1555 an Italian priest', []),
  ('1571', 'The first professional "tour"',
   '[[Charles IX of France|King Charles IX]] grants a constitution to the Corporation of Tennis Professionals, with three levels: apprentice, associate and master.',
   'granted a constitution to the Corporation', []),
  ('1599', 'First rules; Shakespeare',
   'A professional named Forbet writes and publishes the first codification of the rules. The same year, in [[William Shakespeare]]\'s <i>[[Henry V (play)|Henry V]]</i>, a basket of "tennis balles" is given to the king in mockery of his youth.',
   'A professional named Forbet', []),
  ('1752–1753', 'The Death of Hyacinth',
   'Giambattista Tiepolo paints <i>The Death of Hyacinth</i>, one of the earliest paintings to feature tennis (a strung racquet and three balls). It was commissioned by a German count who was an avid tennis player.',
   'Tiepolo', []),
  ('20 June 1789', 'The Tennis Court Oath',
   'Locked out of a meeting of the Estates-General, members of the Third Estate convene at a real tennis court near [[Palace of Versailles|Versailles]] and sign a pledge, a decisive early step of the [[French Revolution]]. The Revolution also leads to many real tennis courts in France being decommissioned.',
   'Tennis Court Oath', [('Jacques Louis David - Le serment du Jeu de Paume - Google Art Project cropped.jpg', '<i>[[Tennis Court Oath|The Tennis Court Oath]]</i>, by [[Jacques-Louis David]].')]),
 ]),
 ('Lawn tennis', 'Two separate inventions, in England.', [
  ('1767', 'Field tennis',
   'The lawyer and memoirist [[William Hickey (memoirist)|William Hickey]] recalls a club that met at the Red House in Battersea fields and played "an invention of our own", called field tennis, on a field kept "as smooth as a bowling green".',
   'William Hickey', []),
  ('1859–1865', 'Gem and Perera in Edgbaston',
   'In Birmingham, the solicitor [[Harry Gem]] and the Spanish merchant [[Augurio Perera]] combine elements of racquets and a [[ball of wind]] and play on a [[croquet]] lawn in Edgbaston.',
   'Between 1859 and 1865', [('Tennis birthplace Edgbaston.jpg', 'Augurio Perera\'s house in Edgbaston, where he and Harry Gem first played lawn tennis.')]),
  ('1872', 'Rules of real tennis; Leamington',
   'The [[Marylebone Cricket Club]]\'s 1872 Rules of Real Tennis are regarded as the most authoritative. Gem and Perera move to [[Leamington Spa]].',
   'By the late 19th century real tennis', []),
  ('December 1873', 'Wingfield\'s hourglass court',
   'Major [[Walter Clopton Wingfield]] designs an hourglass-shaped court in order to obtain a patent on it; the rectangular court was already in use and could not be patented. A temporary patent follows in February 1874.',
   'In December 1873 Major', [('Lawn Tennis Court 1874.jpg', 'Wingfield\'s lawn tennis court, 1874.')]),
  ('1874', 'Sphairistikè, and the first club',
   'Wingfield markets a boxed set with all the equipment, and his eight-page rule book <i>Sphairistike or Lawn Tennis</i> (copyrighted, not patented) spreads the game. In Leamington, Gem, Perera and two doctors from the Warneford Hospital found the world\'s first tennis club. Lawn tennis is also played in the United States on a grass court at Nahant, Massachusetts.',
   'Wingfield did patent his hourglass court', [('Lawn Tennis rule book cover, 1874.jpg', 'The cover of the first edition of Wingfield\'s book, February 1874.')]),
  ('1875', 'The MCC Laws of Lawn Tennis',
   'After an open meeting at Lord\'s in March, the Marylebone Cricket Club publishes the <i>Laws of Lawn Tennis</i> in May. Lawn tennis has by now virtually supplanted [[croquet]] and [[badminton]] as an outdoor game for men and women.',
   'In March 1875', [('Ett sällskap med både kvinnor och män i sommarkläder framför en byggnad. Några spelar tennis, dubbel, medan andra är åskådare. NMA.0094374.jpg', 'Amateur tennis match in Sweden, 1892.')]),
 ]),
 ('Amateur era', 'Tournaments, federations and cups before 1968.', [
  ('1877', 'Wimbledon',
   'The [[All England Lawn Tennis and Croquet Club]] founds [[The Championships, Wimbledon|The Championships]] to raise money for the club. 22 men take part, and the winner receives a Silver Gilt Cup. The tournament is held on grass at Worple Road.',
   'were founded by the', [('Centre Court.jpg', 'Players on Wimbledon\'s [[Centre Court]], 2008.')]),
  ('1881', 'U.S. National Championship',
   'On 21 May the United States National Lawn Tennis Association (now the [[United States Tennis Association]]) is formed to standardise the rules. The men\'s singles championship, now the [[US Open (tennis)|US Open]], is first held in Newport, Rhode Island; the first American national tournament had been played in 1880 at Staten Island.',
   'The first American National tournament', []),
  ('1884–1887', 'Women at the Majors',
   'Wimbledon adds the Ladies\' Singles and Gentlemen\'s Doubles in 1884 (Ladies\' and Mixed Doubles follow in 1913). The U.S. National Women\'s Singles Championships are first held in 1887, in Philadelphia.',
   'In 1884 the Ladies Singles', []),
  ('1891', 'French Championships',
   'The [[French Open (tennis)|French Open]] begins as the Championnat de France, on clay. It is not recognised as a Major until it opens to all nationalities in 1925.',
   'dates to 1891', []),
  ('1896', 'Tennis at the Olympics',
   'Tennis is part of the 1896 Summer Olympics. It leaves the Games after 1924 and returns, 60 years later, as a demonstration event in 1984 and a full medal sport in Seoul in 1988.',
   'tennis withdrew from the Olympics', [('1896 Olympic tennis.jpg', '1896 Summer Olympics men\'s singles final.'),
                                         ('BASA-3K-7-422-11-1896 Summer Olympics.jpg', 'Tennis doubles final at the 1896 Olympic Games.')]),
  ('1900', 'The Davis Cup',
   'In 1898 [[Dwight F. Davis]] of the Harvard tennis team designs a tournament format to challenge the British. The first match, United States against Great Britain, is played in Boston in 1900; the Americans win the first three matches. By 1905 the tournament includes Belgium, Austria, France and Australasia.',
   'In 1898, [[Dwight F. Davis]]', [('Dwight Davis cropped.png', '[[Dwight F. Davis]] with the [[Davis Cup]].')]),
  ('1905', 'Australasian Championships',
   'The [[Australian Open]] is first played, as the Australasian Championships (Australia and New Zealand), on grass. It becomes a Major in 1924.',
   'was first played in 1905', []),
  ('1913', 'The ILTF',
   'Twelve national associations agree in Paris to form the International Lawn Tennis Federation, renamed the [[International Tennis Federation]] in 1977. The rules it promulgates in 1924 have remained remarkably stable; the one major change is the tie-break, designed by [[Jimmy Van Alen|James Van Alen]].',
   '1913 also saw 12 national', []),
  ('1923', 'The Wightman Cup',
   '[[Hazel Hotchkiss Wightman]], whose 1919 proposal for a women\'s team competition had been turned down, donates a trophy for an annual match between the United States and Great Britain: the [[Wightman Cup]].',
   'was first proposed in 1919', []),
  ('1924–1928', 'The Four Majors',
   'The Australian, French, US and Wimbledon tournaments become the four Majors, designated by the ILTF from the mid-1920s (the French Open opens to all in 1925). Winning all four in one year is the Calendar [[Grand Slam (tennis)|Grand Slam]]. In 1928 the French tournament is named after the [[Stade Roland Garros]].',
   'Since the mid-1920s they became', []),
  ('1926', 'The first professional tour',
   'The promoter [[C. C. Pyle]] organises the first professional tour, with American and French players playing exhibition matches to paying audiences. [[Suzanne Lenglen]] accepts $50,000 for a series against [[Mary K. Browne]]. Players who turn professional cannot compete in the major amateur tournaments.',
   'In 1926, promoter', [('Suzanne lenglen 1920.jpg', '[[Suzanne Lenglen]], 1920.')]),
  ('1927–1934', 'The Pro Championships',
   'The [[U.S. Pro Tennis Championships]] begin in 1927, the [[French Pro Championship]] in 1930 and the [[Wembley Championship]] in 1934: the Grand Slams of the professional game.',
   'The most prestigious was usually', []),
  ('1930s', 'Miniten',
   'A tennis-like game, [[Miniten]], is developed within the naturist movement, played with a wooden bat on a smaller court.',
   None, []),
  ('1941–1958', 'Women professionals again',
   '[[Alice Marble]] headlines a tour in 1941; [[Pauline Betz]] and [[Sarah Palfrey Cooke]] play exhibition matches in 1947; and [[Althea Gibson]] turns professional in 1958.',
   'the women did not compete as professionals', []),
  ('1954', 'International Tennis Hall of Fame',
   '[[Jimmy Van Alen|James Van Alen]] founds the [[International Tennis Hall of Fame]], a non-profit museum in Newport, Rhode Island.',
   'In 1954, [[Jimmy Van Alen', []),
  ('1963', 'The Federation Cup',
   'The first Federation Cup, a Davis Cup-style competition for national women\'s teams, is played with 16 countries over one week, as part of the ITF\'s 50th anniversary. In 1995 it becomes the Fed Cup.',
   'The first Federation Cup', []),
 ]),
 ('Open Era', 'From 1968, professionals and amateurs play the same tournaments.', [
  ('April 1968', 'The Open Era begins',
   'Grand Slam tournaments agree to open their events to professional players. The first open event is the British Hard Court Championships at Bournemouth in April; the first open Grand Slam is the French Open in May. Both are won by [[Ken Rosewall]].',
   "The '''Open Era''' began in April 1968", []),
  ('1968–1969', 'NTL and WCT',
   'Most of the best players are under contract to two promoters: the [[National Tennis League]] (with [[Rod Laver]], Rosewall and others) and [[World Championship Tennis]] (the "[[Handsome Eight]]"). Their boycotts of Grand Slam events mark the first years of the era.',
   'In 1968, a few professionals', [('Top Tennis Toernooi 1969 in Amsterdam Rod Laver , aktie, Bestanddeelnr 922-4468.jpg', '[[Rod Laver]], 1969.')]),
  ('1970', 'The Grand Prix circuit',
   '[[Jack Kramer]] devises the [[Grand Prix tennis circuit]]: a series of tournaments with a bonus pool split by a cumulative point system. Twenty-seven tournaments are played in its first year.',
   '[[Jack Kramer]], the best player of the late 1940s', []),
  ('1970–1973', 'Women\'s tour',
   'When the promoter of the Pacific Southwest Championships offers women $7,500 against the men\'s $50,000, [[Billie Jean King]] and [[Rosie Casals]] urge a boycott. [[Gladys Heldman]] answers with a separate women\'s tour sponsored by Virginia Slims, and in 1973 the US Open is the first Major to offer equal prize money.',
   'Gladys Heldman', []),
  ('1972', 'The ATP is formed',
   'At the US Open in September, the players agree to form a syndicate to protect themselves from promoters and associations: the [[Association of Tennis Professionals]].',
   'At the [[1972 US Open (tennis)|1972 US Open]]', []),
  ('1973', 'Wimbledon boycott, Battle of the Sexes, WTA',
   'After the ILTF bans [[Nikola Pilić]] from Wimbledon, 81 of 84 fellow ATP members boycott the tournament. In September [[Billie Jean King]] beats [[Bobby Riggs]] in the [[Battle of the Sexes (tennis)|Battle of the Sexes]]. The [[Women\'s Tennis Association]] is formed.',
   'In 1973, there were four rival', []),
  ('1978', 'Circuits merge; Flushing Meadows',
   'The Grand Prix and WCT circuits merge. The US Open moves to a public park, the National Tennis Center at [[Flushing Meadows–Corona Park|Flushing Meadows]], accessible to anyone who buys a ticket.',
   'In 1978 the ILTF Grand Prix', [('USTA Billie Jean King National Tennis Center (48613535076).jpg', 'The [[USTA Billie Jean King National Tennis Center]].')]),
  ('1990', 'The ATP Tour',
   'The Association of Tennis Professionals, led by [[Hamilton Jordan]], replaces the Men\'s Tennis Council as governing body and establishes the [[ATP Tour]], with nine top events: from 1996 the "Super Nine", renamed the Masters Series in 2000 and the [[ATP World Tour Masters 1000|Masters 1000]] in 2009.',
   'In 1990, the Association of Tennis Professionals', []),
  ('1999', '130 nations',
   'On the Davis Cup\'s 100th anniversary, 130 nations compete. Open Era revenues from television rights and the global circuit help tennis shed its upper-class, Anglophone image.',
   'on its 100th anniversary', []),
 ]),
 ('Year-end No. 1 (men)', 'As listed in History of tennis.', [
  ('1968–1970', 'Rod Laver', None, None, []),
  ('1971', 'Ken Rosewall', None, None, []),
  ('1972', 'Ilie Năstase', None, None, []),
  ('1973', 'Tom Okker', None, None, []),
  ('1974', 'Björn Borg', None, None, []),
  ('1975', 'Arthur Ashe', None, None, []),
  ('1976', 'Jimmy Connors', None, None, []),
  ('1977', 'Guillermo Vilas', None, None, []),
  ('1978–1979', 'Björn Borg', None, None, []),
  ('1980', 'John McEnroe', None, None, []),
  ('1981–1986', 'Ivan Lendl', None, None, []),
  ('1990–1991', 'Stefan Edberg', None, None, []),
  ('1992–1995', 'Pete Sampras', None, None, []),
  ('1996', 'Goran Ivanišević', None, None, []),
  ('1997', 'Patrick Rafter', None, None, []),
  ('1998', 'Marcelo Ríos', None, None, []),
  ('1999', 'Andre Agassi', None, None, []),
  ('2000', 'Marat Safin', None, None, []),
  ('2001–2002', 'Lleyton Hewitt', None, None, []),
  ('2003–2006', 'Roger Federer', None, None,
   [('Roger Federer 2.jpg', '[[Roger Federer]]. The article names him a dominant player of the early 21st century.')]),
  ('2007–2008', 'Rafael Nadal', None, None, []),
  ('2009', 'Novak Djoković', None, None, []),
  ('2010', 'Rafael Nadal', None, None, []),
 ]),
]

lines = []
for title, intro, events in S:
    lines.append('!!== %s ==' % title)
    if intro:
        lines.append(intro)
    for date, name, text, phrase, files in events:
        for f, cap in files:
            lines.append('!![[File:%s|thumb|220px|%s]]' % (f, cap))
        row = '!!* %s ;; %s' % (date, name)
        if text:
            row += ' ;; ' + text + (refs.after(phrase) if phrase else '')
        lines.append(row)
body = refs.dedupe('\n'.join(lines))

HEAD = '\n'.join([
    '{{User sandbox}}',
    '<!-- Draft timeline of tennis. The events are a condensed rewrite of [[History of tennis]] (CC BY-SA 4.0): see that article\'s history for attribution. -->',
    '{{Short description|Timeline of the history of tennis}}',
    '',
    "This is a timeline of the '''[[history of tennis]]''', from the French ''[[jeu de paume]]'' of the 12th century to the Open Era. "
    'The text and the sources are adapted from [[History of tennis]]. Pick another view with the button at the top right of the timeline.',
    '',
    '==Timeline==',
    invoke(MODULE, 'tennis', body, labels=('Timeline', 'List', 'Table'), flags=['--switcher']),
    '',
    '==See also==',
    '* [[History of tennis]]',
    '* [[Real tennis]]',
    '* [[Tennis]]',
    '',
    '==References==',
    '{{reflist}}',
    '',
])
out.write_text(HEAD)
print('wrote', out, len(HEAD), 'bytes')
for m in refs.missing:
    print(m)
