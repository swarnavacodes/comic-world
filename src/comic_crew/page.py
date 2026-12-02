"""Deterministic page-assembly and lettering planning.

Artwork generation never places lettering. This module produces the separate
plan a letterer or page-assembly tool consumes: bubbles, captions, SFX, panel
borders, and gutters.
"""

from __future__ import annotations

from typing import Dict, List

from .prompts import PromptProviderConfig, get_provider
from .schemas import (
    ComicScriptOutput,
    PageAssemblyPlan,
    PanelComposition,
)


def _panel_label(panel) -> str:
    if panel.page_number and panel.panel_on_page:
        return (
            f"Page {panel.page_number}, panel {panel.panel_on_page} "
            f"(overall panel {panel.panel_number})"
        )
    return f"Panel {panel.panel_number}"


def _panel_instruction(panel_number: int, panel) -> str:
    lettering = panel.lettering
    label = _panel_label(panel)
    if lettering is None:
        return f"{label}: no lettering."

    counts: List[str] = []
    if lettering.dialogue:
        counts.append(f"{len(lettering.dialogue)} dialogue balloon(s)")
    if lettering.captions:
        counts.append(f"{len(lettering.captions)} caption(s)")
    if lettering.sound_effects:
        counts.append(f"{len(lettering.sound_effects)} SFX")
    detail = ", ".join(counts) if counts else "no lettering"
    return f"{label} ({panel.panel_layout}): place {detail}."


def build_page_assembly(
    script: ComicScriptOutput,
    *,
    provider: str | PromptProviderConfig = "generic",
) -> PageAssemblyPlan:
    """Build the lettering/page-assembly plan for a script."""
    config = provider if isinstance(provider, PromptProviderConfig) else get_provider(
        provider
    )

    instructions: List[str] = []
    if script.art_bible and script.art_bible.lettering_rules:
        instructions.extend(script.art_bible.lettering_rules)
    instructions.extend(
        _panel_instruction(panel.panel_number, panel) for panel in script.panels
    )

    has_page_numbers = any(panel.page_number is not None for panel in script.panels)
    if has_page_numbers:
        page_count = max(panel.page_number or 1 for panel in script.panels)
        pages: Dict[int, List[int]] = {
            page: [] for page in range(1, page_count + 1)
        }
        for panel in script.panels:
            page = panel.page_number or 1
            pages.setdefault(page, []).append(panel.panel_number)
    else:
        page_count = 1
        pages = {1: [panel.panel_number for panel in script.panels]}

    return PageAssemblyPlan(
        page_count=page_count,
        panel_order=[panel.panel_number for panel in script.panels],
        pages=pages,
        lettering_instructions=instructions,
        provider_lettering_supported=config.supports_lettering,
    )


def dominant_visual_idea(composition: PanelComposition | None) -> str:
    """Small helper so callers do not need to special-case ``None``."""
    if composition is None:
        return ""
    return composition.dominant_visual_idea
