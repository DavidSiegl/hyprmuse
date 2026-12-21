<h1 align="center">
  <img src="https://raw.githubusercontent.com/DavidSiegl/hyprmuse/main/assets/logo.svg" width="84" height="84" alt="">
  <br>
  hyprmuse
</h1>

<p align="center">
  Random quotes from musicians, literary authors, poets and public-domain books,
  for your <code>hyprlock</code> screen.
</p>

Name a subject, hyprmuse harvests them from a fitting source into a local
library, and prints a random quote on demand. Everything is stored offline, so
the lockscreen never waits on the network.

## Sources

| Source | Domain | Covers | Licence |
|---|---|---|---|
| `wikiquote` | quotations | authors, philosophers, scientists, films, TV, proverbs — editions `en`, `de`, `fr`, `es`, `it`, `pt`, `pl`, `ru`, `nl` | CC BY-SA |
| `genius` | music | lyrics of an artist's 300 most popular songs; needs an [access token](#genius-access-token) | scraped, personal use |
| `poetrydb` | poetry | ~130 classic poets, full poems | public domain |
| `gutenberg` | prose | passages from public-domain books | public domain |

How a quote is picked and fitted to the screen is in [How it works](https://github.com/DavidSiegl/hyprmuse/blob/main/docs/how-it-works.md).

## Setup

Download the Linux binary from the [latest release](https://github.com/DavidSiegl/hyprmuse/releases/latest),
which needs no Python, and check it:

```bash
curl -LO https://github.com/DavidSiegl/hyprmuse/releases/latest/download/hyprmuse-linux-x86_64
curl -LO https://github.com/DavidSiegl/hyprmuse/releases/latest/download/hyprmuse-linux-x86_64.sha256
sha256sum -c hyprmuse-linux-x86_64.sha256
install -D -m 755 hyprmuse-linux-x86_64 ~/.local/bin/hyprmuse
```

Or install the `hyprmuse` package from PyPI, which needs Python 3.14 or newer.
`uv tool install` fetches that Python if the system lacks it; pipx needs it named:

```bash
uv tool install hyprmuse    # or: pipx install --python python3.14 hyprmuse
```

## Usage

```bash
# add subjects — omit --source to search every source and pick from a list
hyprmuse add "Element of Crime" --source genius
hyprmuse add "Ingeborg Bachmann" --source wikiquote --lang de
hyprmuse add "Emily Dickinson" --source poetrydb
hyprmuse add "Frankenstein" --source gutenberg
hyprmuse add "genius:342499"            # a source:id from search, harvested as is

hyprmuse search "Nietzsche" --lang de   # look without harvesting
hyprmuse list                           # what's stored
hyprmuse update --all                   # re-harvest everything
hyprmuse remove "genius:342499"

hyprmuse quote                          # a random quote
hyprmuse quote --domain poetry --width 50
hyprmuse quote --max-lines 4 --max-chars 160  # fit a small label
hyprmuse quote --source wikiquote --note
hyprmuse quote --seed 42                # deterministic
hyprmuse quote --markup                 # styled, as Pango markup for hyprlock
```

`--lang` selects the Wikiquote language edition, `en` by default. `add` is slow, since it
downloads politely; `quote` reads only local files.

## Hyprlock integration

```ini
label {
    monitor =
    text = cmd[update:0] ~/.local/bin/hyprmuse quote --markup --width 60
    color = rgba(200, 200, 200, 1.0)
    font_size = 20
    font_family = Noto Sans
    position = 0, 80
    halign = center
    valign = center
}
```

`--markup` makes the author line smaller and dimmer; without it, hyprmuse prints plain
text. If your `hyprlock.conf` already escapes the output or wraps it in tags, for
example with `sed` or `printf`, drop that when you add `--markup`: otherwise the text
is escaped twice.

## Configuration

Optional, at `~/.config/hyprmuse/config.toml`, for example:

```toml
[quote]
width = 60          # wrap width
max_lines = 6       # most lines after wrapping

[style.quote]       # with --markup
bold = true

[style.author]
size = 80           # percent of the label's font size
opacity = 70        # percent
```

[Configuration](https://github.com/DavidSiegl/hyprmuse/blob/main/docs/configuration.md) lists every setting, including how often each
subject is quoted.

### Genius access token

The `genius` source needs an access token. Create an API client at
<https://genius.com/api-clients>, generate its access token, and put it in the
environment:

```bash
export GENIUS_ACCESS_TOKEN=...
```

or in `config.toml`:

```toml
[genius]
access_token = "..."
```

## License

MIT; see `LICENSE`. The release binary also bundles third-party software, whose notices
each release carries as `hyprmuse-third-party-licenses.txt`.
