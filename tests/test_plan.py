from pathlib import Path

import pytest

from slides_downloader import cli
from slides_downloader.plan import deck_name, format_plan, output_files, plan_decks

GDOC = "https://docs.google.com/presentation/d/e/ABC/pub"


def test_deck_name_single_and_multiple():
    assert deck_name("lec", 1, 1) == "lec"
    assert deck_name("lec", 2, 3) == "lec_2"


def test_output_files_stable_order():
    assert output_files("x", {"png", "pptx", "pdf"}) == ("x.pdf", "x.pptx", "slide_*.png")
    assert output_files("x", ["pdf"]) == ("x.pdf",)


def test_plan_decks_detects_existing(tmp_path):
    (tmp_path / "lec_1").mkdir()
    (tmp_path / "lec_1" / "lec_1.pdf").write_bytes(b"%PDF")
    plans = plan_decks(["u1", "u2"], "lec", tmp_path, ["pdf"])
    assert [p.name for p in plans] == ["lec_1", "lec_2"]
    assert [p.already_downloaded for p in plans] == [True, False]
    assert plans[1].out_dir == tmp_path / "lec_2"


def test_format_plan_output(tmp_path):
    text = format_plan("https://a.edu/p", plan_decks(["d"], "lec", tmp_path, ["pdf", "png"]))
    assert text.splitlines()[0] == "https://a.edu/p"
    assert "deck 1: d" in text
    assert "lec.pdf, slide_*.png" in text
    assert "already downloaded" not in text
    assert "no decks" in format_plan("u", [])


def test_dry_run_google_link_does_not_capture(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(cli, "capture_deck", lambda *a, **k: pytest.fail("should not capture"))
    args = cli.build_parser().parse_args([GDOC, "-n", "w5", "-o", str(tmp_path), "--dry-run"])
    cli.download(None, GDOC, args)
    out = capsys.readouterr().out
    assert "w5.pdf" in out and "w5.pptx" in out
    assert not Path(tmp_path / "w5").exists()


def test_dry_run_lms_page_lists_all_decks(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(cli, "find_embedded_decks", lambda *a, **k: [GDOC + "1", GDOC + "2"])
    monkeypatch.setattr(cli, "capture_deck", lambda *a, **k: pytest.fail("should not capture"))
    url = "https://canvas.example.edu/courses/1/pages/week-1"
    args = cli.build_parser().parse_args([url, "-o", str(tmp_path), "--dry-run"])
    cli.download(None, url, args)
    out = capsys.readouterr().out
    assert "deck 1:" in out and "deck 2:" in out
    assert "week-1_2" in out
