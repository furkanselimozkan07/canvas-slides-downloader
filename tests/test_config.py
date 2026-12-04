from pathlib import Path

import pytest

from slides_downloader import cli
from slides_downloader.cli import build_parser, main
from slides_downloader.config import ConfigError, load_config, parse_config


def test_parse_config_converts_values():
    cfg = parse_config(
        {"output_dir": "~/slides", "formats": "PDF, png", "browser": "chrome", "retries": 0,
         "delay": 2, "skip_existing": True}
    )
    assert cfg["output_dir"] == Path("~/slides").expanduser()
    assert cfg["formats"] == ["pdf", "png"]
    assert cfg["browser"] == "chrome"
    assert cfg["retries"] == 0
    assert cfg["skip_existing"] is True


def test_parse_config_accepts_list_formats():
    assert parse_config({"formats": ["pdf", "pdf", "pptx"]})["formats"] == ["pdf", "pptx"]


@pytest.mark.parametrize(
    ("data", "message"),
    [
        ({"colour": 1}, "unknown key"),
        ({"formats": ["gif"]}, "invalid format"),
        ({"browser": "firefox"}, "one of"),
        ({"retries": -1}, "at least 0"),
        ({"retries": 1.5}, "integer"),
        ({"retries": True}, "integer"),
        ({"delay": 0}, "greater than 0"),
        ({"skip_existing": "yes"}, "true or false"),
        ({"output_dir": ""}, "non-empty"),
    ],
)
def test_parse_config_rejects_invalid(data, message):
    with pytest.raises(ConfigError, match=message):
        parse_config(data)


def test_load_config_reads_toml(tmp_path):
    f = tmp_path / "c.toml"
    f.write_text('formats = ["pdf"]\nscale = 2.5\n', encoding="utf-8")
    assert load_config(f) == {"formats": ["pdf"], "scale": 2.5}


def test_load_config_errors(tmp_path):
    with pytest.raises(ConfigError, match="cannot read"):
        load_config(tmp_path / "missing.toml")
    bad = tmp_path / "bad.toml"
    bad.write_text("formats = [", encoding="utf-8")
    with pytest.raises(ConfigError, match="invalid TOML"):
        load_config(bad)


def test_config_sets_defaults_and_flags_override(tmp_path):
    f = tmp_path / "c.toml"
    f.write_text('formats = ["pdf"]\nretries = 5\nskip_existing = true\n', encoding="utf-8")
    parser = build_parser()
    cli._apply_config(parser, ["--config", str(f)])
    args = parser.parse_args(["--config", str(f), "--retries", "1", "https://x.edu/p"])
    assert args.formats == ["pdf"]
    assert args.skip_existing is True
    assert args.retries == 1


def test_default_config_ignored_when_missing(tmp_path, monkeypatch):
    monkeypatch.setattr(cli, "DEFAULT_CONFIG_PATH", tmp_path / "nope.toml")
    parser = build_parser()
    cli._apply_config(parser, [])
    assert parser.parse_args(["u"]).formats == ["pdf", "pptx"]


def test_default_config_file_is_used(tmp_path, monkeypatch):
    f = tmp_path / "config.toml"
    f.write_text('browser = "msedge"\n', encoding="utf-8")
    monkeypatch.setattr(cli, "DEFAULT_CONFIG_PATH", f)
    parser = build_parser()
    cli._apply_config(parser, [])
    assert parser.parse_args(["u"]).browser == "msedge"


def test_invalid_explicit_config_exits_with_usage_error(tmp_path, capsys):
    f = tmp_path / "c.toml"
    f.write_text('retries = "many"\n', encoding="utf-8")
    with pytest.raises(SystemExit) as exc:
        main(["--config", str(f), "https://x.edu/p"])
    assert exc.value.code == 2
    assert "'retries'" in capsys.readouterr().err
