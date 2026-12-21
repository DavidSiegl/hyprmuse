# Configuration

hyprmuse reads `~/.config/hyprmuse/config.toml`. The file and every setting in it are
optional.

A setting of the wrong type or out of range, such as `width = "wide"` or `lines = 0`,
keeps its default, and `hyprmuse quote` names it on stderr; the lockscreen still gets its
quote.

## Quotes

```toml
[quote]
lines = 3           # lines taken from lyrics and poems
width = 60          # wrap width, 0 disables wrapping
max_lines = 6       # most lines after wrapping, 0 disables
max_chars = 0       # most characters after wrapping, 0 disables
min_line_chars = 2  # skip lines shorter than this ("-", "I") when slicing
weighting = "subject"  # "subject" = every subject equally likely
                       # "quote"   = every quote equally likely
avoid_repeats = 20  # don't repeat within the last N quotes
```

`weighting = "subject"` is the default so a 162-song band does not drown out an author
with nine quotes.

`--lines`, `--width`, `--max-lines` and `--max-chars` override their settings for one call.

## Subjects

Settings for one subject, keyed as `hyprmuse list` shows it:

```toml
[subjects."genius:342499"]
weight = 2.0        # quoted twice as often; default 1.0
enabled = true      # false leaves it out of quotes
```

## Styles

How `hyprmuse quote --markup` shows the quote, and the author line with its note. They
change nothing without `--markup`.

```toml
[style.quote]
bold = true
color = "#e0e0e0"

[style.author]
italic = true
```

Both tables take the same five settings, and one you leave out keeps its default:

| Setting | Takes | Default, quote | Default, author line |
|---|---|---|---|
| `bold` | true or false | false | false |
| `italic` | true or false | false | false |
| `color` | `"#rrggbb"` | the label's color | the label's color |
| `size` | percent of the label's font size, 10 to 500 | 100 | 80 |
| `opacity` | percent, 1 to 100 | 100 | 70 |

## Genius access token

Genius finds artists and lists their songs through its
[official API](https://docs.genius.com), which needs an access token. Without one,
`genius` reports itself unavailable, and `add` or `update` from it fails. Versions before
2.0.0 needed none.

Create an API client at <https://genius.com/api-clients> and generate its access token.
hyprmuse reads it from the environment variable `GENIUS_ACCESS_TOKEN`, which keeps the
secret out of a dotfiles repository, or from `config.toml`:

```toml
[genius]
access_token = "..."
```

The environment variable wins when both are set. The lyrics themselves are still read from
each song's page on genius.com.
