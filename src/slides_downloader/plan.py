"""Pure helpers that describe what a run would download (used by ``--dry-run``)."""

from __future__ import annotations

from collections.abc import Iterable, Sequence
from dataclasses import dataclass
from pathlib import Path

from slides_downloader.export import outputs_exist


@dataclass(frozen=True)
class DeckPlan:
    """One deck that would be captured, and where its files would go."""

    index: int
    deck_url: str
    name: str
    out_dir: Path
    files: tuple[str, ...]
    already_downloaded: bool


def deck_name(base_name: str, index: int, total: int) -> str:
    """Folder/file name for deck ``index`` (1-based) of ``total`` found on one page."""
    return base_name if total == 1 else f"{base_name}_{index}"


def output_files(name: str, formats: Iterable[str]) -> tuple[str, ...]:
    """File names (``slide_*.png`` stands for the per-slide images) for the formats, in a stable order."""
    wanted = set(formats)
    files = [f"{name}.{fmt}" for fmt in ("pdf", "pptx") if fmt in wanted]
    if "png" in wanted:
        files.append("slide_*.png")
    return tuple(files)


def plan_decks(
    decks: Sequence[str], base_name: str, output_dir: Path, formats: Iterable[str]
) -> list[DeckPlan]:
    """Build one :class:`DeckPlan` per deck without touching the network."""
    formats = tuple(formats)
    plans = []
    for index, deck in enumerate(decks, 1):
        name = deck_name(base_name, index, len(decks))
        out_dir = output_dir / name
        done = outputs_exist(out_dir, name, formats)
        plans.append(DeckPlan(index, deck, name, out_dir, output_files(name, formats), done))
    return plans


def format_plan(source_url: str, plans: Sequence[DeckPlan]) -> str:
    """Human-readable summary of ``plans`` for one source URL."""
    lines = [f"{source_url}"]
    if not plans:
        lines.append("  no decks")
    for plan in plans:
        status = "  [already downloaded]" if plan.already_downloaded else ""
        lines.append(f"  deck {plan.index}: {plan.deck_url}{status}")
        lines.append(f"    -> {plan.out_dir}/ ({', '.join(plan.files)})")
    return "\n".join(lines)
