# TODO

## Planned features

- **Each release attaches a PKGBUILD for that version.** AUR registration is closed
  (2026-12-21, issue #18), so Arch users have no package pacman
  tracks. The committed `packaging/aur/PKGBUILD` is at 0.3.1 while 2.0.0 is released,
  since only the paused hyprmuse-aur job moves it. `scripts/package` would write one for
  the version it builds, and the README's Setup would say to download it and run
  `makepkg -si`. `packaging/aur/update.sh` reads a published release today, so it needs a
  way to take the files just built. Not yet tried: an install from such a PKGBUILD.
- **`hyprmuse --version`.** Someone who installed the binary by hand cannot tell which
  release it is. The binary lacks the package's metadata
  (`hyprmuse/sources/base.py`, `hyprmuse_user_agent`), so `packaging/build-binary.sh` has
  to bundle it; the binary's User-Agent then names its version too.
- **Wikiquote pages whose title matches come first in search.** `Wikiquote.search` keeps
  the full-text search's order, so on 2026-12-21 "Radiohead" listed "Matt Smith (actor)"
  second and "Thom Yorke" seventh. Order title matches first and keep the rest, as
  `genius._by_name_match` does for artists.
- **A short notice when Genius has no token.** `cli._gather` prints the whole
  `genius._token_help` on every search over all sources. Say in a few words that Genius is
  off and that `--source genius` explains how to turn it on.

## Open issues

- **Wikiquote verse loses its line breaks.** `wikiquote.strip_markup` deletes `<br>` like
  any other tag, so lines run together and words stick: a Bob Dylan quote is stored as
  "it will bemisinterpreted. it will not change.it will follow you". On 2026-12-21 the en
  pages had `<br>` in 88 of 128 bullets for Emily Dickinson, 106 of 216 for William Blake
  and 120 of 485 for Bob Dylan. Closed by storing each line as its own entry of
  `Item.lines`, with `{{pb}}` as a stanza break; stored libraries need
  `hyprmuse update --all` afterwards, which the release has to say.
- **Two auto-merge runs at the same moment can still merge two raises to one version.**
  `automerge.yml` merges only a head that holds all of main (review 26, F1), but two runs
  can both check that before either merges; the second merge then ships unreleased. The
  workflow relies on the `ci-cd` ruleset to refuse the second, and here that does not
  require a branch to be up to date yet. Closed by agent-estate's `init/github-rules.py`,
  run by the owner, as the agents' token may not change a ruleset.
- **A draft whose check has passed does not merge when it is marked ready.** `automerge.yml`
  (rendered from agent-estate v0.5.0) runs on a `status` event alone and holds drafts, and
  marking a draft ready posts no status. `docs/agents/README.md` ("Quality gate") sends
  every pull request that way and does not say so (review 34, F1): one with nothing left to
  push stays open until the held run of the Auto-merge workflow is rerun, or its next push.
  Closed in agent-estate's template, whose `TODO.md` lists it, and a `copier update`.
- **A URL in a commit subject is a broken link in the release notes.** `notes_since` in
  `scripts/release` (rendered from agent-estate v0.5.0) puts a backslash before `.`, `_`,
  `-`, `#` and `&` inside URLs too, and GitHub's autolinker keeps them in the address:
  `https://example.com/a_b` links to a host that does not exist (review 34, F2). No subject
  held a URL as of 2026-12-26. Closed by leaving URLs unescaped in agent-estate's template
  (its `.scratch/template-ci/issues/03`), and a `copier update`.
- **`quote`'s `--lines`, `--width`, `--max-lines` and `--max-chars` skip `config.LEAST`.**
  `cmd_quote` copies them into `cfg` after `load_config` has checked the file, so
  `--lines 0` finds no quote even in a full library and a negative width reaches the
  wrapper. argparse could check them against `config.LEAST`. Found in review 16.
- **Neither `publish.sh` has a committed test.** Review 08, F6: "the bare-repository
  acceptance is not committed or run anywhere"; a wrong branch choice (review 08, F1)
  went unnoticed for that reason. `packaging/aur/publish.sh` was checked by hand against a
  local bare repository standing in for the AUR; `packaging/pypi/publish.sh` against
  GitHub's real v0.3.1 and a local pypiserver index: an upload, a rerun that stops before
  building, an index missing one file, and a tag whose commit is not on main. A committed
  test has to run offline, so it needs stand-ins for GitHub's `releases/latest` redirect,
  the origin remote and the asset downloads that `update.sh` makes. Closed by tests, run
  by `scripts/gate`, that drive each `publish.sh` against those stand-ins and a bare
  repository or local index.
- **The AUR and PyPI publish jobs repeat each other.** `packaging/pypi/` copies
  `packaging/aur/`'s pattern: the latest-release lookup in each `publish.sh`, and each
  Jenkinsfile's trusted-node setup, triggers and options. Kept apart so each channel's job
  is set up and fails on its own. Closed by a shared lookup under `packaging/`, or by one
  job with a stage per channel, if a third channel comes.
- **An agent's pull request can reach the PyPI token and the AUR key.** Auto-merge merges
  a pull request whatever files it changes (owner, 2026-11-05: "do the same ruling like in
  octoflow ai"), and the hyprmuse-pypi and hyprmuse-aur jobs run `packaging/pypi/` and
  `packaging/aur/` from main on the trusted node with those secrets. So an agent's pull
  request that edits them runs with the secrets once it merges. octoflow-ai has no such
  jobs. Accepted by the owner on 2026-11-05 (review 22, F1). Closed by auto-merge holding
  pull requests that change those two directories, or by the jobs reading their scripts
  from a ref only a human can move.
- **The agents' GitHub token can create releases and attach files to them.** Review 09,
  F1: "anyone who can create a release can publish". `packaging/pypi/publish.sh` no
  longer trusts release files: it builds the tag itself after checking that the tag is on
  main. Still exposed: the binary that the README's Setup downloads from
  `releases/latest`, and `packaging/aur/publish.sh`, which packages that binary and checks
  it only against the `.sha256` beside it, in the same release. An agent could replace
  both, or make its own release latest. Closed by giving the Release stage a token of its
  own that agents never hold, and taking release write access from the agents' token; or
  by having the trusted node check each asset against a hash that a reviewed commit
  records.
- **The binary bundles setuptools, which hyprmuse never imports.** PyInstaller's
  analysis of `packaging/build-binary.sh`'s build pulls in setuptools with its vendored
  packages, `packaging` and `tomli`, reached only from PyInstaller's own
  `pyi_rth_setuptools` runtime hook (the build's `xref-*.html`). They add size and a
  dozen license notices to `hyprmuse-third-party-licenses.txt`. Closed by finding what
  draws setuptools into the analysis and excluding it, then checking the binary still
  passes its smoke test.
- **A Polish "see also" sub-bullet can become a quote's source.** pl.wikiquote puts
  `** Źródło: …` and `** Zobacz też: …` under a quote; when a quote has no `Źródło`,
  `wikiquote._read_bullet` takes the first sub-bullet, so `--note` shows "Zobacz też:
  …". Closed by skipping sub-bullets that only link related pages.
- **Combined bibliography headings count as the subject's own words.** The bibliography
  words in `wikiquote._NOT_THEIR_WORDS` ("notes", "références", "ссылки"…) must be the
  whole heading, since they also open titles of the subject's works ("Notes on
  Nursing"). So "Notes et références" (153 fr pages on 2026-11-05), "Notes and
  references", "Notas y referencias", "Ссылки и примечания", "Note e riferimenti" and
  "Anmerkungen und Einzelnachweise" are read. On the six live pages checked those
  sections hold only the footnote list, so nothing is stored; a page that puts bullets
  there would store them as quotes. Review 19, round 2. Closed by also matching, as a
  whole heading, two bibliography words joined by the word for "and" of each edition
  `_NOT_THEIR_WORDS` covers (en, de, fr, es, it, pt, pl, ru, nl).
- **A title ending in a suffix takes the suffix as the surname.** `wikiquote._names_subject`
  takes the title's last word outside parentheses, so for "Martin Luther King Jr." a
  heading "About King" is not recognised as about the subject, and its quotes are
  stored as the subject's own. en heads such sections "Quotes about …", which
  `_NOT_THEIR_WORDS` skips anyway. Review 19, round 2. Closed by dropping a trailing
  "Jr." or "Sr." before taking the last word. Roman numerals are not dropped: "Malcolm
  X" and "Henry VIII" would then match on a first name, which `_names_subject` rules out.
- **Narration after a sentence-ending quote becomes its source.**
  `wikiquote._split_quote_and_note` treats any text after a closing mark as the source
  when the quote ends in `.`, `!`, `?` or `…`, so `"Why would anyone do that?" he asked,
  and left.` stores "he asked, and left." as the note. The `.` case is partly by design:
  `"A sentence." Source` must keep its source. Review 19, round 2. Closed by telling
  narration ("he asked", "she said") apart from a source while keeping that case.
- **Names without a hash are moved only when their subject is next saved or removed.**
  Review 18, F4: "compatibility is attached to `save` and `remove` rather than done once",
  so `library._unhashed_file` stays in both paths, and any new write or delete path must
  remember it. Kept because a migration on load would make `hyprmuse quote`, which only
  reads, write to the library. Closed by a one-off migration that `add`, `update` and
  `remove` run before touching the store, after which `_unhashed_file` serves only it.
- **Genius lyrics pages still go to genius.com, behind the Cloudflare block.** Search and
  song lists moved to the official API (`hyprmuse/sources/genius.py`, `_api`), which
  serves no lyrics, so `Genius._lyrics` still scrapes each song's page on genius.com as
  Chrome 120. Cloudflare answered every hyprmuse request there with HTTP 403 after the
  runaway harvest of 2026-11-05 (#43); if it still does, a harvest fails at the first
  song. Out of scope for the official-API ticket by its own terms. Closed by finding what
  Cloudflare keys the block on (address, User-Agent, TLS fingerprint) and either waiting
  it out or changing how lyrics requests look, then harvesting one artist end to end.
  Review 33, F8: the API requests share that `Client` and so also "send the spoofed
  browser User-Agent"; `hyprmuse_user_agent()` would suit them, if api.genius.com cares.
- **The official Genius API was never called with a token.** Review 33, F2: `PER_PAGE =
  50` (`hyprmuse/sources/genius.py`) comes from lyricsgenius's docs; "if the API turns
  `per_page=50` down, every Genius search and harvest in 2.0.0 fails". The ticket's manual
  check, `hyprmuse search Protomartyr --source genius` listing `genius:259534`, was not run
  either. Closed by running that with a real token and fixing `PER_PAGE` if it is refused.
- **Genius search may offer `add -y` an artist unrelated to the query.** Review 33, F4:
  when the wanted artist is not among the 50 song hits, "`-y` harvests whichever unrelated
  artist has the most hits"; F5: "contains" matches substrings, so "Eve" ranks "Steve
  Lacy" with the near matches. Both follow the ticket's ordering in `_by_name_match`.
  Closed by matching whole words and leaving `-y`'s pick to names that match at all.
- **Genius reads config.toml on every API request.** Review 33, F6: `Genius._api` calls
  `config.genius_token()` up to seven times a harvest, repeating a bad `access_token`'s
  warning each time, and a source module reads user configuration on its request path.
  Closed by resolving the token once where the source is built or called.
- **The gate's default base is main's tip, not the branch point.** Review 32, F1: CI judges a
  pull request from `git merge-base HEAD refs/remotes/origin/<target>`, but a bare
  `scripts/gate` diffs against `refs/heads/main` itself, so once main has moved on it judges
  main's newer commits as reverse edits and can disagree with CI. Also from review 32: the
  Jenkinsfile's `refs/tags/$released` borrows a reason that does not apply to tags (F2), and
  the default is stated in both `docs/agents/README.md` and the gate's header (F3). All
  agent-estate template text; closed there (a merge-base default), then taken by an update.
