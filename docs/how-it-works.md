# How it works

## Picking a quote

Sources fall into two kinds. **Sliceable** items (lyrics, poems) are quoted as a random
window of consecutive lines taken from within one stanza, so a slice never runs from a
verse into its chorus. **Atomic** items (a Wikiquote quotation, a prose passage) are quoted
whole and word-wrapped.

Every pick is checked against the box it has to fit (`width`, `max_lines` and `max_chars` in
[Configuration](configuration.md)). A window that overflows is shortened a line at a time,
and an item that cannot fit at all is skipped in favour of another. Only when nothing in the
library fits does the output get cut off.

Libraries harvested before stanza breaks were stored still work, but slice as one long
stanza. Run `hyprmuse update --all` once to pick the breaks up.

## Harvesting

Harvesting is throttled and cached, so `add` and `update` are the slow steps.

hyprmuse knows how the Wikiquote editions `en`, `de`, `fr`, `es`, `it`, `pt`, `pl`, `ru` and
`nl` lay out their pages, so it keeps only the subject's own words and leaves out quotes
about them or wrongly attributed to them. `--lang` accepts other editions too, but those may
mix such quotes in.

## Storage

```text
~/.local/share/hyprmuse/subjects/*.json   one file per subject
~/.local/share/hyprmuse/recent.json       recently shown, for repeat avoidance
~/.config/hyprmuse/config.toml            optional settings
```

Harvested text lives outside the repository, so scraped content stays out of git. A subject
file that cannot be read is skipped, and `hyprmuse quote` names it on stderr.

## Running from a checkout

Run `uv sync`, then `uv run hyprmuse` in place of `hyprmuse`. In `hyprlock.conf`, the command
is `/path/to/hyprmuse/.venv/bin/hyprmuse`. `quote.py` is kept as a compatibility shim, so an
existing config pointing at `/path/to/hyprmuse/quote.py` keeps working.
