# Working in this repository

TimelineRail for Wikipedia: Lua modules (`lua/`), templates and styles (`template/`), a prototype and
userscripts, and Python converters (`tools/`) that write article drafts into `drafts/`. `README.md` lists
every wiki page and the file to paste into it; `lua/README.md` has the step by step.

## Conventions

- Commit messages end with `Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>`.
- Push whenever you commit.
- README tables are HTML (`<table>`), because formatters break Markdown tables. Copy an existing `<tr>` to add a row.
- Run the Lua tests with `luajit lua/test/test.lua` before committing changes to `lua/`.
- Every push triggers the GitHub Pages deploy (`.github/workflows/pages.yml`). After each push, check it:
  `gh run list --limit 1` (wait with `gh run watch`). If it failed, read `gh run view <id> --log-failed`: a
  transient GitHub error (HTTP 5xx, or "Fetching artifact metadata failed", from `deploy-pages`) gets a fresh run with
  `gh workflow run pages.yml` (not `gh run rerun`: a re-run of the same run keeps the first attempt's `github-pages`
  artifact and fails again); anything else is fixed in a new commit. Do not report a task as done while the latest run is red, and say so if it stays red.
- Whenever you tell me which files to update on Wikipedia, give a table: one row per page, with a link to the
  file in this repo to paste from and a link to the wiki page's edit form (and what changed in it).
- Drafts in `drafts/` are generated: change the converter in `tools/` and regenerate, do not edit them by hand.

## Updating Wikipedia (Claude does it, within the rules)

The user has asked Claude to update the wiki pages from the repository. Tool: `python3 tools/wiki_push.py` (read its
docstring); the pages it may touch are listed in `tools/wiki_pages.json` and nothing else. `--wiki wiktionary` (before the command) works on en.wiktionary.org, with the same rules; its own login is the Keychain item `timeline-wiktionary` (bot `Fanaro009@timeline-wiktionary`; `timeline-wiki-wiktionary` also works). Creating a new page there is answered with an hCaptcha (2026-12-12): do not work around it, the user creates new pages in the browser.

**Not a bot, and it should not become one.** [Wikipedia:AI agents and the bot policy](https://en.wikipedia.org/wiki/Wikipedia:AI_agents_and_the_bot_policy)
says an autonomous AI agent is always a bot, and that a request for approval (BRFA) for one "will almost certainly be
denied" (as of March 2026). Do not file one. The two routes that fit are: (1) Claude shows the draft of each specific
edit (the diff, not a summary), the user approves it after really looking, and then Claude posts it (semi-automated
editing); (3) edits only in the user's own space (`User:Fanaro009/...`). Edits go out under the user's account with a bot
password (Special:BotPasswords, limited to the pages of the manifest), and every summary ends with
`([[WP:ASSISTED|AI assisted edit]])` (the tool adds it).

**One-time setup (the user does it; never ask for the password in the chat):** create the bot password at
https://en.wikipedia.org/wiki/Special:BotPasswords (basic rights and "edit existing pages", restricted to the manifest's
pages), then in a terminal: `security add-generic-password -s timeline-wiki-en -a 'Fanaro009@<botname>' -w` (it asks for the
password). Check with `python3 tools/wiki_push.py check`. Without a login, say so; do not use a browser session, cookies
or any other way in.

**For every update**
1. `python3 tools/wiki_push.py status`, then `diff PAGE` for each page that should change.
2. Pages in the user's own space (`User:Fanaro009/...`, the scripts and the drafts): `push PAGE --summary "..."`.
3. Any other page (`Module:...`, `Template:...`): show the user the diff and wait for a yes to that page. A yes does not
   carry over to another page, to a later time, or to a revised diff: if they ask for changes, show the new diff again.
   Then `push PAGE --summary "..." --approved`. If the user seems to approve without looking, say so.
4. The tool stops on its own when (a) the user's talk page changed (read it with the user, then `talk-seen` or
   `--ack-talk`; stop if it challenges these edits), (b) the live page is not the text the tool last wrote, because a human
   edited it (show the diff; `--accept-live` only if the user has seen the live text and wants it replaced).
5. After pushing, give the user the table (page, file, what changed, link to the diff the tool prints).
6. If an edit is reverted or questioned, do not repeat it or make similar ones until the user has talked it through.

**Never:** edit articles (main namespace), talk pages, other people's pages, `MediaWiki:` pages (the gadget needs an
interface administrator) or the Portuguese wiki (no login for it yet); reply to anyone on a wiki, file a BRFA, an unblock
request or a Phabricator ticket (draft the text, the user posts it); put a password or token in the repository, a command
line, a log or the chat; use `--approved` or `--accept-live` without the user's yes for that page in this session; make
more than one edit every 10 seconds.

**Text for readers.** [WP:NOLLM](https://en.wikipedia.org/wiki/Wikipedia:Writing_articles_with_large_language_models)
(March 2026) bars LLM-generated or rewritten article text. The user told another editor on their talk page
(23 November 2026) that Claude was used for "transcribing and formatting" and not for generating content. A timeline
whose events are rewritten from a source (as `drafts/User_Fanaro009_Timeline_of_tennis__lua.wikitext` is) goes beyond that:
keep such pages in the user's space, say so when handing them over, and do not move them into the main namespace.

## Audit every 20 commits

Every 20 commits, run a security and efficiency audit. The last audit is recorded by the git tag
`audit-last` (it does not exist yet: before the first audit, count from the first commit).

**When to run it.** At the start of a session, and before committing, check:

```sh
git rev-list --count audit-last..HEAD   # if the tag is missing: git rev-list --count HEAD
```

If the number is 20 or more, do the audit before anything else (or right after the current change is
committed), then move the tag: `git tag -f audit-last && git push -f origin audit-last`.

**What to check**

*Security*
- Lua modules: every value interpolated into HTML is escaped (`esc`, `anchor`); no user-supplied
  attribute or URL reaches the output unescaped; no `mw.html` or `#tag` use that allows script, `style`
  injection or event attributes; nothing built from `frame.args` goes into `href`/`src` unchecked.
- Userscripts and the prototype/shim/React/web-component code: no `innerHTML` with unsanitised
  input, no `eval`, no inline handlers, safe use of `mw.*` APIs, no tokens or credentials committed.
- CSS: only what TemplateStyles allows; no `url()` to external hosts.
- Python tools: network calls only to the wiki APIs, timeouts set, nothing written outside the
  repo, no shell built from fetched text, cached files in `tools/.cache/` ignored by git.
- Dependencies (`react/`, `web-component/`): `npm audit` for known vulnerabilities; GitHub Actions
  workflows with minimal permissions and pinned actions; no secrets in the repository or the history.

*Efficiency*
- Wikipedia limits: post-expand include size (2,097,152 bytes) and Lua time of each draft, checked
  with the parse API (`prop=limitreportdata`); any draft above 70 percent of a limit is reported.
- Lua modules: no repeated work per event (string concatenation in loops, repeated pattern scans,
  rebuilding tables); expensive parser calls (`frame:preprocess`, `mw.title`, `#ifexist`) counted.
- Generated HTML and CSS: size per event, unused rules, selectors that are slow or fragile.
- Converters: repeated fetches that the cache should serve, quadratic loops over events.

**Output.** Write the findings to `docs/audits/YYYY-MM-DD.md` (severity, file and line, what to do),
fix the clear and safe ones in the same session in separate commits, list the rest for the user, and
never apply a risky fix without asking. Then move the tag.
