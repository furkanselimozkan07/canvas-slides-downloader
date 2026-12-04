"""Optional TOML config file with default option values.

Example ``~/.slides-downloader/config.toml``::

    output_dir = "~/Documents/slides"
    formats = ["pdf"]          # or "pdf,pptx"
    browser = "chrome"
    skip_existing = true
    retries = 3

Command-line flags always override the config file. Keys use the option names with
underscores (``login_timeout`` for ``--login-timeout``).
"""

from __future__ import annotations

import sys
from collections.abc import Callable
from pathlib import Path
from typing import Any

from slides_downloader.browser import BROWSER_CHOICES
from slides_downloader.errors import SlidesDownloaderError
from slides_downloader.export import FORMATS

if sys.version_info >= (3, 11):
    import tomllib
else:  # pragma: no cover - exercised on Python 3.10 only
    import tomli as tomllib

DEFAULT_CONFIG_PATH = Path.home() / ".slides-downloader" / "config.toml"


class ConfigError(SlidesDownloaderError):
    """The config file is unreadable or contains an invalid value."""


def _path(value: Any) -> Path:
    if not isinstance(value, str) or not value.strip():
        raise ValueError("must be a non-empty string path")
    return Path(value).expanduser()


def _bool(value: Any) -> bool:
    if not isinstance(value, bool):
        raise ValueError("must be true or false")
    return value


def _number(*, minimum: float, integer: bool, inclusive: bool) -> Callable[[Any], float]:
    def convert(value: Any) -> float:
        kind = int if integer else (int, float)
        if isinstance(value, bool) or not isinstance(value, kind):
            raise ValueError("must be " + ("an integer" if integer else "a number"))
        if value < minimum or (value == minimum and not inclusive):
            raise ValueError(f"must be {'at least' if inclusive else 'greater than'} {minimum:g}")
        return value

    return convert


def _formats(value: Any) -> list[str]:
    items = value.split(",") if isinstance(value, str) else value
    if not isinstance(items, list) or not all(isinstance(i, str) for i in items):
        raise ValueError("must be a list of strings or a comma-separated string")
    formats = list(dict.fromkeys(i.strip().lower() for i in items if i.strip()))
    unknown = sorted(set(formats) - set(FORMATS))
    if not formats or unknown:
        bad = ", ".join(unknown) or repr(value)
        raise ValueError(f"invalid format(s) {bad}; choose from {', '.join(FORMATS)}")
    return formats


def _browser(value: Any) -> str:
    if value not in BROWSER_CHOICES:
        raise ValueError(f"must be one of {', '.join(BROWSER_CHOICES)}")
    return value


# config key -> converter; keys equal argparse ``dest`` names.
SCHEMA: dict[str, Callable[[Any], Any]] = {
    "output_dir": _path,
    "formats": _formats,
    "browser": _browser,
    "profile_dir": _path,
    "skip_existing": _bool,
    "login_timeout": _number(minimum=0, integer=False, inclusive=False),
    "delay": _number(minimum=0, integer=False, inclusive=False),
    "scale": _number(minimum=0, integer=False, inclusive=False),
    "max_steps": _number(minimum=1, integer=True, inclusive=True),
    "retries": _number(minimum=0, integer=True, inclusive=True),
    "retry_delay": _number(minimum=0, integer=False, inclusive=False),
}


def parse_config(data: dict[str, Any], source: str = "config") -> dict[str, Any]:
    """Validate a decoded config table and return ``{option dest: value}``."""
    unknown = sorted(set(data) - set(SCHEMA))
    if unknown:
        raise ConfigError(f"{source}: unknown key(s): {', '.join(unknown)} (valid: {', '.join(SCHEMA)})")
    result: dict[str, Any] = {}
    for key, value in data.items():
        try:
            result[key] = SCHEMA[key](value)
        except ValueError as exc:
            raise ConfigError(f"{source}: '{key}' {exc}") from None
    return result


def load_config(path: Path) -> dict[str, Any]:
    """Read and validate a TOML config file."""
    try:
        with path.open("rb") as handle:
            data = tomllib.load(handle)
    except OSError as exc:
        raise ConfigError(f"cannot read {path}: {exc.strerror or exc}") from None
    except tomllib.TOMLDecodeError as exc:
        raise ConfigError(f"{path}: invalid TOML: {exc}") from None
    return parse_config(data, str(path))
