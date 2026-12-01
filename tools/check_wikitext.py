#!/usr/bin/env python3
"""Check a draft before it is published: every [[link]] and [[File:...]] must exist (a red link is a typo or a
page that was moved), and the parser must run the page without a module error.

Usage: python3 tools/check_wikitext.py drafts/Some_draft.wikitext [--parse]

Without --parse only the titles are checked (one request per 50 titles). With --parse the text is also sent to
the English Wikipedia parse API (preview only, nothing is saved) and the include-size limit is reported.
Only en.wikipedia.org is contacted; every request has a 40 s limit and a 429 waits for Retry-After.
"""
import json, re, subprocess, sys, time, pathlib

path = pathlib.Path(sys.argv[1])
text = path.read_text()
API = 'https://en.wikipedia.org/w/api.php'


def call(args):
    for _ in range(5):
        cmd = ['curl', '-s', '--max-time', '40', '-A', 'timeline-draft/1.0', '-D', '-', '-G', API]
        for a in args:
            cmd += ['--data-urlencode', a]
        r = subprocess.run(cmd, capture_output=True, text=True).stdout
        head, _, body = r.replace('\r\n', '\n').partition('\n\n')
        if head.startswith('HTTP/2 429') or head.startswith('HTTP/1.1 429'):
            wait = re.search(r'retry-after: (\d+)', head, re.I)
            time.sleep(int(wait.group(1)) + 2 if wait else 40)
            continue
        try:
            return json.loads(body)
        except ValueError:
            time.sleep(10)
    raise SystemExit('the API did not answer')


def post(args):
    cmd = ['curl', '-s', '--max-time', '120', '-A', 'timeline-draft/1.0', API]
    for a in args:
        cmd += ['--data-urlencode', a]
    for _ in range(4):
        out = subprocess.run(cmd, capture_output=True, text=True).stdout
        try:
            return json.loads(out)
        except ValueError:
            time.sleep(40)
    raise SystemExit('the API did not answer')


body = re.sub(r'<ref[^>]*>.*?</ref>', '', text, flags=re.S)        # footnotes are copied as they are
links, files = set(), set()
for m in re.finditer(r'\[\[([^\[\]|#]+)', body):
    t = m.group(1).strip()
    if t.lower().startswith('file:'):
        files.add(t)
    elif not re.match(r'(category|image|media):', t, re.I):
        links.add(t)
titles = sorted(links | files)
bad = []
for i in range(0, len(titles), 50):
    d = call(['action=query', 'format=json', 'formatversion=2', 'redirects=1', 'titles=' + '|'.join(titles[i:i + 50])])
    for p in d['query']['pages']:
        if p.get('missing') and p.get('imagerepository') != 'shared' and 'known' not in p:
            bad.append(p['title'])
        elif p.get('invalid'):
            bad.append(p.get('title', '?'))
print('%d links and %d files checked' % (len(links), len(files)))
for b in bad:
    print('MISSING:', b)

if '--parse' in sys.argv:
    d = post(['action=parse', 'format=json', 'formatversion=2', 'contentmodel=wikitext', 'prop=text|limitreportdata|categories',
              'disablelimitreport=0', 'text=' + text])
    if 'error' in d:
        print('PARSE ERROR:', d['error'])
    else:
        html = d['parse']['text']
        errs = re.findall(r'class="error"[^>]*>(.{0,200})', html)
        print('script errors:', len(errs))
        for e in errs[:5]:
            print('  ', re.sub(r'<[^>]+>', '', e)[:160])
        r = {x['name']: x for x in d['parse']['limitreportdata']}
        g = lambda n: (r[n].get('0'), r[n].get('1')) if n in r else None
        print('post-expand include size:', g('limitreport-postexpandincludesize'), '| Lua time:', g('scribunto-limitreport-timeusage'))
        print('html bytes:', len(html))
        (path.with_suffix('.parsed.html')).write_text(html)
sys.exit(1 if bad else 0)
