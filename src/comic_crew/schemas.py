"""Canonical Pydantic v2 schemas for the comic production pipeline.

The models keep the original ``ComicScriptOutput`` contract (title,
art_style_guide, characters, panels) while adding a richer, ID-based canonical
representation: art bible, environments, props, per-panel continuity state,
composition intent, lettering plan, image-generation instructions, and QA
findings.

Panels reference canonical entities by ID instead of duplicating full
descriptions. Downstream prompt generation assembles provider-specific prompts
from those references.
"""

from __future__ import annotations

import re
from typing import Dict, List, Literal, Optional

from pydantic import BaseModel, Field, field_validator, model_validator

SEVERITY = Literal["critical", "major", "minor", "info", "suggestion"]


def slugify(value: str) -> str:
    """Turn a human name into a stable lowercase identifier."""
    slug = re.sub(r"[^a-z0-9]+", "_", value.strip().lower()).strip("_")
    return slug or "item"


class CharacterSheet(BaseModel):
    """Canonical, immutable visual definition for one character."""

    id: str = Field(default="", description="Stable character identifier")
    name: str = Field(..., description="Character name")
    visual_tokens: str = Field(
        ...,
        description=(
            "Immutable visual description (age, build, hair, face, exact outfit, "
            "colors, signature props) to inject into image prompts."
        ),
    )
    anatomy: str = Field(
        default="",
        description="Canonical anatomy and proportions (human or creature).",
    )
    palette: List[str] = Field(
        default_factory=list, description="Locked color values for this character."
    )
    distinctive_features: List[str] = Field(
        default_factory=list, description="Identifying features that must never drift."
    )
    allowed_variations: List[str] = Field(
        default_factory=list,
        description="Permitted panel-to-panel changes (wet hair, torn coat, etc.).",
    )
    default_visual_style: str = Field(
        default="", description="Optional per-character rendering note."
    )

    @model_validator(mode="after")
    def _fill_id(self) -> "CharacterSheet":
        if not self.id.strip():
            self.id = slugify(self.name)
        return self


class CharacterNature(BaseModel):
    """Narrative identity and psychology, independent of visual description."""

    role: str = Field(default="", description="Function in the story")
    archetype: str = Field(default="", description="Recognizable character archetype")
    core_trait: str = Field(default="", description="Defining personality trait")
    motivation: str = Field(default="", description="What drives the character")
    want: str = Field(default="", description="External goal")
    need: str = Field(default="", description="Internal need")
    wound: str = Field(default="", description="Past injury shaping the character")
    fear: str = Field(default="", description="What the character avoids")
    secret: str = Field(default="", description="Hidden truth or contradiction")
    arc: str = Field(default="", description="Likely change across the story")
    voice: str = Field(default="", description="Speech rhythm and diction")
    mannerisms: List[str] = Field(default_factory=list)
    relationships: List[str] = Field(default_factory=list)
    hooks: List[str] = Field(default_factory=list)


class CharacterConcept(BaseModel):
    """Standalone character bible generated from a high-level description."""

    id: str = Field(default="", description="Stable character identifier")
    name: str = Field(..., description="Character name")
    brief: str = Field(default="", description="Original high-level description")
    summary: str = Field(default="", description="Short prose overview")
    nature: CharacterNature = Field(default_factory=CharacterNature)
    visual_tokens: str = Field(
        default="", description="Immutable visual description for external tools"
    )
    anatomy: str = Field(default="", description="Canonical anatomy and proportions")
    palette: List[str] = Field(default_factory=list)
    distinctive_features: List[str] = Field(default_factory=list)
    allowed_variations: List[str] = Field(default_factory=list)
    default_visual_style: str = Field(default="")
    signature_props: List[str] = Field(default_factory=list)
    notes: str = Field(default="")

    @model_validator(mode="after")
    def _fill_id(self) -> "CharacterConcept":
        if not self.id.strip():
            self.id = slugify(self.name)
        return self

    def to_character_sheet(self) -> CharacterSheet:
        return CharacterSheet(
            id=self.id,
            name=self.name,
            visual_tokens=self.visual_tokens,
            anatomy=self.anatomy,
            palette=list(self.palette),
            distinctive_features=list(self.distinctive_features),
            allowed_variations=list(self.allowed_variations),
            default_visual_style=self.default_visual_style,
        )


class EnvironmentReference(BaseModel):
    """Reusable canonical location with a locked spatial layout."""

    id: str = Field(default="", description="Stable environment identifier")
    name: str = Field(..., description="Location name")
    visual_tokens: str = Field(
        default="", description="Immutable visual description of the location."
    )
    layout: str = Field(
        default="",
        description="Spatial layout: walls, fixtures, and object relationships.",
    )
    light_sources: List[str] = Field(
        default_factory=list, description="Fixed practical light positions."
    )
    key_objects: List[str] = Field(
        default_factory=list, description="Objects that define the space."
    )
    notes: str = Field(default="", description="Continuity notes for this location.")

    @model_validator(mode="after")
    def _fill_id(self) -> "EnvironmentReference":
        if not self.id.strip():
            self.id = slugify(self.name)
        return self


class PropReference(BaseModel):
    """Canonical prop definition with named states."""

    id: str = Field(default="", description="Stable prop identifier")
    name: str = Field(..., description="Prop name")
    visual_tokens: str = Field(
        default="", description="Immutable visual description of the prop."
    )
    states: Dict[str, str] = Field(
        default_factory=dict,
        description="Named states, e.g. {'lit': 'flame burning', 'out': 'smoking wick'}.",
    )
    notes: str = Field(default="", description="Continuity notes for this prop.")

    @model_validator(mode="after")
    def _fill_id(self) -> "PropReference":
        if not self.id.strip():
            self.id = slugify(self.name)
        return self


class ArtBible(BaseModel):
    """Global visual rules shared by every panel."""

    style_id: str = Field(default="", description="Versioned style token identifier")
    global_style: str = Field(default="", description="Master rendering style")
    visual_references: List[str] = Field(
        default_factory=list, description="Named artistic references and touchstones."
    )
    linework: str = Field(default="", description="Line weight and inking rules")
    palette: List[str] = Field(
        default_factory=list, description="Locked global color palette (hex values)."
    )
    lighting_rules: List[str] = Field(
        default_factory=list, description="Global lighting consistency rules."
    )
    shadow_rules: List[str] = Field(
        default_factory=list, description="Shadow-density and highlight rules."
    )
    atmosphere: str = Field(default="", description="Global environmental atmosphere.")
    camera_conventions: List[str] = Field(
        default_factory=list, description="Shared camera and lens conventions."
    )
    composition_conventions: List[str] = Field(
        default_factory=list, description="Shared composition and layout rules."
    )
    typography: str = Field(
        default="", description="Typography and lettering conventions summary."
    )
    negative_rules: List[str] = Field(
        default_factory=list, description="Things that must never appear."
    )
    lettering_rules: List[str] = Field(
        default_factory=list, description="Lettering rules for the page-assembly stage."
    )


class StoryBeat(BaseModel):
    """One narrative beat in the story structure."""

    label: str = ""
    description: str = ""
    panel_number: Optional[int] = Field(default=None, ge=1)


class StoryOverview(BaseModel):
    """Structured story material kept separate from visual specifications."""

    premise: str = Field(default="", description="Original story premise")
    narrative_direction: str = Field(
        default="", description="Tone, genre, and narrative direction"
    )
    structure: str = Field(default="", description="Act/page/panel progression")
    beats: List[StoryBeat] = Field(default_factory=list)
    character_relationships: List[str] = Field(default_factory=list)
    notes: str = Field(default="")


ReferenceAssetType = Literal[
    "character_full_body", "character_face", "environment", "prop"
]


class ReferencePrompt(BaseModel):
    """A standalone, reusable reference-image prompt."""

    asset_id: str
    asset_type: ReferenceAssetType
    source_id: str
    label: str
    prompt: str
    negative_prompt: str = ""
    file_name: str = ""
    notes: str = ""
    state: str = ""

    @property
    def is_character_reference(self) -> bool:
        return self.asset_type in {"character_full_body", "character_face"}


class CharacterReferenceSet(BaseModel):
    """The two reusable character reference sheets."""

    character_id: str
    full_body: ReferencePrompt
    face_expression: ReferencePrompt


class ReferenceManifest(BaseModel):
    """Index of reference images that should be created before panel production."""

    assets: List[ReferencePrompt] = Field(default_factory=list)
    panel_requirements: Dict[int, List[str]] = Field(default_factory=dict)
    notes: str = Field(default="")

    def by_id(self) -> Dict[str, ReferencePrompt]:
        return {asset.asset_id: asset for asset in self.assets}

    def for_panel(self, panel_number: int) -> List[ReferencePrompt]:
        assets = self.by_id()
        return [
            assets[asset_id]
            for asset_id in self.panel_requirements.get(panel_number, [])
            if asset_id in assets
        ]


class CharacterPanelState(BaseModel):
    """Scene-specific character attributes that may change between panels."""

    character_id: str
    expression: str = ""
    pose: str = ""
    gesture: str = ""
    position: str = ""
    emotional_state: str = ""
    temporary_appearance: str = ""


class LetteringPlan(BaseModel):
    """Dialogue, captions, and SFX kept out of image-generation prompts."""

    dialogue: List[str] = Field(default_factory=list)
    captions: List[str] = Field(default_factory=list)
    sound_effects: List[str] = Field(default_factory=list)

    def combined(self) -> List[str]:
        return [*self.dialogue, *self.captions, *self.sound_effects]


class PanelComposition(BaseModel):
    """Visual storytelling intent for a single panel."""

    dominant_visual_idea: str = Field(
        default="", description="The single idea the viewer should notice first."
    )
    focal_point: str = Field(default="", description="Where the eye should land.")
    secondary_details: List[str] = Field(
        default_factory=list, description="Supporting details, ideally at most three."
    )
    emotion: str = Field(default="", description="Intended emotional read.")
    visual_message: str = Field(
        default="", description="What this panel communicates to the reader."
    )


class SceneContinuityState(BaseModel):
    """Panel-to-panel continuity state for one panel."""

    environment_id: str = Field(default="", description="Canonical environment ID")
    character_positions: Dict[str, str] = Field(
        default_factory=dict, description="Character ID -> position in the space."
    )
    character_orientations: Dict[str, str] = Field(
        default_factory=dict, description="Character ID -> facing/orientation."
    )
    prop_states: Dict[str, str] = Field(
        default_factory=dict, description="Prop ID -> active state name."
    )
    lighting_state: str = Field(
        default="", description="Current light setup relative to fixed sources."
    )
    weather: str = Field(default="", description="Weather/environmental state.")
    transition_from_previous: str = Field(
        default="", description="How this panel connects to the previous one."
    )


class ComicPanel(BaseModel):
    """One panel: composition, continuity, lettering, and image instructions."""

    panel_number: int = Field(
        ..., ge=1, description="Sequential panel number in the comic"
    )
    page_number: Optional[int] = Field(
        default=None, ge=1, description="Optional page number for page assembly."
    )
    panel_on_page: Optional[int] = Field(
        default=None, ge=1, description="Optional panel position within its page."
    )
    panel_layout: str = Field(
        ...,
        description=(
            "Panel shape and aspect ratio (e.g., 'Wide 16:9 establishing banner', "
            "'Tall vertical 2:3')"
        ),
    )
    camera_shot_and_angle: str = Field(
        ...,
        description=(
            "Shot size, camera angle, and lens feel "
            "(e.g., 'Low-angle medium close-up, 35mm')"
        ),
    )
    lighting_and_mood: str = Field(
        ...,
        description=(
            "Key light direction, color temperature, shadow density, and atmosphere"
        ),
    )
    visual_action: str = Field(
        ...,
        description=(
            "Detailed staging of characters, poses, facial expressions, and "
            "background elements"
        ),
    )
    dialogue_and_sfx: List[str] = Field(
        default_factory=list,
        description="Speech bubbles, narrative captions, and sound effects (SFX)",
    )
    image_generation_prompt: str = Field(
        ...,
        description=(
            "Provider-ready text-to-image prompt assembled from canonical "
            "references (no speech bubbles or lettering)."
        ),
    )
    character_ids: List[str] = Field(
        default_factory=list, description="Canonical character IDs visible here."
    )
    environment_id: str = Field(
        default="", description="Canonical environment ID for this panel."
    )
    prop_ids: List[str] = Field(
        default_factory=list, description="Canonical prop IDs visible here."
    )
    composition: Optional[PanelComposition] = Field(default=None)
    continuity: Optional[SceneContinuityState] = Field(default=None)
    character_states: List[CharacterPanelState] = Field(
        default_factory=list,
        description="Scene-specific character expression, pose, and gesture state.",
    )
    lettering: Optional[LetteringPlan] = Field(default=None)
    negative_prompt: str = Field(default="")
    provider: str = Field(default="generic")
    reference_images: List[str] = Field(
        default_factory=list,
        description="Optional reference image paths/URLs for providers that support them.",
    )

    @field_validator("dialogue_and_sfx", mode="before")
    @classmethod
    def _coerce_dialogue(cls, value):
        if value is None:
            return []
        if isinstance(value, str):
            return [value]
        return value

    @model_validator(mode="after")
    def _sync_lettering(self) -> "ComicPanel":
        if self.lettering is None:
            self.lettering = split_lettering(self.dialogue_and_sfx)
        elif not self.dialogue_and_sfx:
            self.dialogue_and_sfx = self.lettering.combined()
        return self


class QAFinding(BaseModel):
    """One actionable quality-control finding."""

    issue_id: str
    category: str
    severity: SEVERITY
    panel_number: Optional[int] = Field(default=None)
    description: str
    why_it_matters: str = ""
    recommended_correction: str = ""
    human_approval_required: bool = False
    auto_fixed: bool = False


class QAReport(BaseModel):
    """Collection of panel-level and page-level QA findings."""

    findings: List[QAFinding] = Field(default_factory=list)
    page_level_summary: str = ""
    checks_run: int = 0

    @property
    def critical_count(self) -> int:
        return sum(1 for f in self.findings if f.severity == "critical")

    @property
    def major_count(self) -> int:
        return sum(1 for f in self.findings if f.severity == "major")

    @property
    def passed(self) -> bool:
        return not any(
            finding.severity == "critical" and not finding.auto_fixed
            for finding in self.findings
        )


class PageAssemblyPlan(BaseModel):
    """Deterministic lettering and page-composition instructions."""

    page_count: int = 1
    panel_order: List[int] = Field(default_factory=list)
    pages: Dict[int, List[int]] = Field(
        default_factory=dict, description="Page number -> ordered panel numbers."
    )
    panel_borders: str = "1.5 pt black panel borders"
    gutters: str = "consistent 6 mm gutters"
    lettering_instructions: List[str] = Field(default_factory=list)
    provider_lettering_supported: bool = False


class ComicScriptOutput(BaseModel):
    title: str = Field(..., description="Working title of the comic issue/scene")
    art_style_guide: str = Field(
        ...,
        description=(
            "Global rendering style, linework, coloring medium, and era aesthetic"
        ),
    )
    characters: List[CharacterSheet] = Field(
        ..., description="Locked character reference sheets for visual consistency"
    )
    panels: List[ComicPanel] = Field(
        ..., description="Ordered list of scripted comic panels"
    )
    story: Optional[StoryOverview] = Field(default=None)
    art_bible: Optional[ArtBible] = Field(default=None)
    environments: List[EnvironmentReference] = Field(default_factory=list)
    props: List[PropReference] = Field(default_factory=list)
    character_references: List[CharacterReferenceSet] = Field(default_factory=list)
    environment_references: List[ReferencePrompt] = Field(default_factory=list)
    prop_references: List[ReferencePrompt] = Field(default_factory=list)
    reference_manifest: Optional[ReferenceManifest] = Field(default=None)
    qa_report: Optional[QAReport] = Field(default=None)
    page_assembly: Optional[PageAssemblyPlan] = Field(default=None)

    @field_validator("characters", "panels")
    @classmethod
    def _require_content(cls, value):
        if not value:
            raise ValueError("must contain at least one entry")
        return value

    @model_validator(mode="after")
    def _unique_ids(self) -> "ComicScriptOutput":
        for label, items in (
            ("character", self.characters),
            ("environment", self.environments),
            ("prop", self.props),
        ):
            ids = [item.id for item in items]
            duplicates = {value for value in ids if ids.count(value) > 1}
            if duplicates:
                raise ValueError(f"Duplicate {label} id(s): {sorted(duplicates)}")
        return self

    def character_map(self) -> Dict[str, CharacterSheet]:
        return {character.id: character for character in self.characters}

    def environment_map(self) -> Dict[str, EnvironmentReference]:
        return {environment.id: environment for environment in self.environments}

    def prop_map(self) -> Dict[str, PropReference]:
        return {prop.id: prop for prop in self.props}


def split_lettering(lines: List[str]) -> LetteringPlan:
    """Split legacy ``dialogue_and_sfx`` strings into typed lettering buckets."""
    plan = LetteringPlan()
    for line in lines:
        stripped = line.strip()
        upper = stripped.upper()
        if upper.startswith(("CAPTION:", "CAPTION ", "NARRATION:")):
            plan.captions.append(stripped)
        elif upper.startswith(("SFX:", "SFX ", "SOUND:")):
            plan.sound_effects.append(stripped)
        else:
            plan.dialogue.append(stripped)
    return plan
