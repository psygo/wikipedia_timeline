#!/usr/bin/env python3
"""Update the Wikipedia pages of this project from the files of the repository, within what Wikipedia allows.

    python3 tools/wiki_push.py status               which pages differ from the live wiki (read only)
    python3 tools/wiki_push.py diff PAGE            the diff the edit would make (read only)
    python3 tools/wiki_push.py check                who the login is and what it may do (needs the login)
    python3 tools/wiki_push.py talk-seen            remember that the user has read their talk page up to now (read only)
    python3 tools/wiki_push.py push PAGE [options]  edit one page (needs the login)

Rules built into `push` (they come from Wikipedia:AI agents and the bot policy, see CLAUDE.md):
  * only the pages of tools/wiki_pages.json; one page per call; never an article, a talk page or a page of someone else;
  * a page in the user's own space (User:<name>/...) may be pushed as it is; any other page needs --approved, which
    is passed only after the user has seen THIS diff and said yes in the same session;
  * the live page must be the one this tool last wrote (a human may have edited it): otherwise the push stops and
    shows the diff; --accept-live says the user has seen the live text and wants it overwritten;
  * new messages on the user's talk page stop every push until the user has read them (--ack-talk);
  * the edit summary always ends with ([[WP:ASSISTED|AI assisted edit]]); one edit every 10 seconds at most.

The login is a bot password (Special:BotPasswords), kept in the macOS Keychain, never in the repository or on the
command line:  security add-generic-password -s timeline-wiki-en -a 'Name@botname' -w   (it asks for the password).
Or the environment variables WIKI_BOT_USER and WIKI_BOT_PASSWORD. The password is never printed.
Only the host of the chosen site of the manifest (en.wikipedia.org, or en.wiktionary.org with --wiki wiktionary) is contacted; every request has a 40 s limit.
"""
import argparse, difflib, hashlib, http.cookiejar, json, os, pathlib, subprocess, sys, time, urllib.error, urllib.parse, urllib.request

root = pathlib.Path(__file__).resolve().parent.parent
MANIFEST = json.loads((root / 'tools' / 'wiki_pages.json').read_text())
USER = MANIFEST['user']
# --wiki en (default) or wiktionary, before the command: which site of the manifest this run works on
WIKI = 'en'
if len(sys.argv) > 2 and sys.argv[1] == '--wiki':
    WIKI = sys.argv[2]; del sys.argv[1:3]
if WIKI not in MANIFEST['sites']:
    raise SystemExit('unknown wiki %r: one of %s' % (WIKI, ', '.join(MANIFEST['sites'])))
SITE = MANIFEST['sites'][WIKI]
PAGES = SITE['pages']
API = 'https://%s/w/api.php' % SITE['host']
UA = 'timeline-draft/1.0'
STATE = root / 'tools' / '.cache' / 'wiki_state.json'
SUFFIX = ' ([[WP:ASSISTED|AI assisted edit]])' if WIKI == 'en' else ' ([[w:WP:ASSISTED|AI assisted edit]])'
PAUSE = 10
SUF = '' if WIKI == 'en' else '-' + WIKI      # the talk-page state of each site is kept apart (the old key stays 'talk')

jar = http.cookiejar.CookieJar()
opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(jar))
opener.addheaders = [('User-Agent', UA)]


def api(params, post=False):
    params = dict(params, format='json', formatversion='2', maxlag='5')
    data = urllib.parse.urlencode(params).encode()
    for attempt in range(5):
        try:
            if post:
                r = opener.open(urllib.request.Request(API, data=data), timeout=40)
            else:
                r = opener.open(API + '?' + data.decode(), timeout=40)
            out = json.loads(r.read().decode())
        except urllib.error.HTTPError as e:
            if e.code == 429:
                time.sleep(int(e.headers.get('Retry-After', '40')) + 2); continue
            raise SystemExit('HTTP %d from the wiki' % e.code)
        except (urllib.error.URLError, ValueError) as e:
            time.sleep(5); continue
        if out.get('error', {}).get('code') == 'maxlag':
            time.sleep(10); continue
        return out
    raise SystemExit('the wiki did not answer')


def state():
    return json.loads(STATE.read_text()) if STATE.exists() else {}


def save(st):
    STATE.parent.mkdir(parents=True, exist_ok=True)
    STATE.write_text(json.dumps(st, indent=1, sort_keys=True))


sha = lambda s: hashlib.sha256(s.encode()).hexdigest()


def live(page):
    d = api({'action': 'query', 'prop': 'revisions', 'rvprop': 'content|ids|timestamp|user', 'rvslots': 'main', 'titles': page})
    p = d['query']['pages'][0]
    if p.get('missing'):
        return None, None, None
    rv = p['revisions'][0]
    return rv['slots']['main']['content'], rv['revid'], rv.get('user')


def entry(page):
    for e in PAGES:
        if e['page'] == page:
            return e
    raise SystemExit('%r is not in tools/wiki_pages.json: only those pages may be edited' % page)


def local(e):
    return (root / e['file']).read_text().rstrip('\n') + '\n'


def own_space(page):
    return page == 'User:' + USER or page.startswith('User:%s/' % USER)


def show_diff(a, b, name):
    d = list(difflib.unified_diff((a or '').splitlines(), b.splitlines(), 'live ' + name, 'repo ' + name, lineterm='', n=2))
    print('\n'.join(d[:400]) if d else '(no difference)')
    if len(d) > 400:
        print('... %d more diff lines' % (len(d) - 400))
    return bool(d)


def talk_state():
    """The newest revision of the user's talk page: (revid, user, comment)."""
    d = api({'action': 'query', 'prop': 'revisions', 'rvprop': 'ids|user|comment|timestamp', 'titles': 'User talk:' + USER})
    p = d['query']['pages'][0]
    if p.get('missing'):
        return None
    rv = p['revisions'][0]
    return {'revid': rv['revid'], 'user': rv.get('user'), 'comment': rv.get('comment'), 'timestamp': rv['timestamp']}


def login():
    cred = None
    if os.environ.get('WIKI_BOT_USER') and os.environ.get('WIKI_BOT_PASSWORD'):
        cred = (os.environ['WIKI_BOT_USER'], os.environ['WIKI_BOT_PASSWORD'])
    else:
        svc = 'timeline-wiki-' + (os.environ.get('WIKI_LOGIN_FROM') or WIKI)   # WIKI_LOGIN_FROM=en: reuse that site's Keychain item
        if WIKI != 'en' and not subprocess.run(['security', 'find-generic-password', '-s', svc], capture_output=True).returncode == 0:
            svc = 'timeline-' + WIKI        # the item may also be named timeline-wiktionary
        who = subprocess.run(['security', 'find-generic-password', '-s', svc], capture_output=True, text=True).stdout
        name = next((l.split('"')[3] for l in who.splitlines() if '"acct"' in l), None)
        pw = subprocess.run(['security', 'find-generic-password', '-s', svc, '-w'], capture_output=True, text=True).stdout.strip()
        if name and pw:
            cred = (name, pw)
    if not cred:
        raise SystemExit('no login: store a bot password in the Keychain (see the top of this file)')
    tok = api({'action': 'query', 'meta': 'tokens', 'type': 'login'})['query']['tokens']['logintoken']
    r = api({'action': 'login', 'lgname': cred[0], 'lgpassword': cred[1], 'lgtoken': tok}, post=True)
    if r.get('login', {}).get('result') != 'Success':
        raise SystemExit('login failed: %s' % r.get('login', {}).get('reason', r.get('error', {}).get('info', 'unknown')))
    return cred[0]


def cmd_status(a):
    st = state().get(WIKI, {})
    for e in PAGES:
        text, rev, by = live(e['page'])
        mine = local(e)
        known = st.get(e['page'], {}).get('sha')
        if text is None:
            tag = 'missing on the wiki'
        elif text.rstrip('\n') + '\n' == mine:
            tag = 'same'
        elif known and sha(text.rstrip('\n') + '\n') != known:
            tag = 'DIFFERENT, and the live page was edited by someone since the last push (last: %s)' % by
        elif known:
            tag = 'differs: the repository is newer'
        else:
            tag = 'differs (never pushed from here)'
        print('%-48s %s' % (e['page'], tag))
        time.sleep(0.3)


def cmd_diff(a):
    e = entry(a.page)
    text, rev, by = live(e['page'])
    show_diff(text, local(e), e['page'])


def cmd_talk_seen(a):
    t = talk_state()
    st = state()
    st['talk' + SUF] = {'revid': t['revid'] if t else None}
    save(st)
    print('talk page marked as read at revision %s' % (t['revid'] if t else '-'))


def cmd_check(a):
    name = login()
    u = api({'action': 'query', 'meta': 'userinfo', 'uiprop': 'rights|groups|blockinfo'})['query']['userinfo']
    print('logged in as %s; groups: %s; blocked: %s' % (u['name'], ', '.join(u.get('groups', [])), 'yes' if 'blockid' in u else 'no'))
    print('can edit: %s' % ('edit' in u.get('rights', [])))


def cmd_push(a):
    e = entry(a.page)
    page = e['page']
    new = local(e)
    text, rev, by = live(page)
    if text is not None and text.rstrip('\n') + '\n' == new:
        print('%s is already up to date' % page); return
    # 1. who may be edited without a fresh yes
    if not own_space(page) and not a.approved:
        print('%s is outside your own space: show the diff to the user and push only after they approve it (--approved).' % page)
        show_diff(text, new, page); raise SystemExit(2)
    # 2. messages first
    st = state()
    seen = st.get('talk' + SUF, {}).get('revid')
    t = talk_state()
    if t and t['revid'] != seen and not a.ack_talk:
        print('User talk:%s changed since the last check (latest edit by %s, %s: %s).' % (USER, t['user'], t['timestamp'], t['comment']))
        print('Read it with the user; if it concerns these edits, stop. Then use --ack-talk.'); raise SystemExit(3)
    # 3. someone else's edits on the live page
    known = st.get(WIKI, {}).get(page, {}).get('sha')
    if text is not None and not a.accept_live and (not known or sha(text.rstrip('\n') + '\n') != known):
        print('The live page is not the text this tool last wrote (%s). Here is what the push would change;' % ('never pushed from here' if not known else 'edited by %s' % by))
        print('show it to the user and use --accept-live only if they want the live text overwritten.')
        show_diff(text, new, page); raise SystemExit(4)
    if not a.summary:
        raise SystemExit('give --summary "what changed"')
    name = login()
    tok = api({'action': 'query', 'meta': 'tokens'})['query']['tokens']['csrftoken']
    params = {'action': 'edit', 'title': page, 'text': new, 'summary': a.summary.rstrip() + SUFFIX, 'token': tok, 'assert': 'user'}
    if not a.create:
        params['nocreate'] = '1'
    if rev:
        params['baserevid'] = rev
    r = api(params, post=True)
    if r.get('edit', {}).get('result') != 'Success':
        raise SystemExit('the edit failed: %s' % json.dumps(r.get('error') or r.get('edit'))[:300])
    ed = r['edit']
    st = state()
    st.setdefault(WIKI, {})[page] = {'sha': sha(new), 'revid': ed.get('newrevid')}
    if t:
        st['talk' + SUF] = {'revid': t['revid']}
    save(st)
    print('edited %s as %s: https://%s/w/index.php?diff=%s' % (page, name, SITE['host'], ed.get('newrevid', 'prev')))
    time.sleep(PAUSE)


ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
sub = ap.add_subparsers(dest='cmd', required=True)
sub.add_parser('status').set_defaults(f=cmd_status)
sub.add_parser('check').set_defaults(f=cmd_check)
sub.add_parser('talk-seen').set_defaults(f=cmd_talk_seen)
d = sub.add_parser('diff'); d.add_argument('page'); d.set_defaults(f=cmd_diff)
pp = sub.add_parser('push'); pp.add_argument('page')
pp.add_argument('--summary'); pp.add_argument('--approved', action='store_true'); pp.add_argument('--accept-live', action='store_true')
pp.add_argument('--ack-talk', action='store_true'); pp.add_argument('--create', action='store_true'); pp.set_defaults(f=cmd_push)
args = ap.parse_args()
args.f(args)
