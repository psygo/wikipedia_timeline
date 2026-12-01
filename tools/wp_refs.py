"""Footnotes of an English Wikipedia article, for the converters that rewrite its events as a timeline.

    refs = ArticleRefs('History of tennis', prefix='tn')
    refs.after('Most historians believe that tennis originated')   # the footnotes of that sentence
    refs.dedupe(text)                                               # name repeated footnotes once

The article is fetched with curl (60 s limit) from en.wikipedia.org only. Footnotes of the article that are
short citations ({{sfn}}) need the article's own Sources section, so they are skipped here: only articles whose
footnotes are written out in full (<ref>...</ref>) work.
"""
import re, subprocess, urllib.parse

REF_ANY = re.compile(r'<ref(?:\s[^>]*)?/>|<ref(?:\s[^>]*)?>.*?</ref>', re.S)


class ArticleRefs:
    def __init__(self, title, prefix='r'):
        url = 'https://en.wikipedia.org/w/index.php?action=raw&title=' + urllib.parse.quote(title.replace(' ', '_'))
        self.text = subprocess.run(['curl', '-sL', '--max-time', '60', '-A', 'timeline-draft/1.0', url],
                                   capture_output=True, text=True).stdout
        if len(self.text) < 1000:
            raise SystemExit('Could not fetch ' + title)
        self.prefix = prefix
        self.full = {}       # name -> full definition
        for m in REF_ANY.finditer(self.text):
            nm = re.match(r'<ref\s+name\s*=\s*"?([^">/\s]+)"?\s*>', m.group(0))
            if nm:
                self.full[nm.group(1)] = m.group(0)
        self.missing = []

    def after(self, phrase, limit=3):
        """The footnotes of the sentence that holds `phrase` (those between the phrase and the end of the
        sentence, and those stuck to its full stop); else those of the next sentence."""
        hog = self.text
        i = hog.find(phrase)
        if i < 0:
            self.missing.append('NO PHRASE: ' + phrase)
            return ''
        seg = hog[i:i + 1500]
        masked = REF_ANY.sub(lambda m: '\x01' * len(m.group(0)), seg)
        for _ in range(4):                       # nested templates, innermost first
            masked = re.sub(r'\{\{[^{}]*\}\}', lambda m: '\x01' * len(m.group(0)), masked)
        masked = re.sub(r'\[\[[^\]]*\]\]', lambda m: '\x01' * len(m.group(0)), masked)
        ends = [m.end() for m in re.finditer(r'[.!?]["”]?(?=\s|\x01|$)', masked)][:3]
        found = []
        for end in ends or [len(seg)]:
            while True:
                t = REF_ANY.match(seg, end)
                if not t:
                    break
                end = t.end()
            found = [r.group(0) for r in REF_ANY.finditer(seg[:end])]
            if found:
                break
        if not found:
            self.missing.append('NO REF: ' + phrase)
        out = []
        for r in found[:limit]:
            nm = re.match(r'<ref\s+name\s*=\s*"?([^">/\s]+)"?\s*/>', r)
            out.append(self.full.get(nm.group(1), r) if nm else r)    # a reuse: bring the definition
        return ''.join(out)

    def dedupe(self, text):
        """The same footnote, wherever it repeats, is defined once: unnamed ones get a name, later uses are
        <ref name="..." />."""
        seen, by_body, k = set(), {}, [0]

        def one(m):
            tag = m.group(0)
            nm = re.match(r'<ref\s+name\s*=\s*"?([^">/\s]+)"?\s*(/?)>', tag)
            if nm and nm.group(2):
                return tag
            body = re.sub(r'^<ref[^>]*>|</ref>$', '', tag)
            name = nm.group(1) if nm else by_body.get(body)
            if not name:
                k[0] += 1
                name = by_body[body] = '%s%d' % (self.prefix, k[0])
            by_body.setdefault(body, name)
            if name in seen:
                return '<ref name="%s" />' % name
            seen.add(name)
            return '<ref name="%s">%s</ref>' % (name, body)
        return re.sub(r'<ref(?:\s[^>]*)?/>|<ref(?:\s[^>]*)?>.*?</ref>', one, text, flags=re.S)
