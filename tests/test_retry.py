import pytest

from slides_downloader.cli import build_parser
from slides_downloader.retry import backoff_delays, retry_call


def test_backoff_delays_grow_and_cap():
    assert backoff_delays(4, base=2) == [2, 4, 8, 16]
    assert backoff_delays(5, base=10, cap=30) == [10, 20, 30, 30, 30]
    assert backoff_delays(0) == []


def test_backoff_rejects_negative():
    with pytest.raises(ValueError):
        backoff_delays(-1)


def test_retry_succeeds_after_failures():
    calls, slept = [], []

    def flaky():
        calls.append(1)
        if len(calls) < 3:
            raise RuntimeError("boom")
        return "ok"

    assert retry_call(flaky, retries=3, exceptions=(RuntimeError,), base=1, sleep=slept.append) == "ok"
    assert slept == [1, 2]


def test_retry_gives_up_and_reraises():
    slept = []

    def always():
        raise RuntimeError("nope")

    with pytest.raises(RuntimeError):
        retry_call(always, retries=2, exceptions=(RuntimeError,), sleep=slept.append)
    assert len(slept) == 2


def test_retry_ignores_other_exceptions():
    slept = []

    def bad():
        raise KeyError("x")

    with pytest.raises(KeyError):
        retry_call(bad, retries=3, exceptions=(RuntimeError,), sleep=slept.append)
    assert slept == []


def test_retry_cli_options():
    args = build_parser().parse_args(["u", "--retries", "0", "--retry-delay", "0.5"])
    assert (args.retries, args.retry_delay) == (0, 0.5)
    assert build_parser().parse_args(["u"]).retries == 2
    with pytest.raises(SystemExit):
        build_parser().parse_args(["u", "--retries", "-1"])
