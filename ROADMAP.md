# Roadmap

## Vision

Make it effortless for a student to turn the Google Slides decks embedded in LMS pages
(Canvas, Moodle, ...) into offline PDF/PPTX files: reliable, scriptable, and respectful of
LMS permissions.

## Backlog

- [x] Batch input: `--input-file` with one URL per line, plus `--skip-existing`
- [ ] Searchable PDFs: optional OCR text layer (`--ocr`)
- [x] `--dry-run` that only lists the decks found on a page
- [ ] Course-level mode: crawl a Canvas modules page for all slide pages
- [x] Retry failed decks with increasing delay (`--retries`, `--retry-delay`)
- [ ] Progress bar instead of per-slide log lines
- [x] Config file (`~/.slides-downloader/config.toml`) for default options
- [ ] Moodle-specific discovery tests with saved HTML fixtures
- [ ] Optional PDF page size / compression settings
- [ ] Release workflow publishing to PyPI

## Changelog

- 2026-12-04: Added TOML config file (`--config`, default `~/.slides-downloader/config.toml`) with validated defaults that CLI flags override; new `config` module and tests.
- 2026-11-27: Added `--retries`/`--retry-delay`: failed deck captures are retried with exponential backoff (new `retry` module); tests added.
- 2026-11-15: Added `--dry-run` (lists decks and planned output files without capturing) and a pure `plan` module; tests added.
- 2026-11-01: Added `-i/--input-file` (URL list files, `-` for stdin) and `--skip-existing`; tests added.
