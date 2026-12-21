"""Config loading and its fallbacks."""

from dataclasses import replace

import pytest

from hyprmuse import config


def test_defaults_when_no_file():
    cfg = config.load_config()
    assert cfg["lines"] == config.DEFAULTS["lines"]
    assert cfg["weighting"] == "subject"
    assert cfg["subjects"] == {}


def _write(text):
    config.CONFIG_DIR.mkdir(parents=True, exist_ok=True)
    config.CONFIG_FILE.write_text(text, encoding="utf-8")


def test_user_values_override_defaults():
    _write("[quote]\nlines = 9\nwidth = 33\n")
    cfg = config.load_config()
    assert cfg["lines"] == 9
    assert cfg["width"] == 33
    assert cfg["max_lines"] == config.DEFAULTS["max_lines"]  # untouched


def test_per_subject_settings_are_read():
    _write('[subjects."genius:342499"]\nweight = 2.5\nenabled = false\n')
    subjects = config.load_config()["subjects"]
    assert subjects["genius:342499"]["weight"] == 2.5
    assert subjects["genius:342499"]["enabled"] is False


def test_broken_toml_falls_back_to_defaults():
    _write("[quote\nlines = ")
    cfg = config.load_config()
    assert cfg["lines"] == config.DEFAULTS["lines"]


def test_unknown_keys_are_ignored():
    _write("[quote]\nnonsense = 1\nlines = 4\n")
    cfg = config.load_config()
    assert cfg["lines"] == 4
    assert "nonsense" not in cfg


def test_fit_keys_are_read():
    _write("[quote]\nmax_chars = 120\nmin_line_chars = 4\n")
    cfg = config.load_config()
    assert cfg["max_chars"] == 120
    assert cfg["min_line_chars"] == 4


def test_paths_are_namespaced_under_the_app():
    assert config.APP == "hyprmuse"


def test_a_value_of_the_wrong_type_keeps_the_default_and_says_so(capsys):
    # TOML's true is a Python int too; it still is not a width.
    _write('[quote]\nwidth = true\nlines = 4\n[subjects."genius:1"]\nweight = 2\nenabled = "no"\n')
    cfg = config.load_config()
    assert cfg["width"] == config.DEFAULTS["width"]
    assert cfg["lines"] == 4
    assert cfg["subjects"]["genius:1"] == {"weight": 2}
    err = capsys.readouterr().err
    assert "[quote] width = True is not a number from 0 to" in err
    assert '[subjects."genius:1"] enabled' in err


@pytest.mark.parametrize(("toml", "named"), [
    ("[quote]\nlines = 0\n", "[quote] lines = 0"),
    ("[quote]\nmax_chars = -5\n", "[quote] max_chars = -5"),
    ("[quote]\nwidth = inf\n", "[quote] width = inf"),
    ('[quote]\nweighting = "quotes"\n', "[quote] weighting = 'quotes'"),
    ('[subjects."genius:1"]\nweight = inf\n', '[subjects."genius:1"] weight = inf'),
    ('[subjects."genius:1"]\nweight = nan\n', '[subjects."genius:1"] weight = nan'),
    ('[subjects."genius:1"]\nweight = -1\n', '[subjects."genius:1"] weight = -1'),
    ('[subjects."genius:1"]\nweight = 1e308\n', '[subjects."genius:1"] weight = 1e+308'),
    ("[quote]\nwidth = " + "9" * 400 + "\n", "[quote] width = 999"),
])
def test_a_value_out_of_range_keeps_the_default_and_says_so(capsys, toml, named):
    _write(toml)
    cfg = config.load_config()
    assert {k: cfg[k] for k in config.DEFAULTS} == config.DEFAULTS
    assert "weight" not in cfg["subjects"].get("genius:1", {})
    assert named in capsys.readouterr().err


def test_a_fraction_is_cut_to_a_whole_number():
    _write("[quote]\nwidth = 40.7\n")
    assert config.load_config()["width"] == 40


def test_a_section_that_is_not_a_table_is_ignored(capsys):
    _write('quote = 5\nsubjects = "x"\n')
    cfg = config.load_config()
    assert cfg["lines"] == config.DEFAULTS["lines"]
    assert cfg["subjects"] == {}
    assert "[quote] is not a table" in capsys.readouterr().err


def test_weighting_is_read():
    _write('[quote]\nweighting = "quote"\n')
    assert config.load_config()["weighting"] == "quote"


def test_a_file_that_is_not_utf8_falls_back_to_defaults():
    config.CONFIG_DIR.mkdir(parents=True, exist_ok=True)
    config.CONFIG_FILE.write_bytes(b"[quote]\nlines = 4 # \xff\n")
    assert config.load_config()["lines"] == config.DEFAULTS["lines"]


def test_no_genius_token_when_none_is_set():
    assert config.genius_token() is None


def test_genius_token_drops_surrounding_whitespace(monkeypatch):
    monkeypatch.setenv(config.GENIUS_TOKEN_ENV, " from-env\n")
    assert config.genius_token() == "from-env"


def test_a_blank_environment_token_leaves_the_file_s(monkeypatch):
    _write('[genius]\naccess_token = "from-file"\n')
    monkeypatch.setenv(config.GENIUS_TOKEN_ENV, "  ")
    assert config.genius_token() == "from-file"


@pytest.mark.parametrize("toml", ['[genius]\naccess_token = 5\n', 'genius = 5\n'])
def test_a_genius_token_that_is_not_a_string_is_ignored_and_named(capsys, toml):
    _write(toml)
    assert config.genius_token() is None
    assert "[genius]" in capsys.readouterr().err


@pytest.mark.parametrize("token", ["abc\\ndef", "abc def", "abc\\tdef", "abcdéf"])
def test_a_genius_token_no_header_can_carry_is_ignored_unrepeated(capsys, token):
    """Review 33, F1: requests' error for such a header printed the token."""
    _write(f'[genius]\naccess_token = "{token}"\n')
    assert config.genius_token() is None
    err = capsys.readouterr().err
    assert "access_token" in err and "abc" not in err


def test_an_unsendable_environment_token_falls_back_to_the_file(capsys, monkeypatch):
    _write('[genius]\naccess_token = "from-file"\n')
    monkeypatch.setenv(config.GENIUS_TOKEN_ENV, "abc\ndef")
    assert config.genius_token() == "from-file"
    err = capsys.readouterr().err
    assert config.GENIUS_TOKEN_ENV in err and "abc" not in err


# --- styles ------------------------------------------------------------------

@pytest.mark.parametrize("part", ["quote", "author"])
@pytest.mark.parametrize(("setting", "toml", "read"), [
    ("bold", "true", True),
    ("italic", "true", True),
    ("color", '"#E0e0e0"', "#E0e0e0"),
    ("size", "10", 10),
    ("size", "500", 500),
    ("opacity", "1", 1),
    ("opacity", "100", 100),
])
def test_a_style_setting_changes_only_itself(capsys, part, setting, toml, read):
    _write(f"[style.{part}]\n{setting} = {toml}\n")
    assert config.load_config()["styles"] == {
        **config.STYLES, part: replace(config.STYLES[part], **{setting: read})}
    assert capsys.readouterr().err == ""


@pytest.mark.parametrize("part", ["quote", "author"])
@pytest.mark.parametrize(("setting", "toml"), [
    ("bold", "1"), ("italic", '"yes"'),
    ("color", "7"), ("color", '"red"'), ("color", '"#e0e0e"'), ("color", '"#e0e0e0\\n"'),
    ("size", '"big"'), ("size", "true"), ("size", "9"), ("size", "501"),
    ("opacity", '"dim"'), ("opacity", "0"), ("opacity", "101"),
])
def test_a_bad_style_setting_keeps_its_default_and_is_named(capsys, part, setting, toml):
    _write(f"[style.{part}]\n{setting} = {toml}\n")
    assert config.load_config()["styles"] == config.STYLES
    assert f"[style.{part}] {setting}" in capsys.readouterr().err


@pytest.mark.parametrize(("toml", "named"), [
    ("style = 1\n", "[style]"),
    ("[style]\nquote = 1\n", "[style.quote]"),
    ("[style]\nauthor = 1\n", "[style.author]"),
])
def test_a_style_that_is_not_a_table_is_ignored_and_named(capsys, toml, named):
    _write(toml)
    assert config.load_config()["styles"] == config.STYLES
    assert named in capsys.readouterr().err
