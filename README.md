# Comic Crew

A modular multi-agent comic-book production studio built with **CrewAI** and
**OpenRouter free-tier models**. Give it a story premise and it drafts the
narrative, locks a character/art bible, specifies camera angles, lighting, scene
continuity, and visual storytelling intent, then compiles a production-ready
panel-by-panel script as JSON and Markdown.

The compiled script is a **canonical intermediate representation**: panels
reference characters, environments, and props by stable ID. A deterministic
prompt layer turns that representation into provider-specific image prompts, and
a deterministic QA layer checks the result before and after repair. Lettering is
planned separately from artwork.

The same canonical data also produces a **reusable production package**: story
notes, an Art Bible, full-body and face/expression character reference prompts,
environment and prop references, panel scripts, panel image prompts with an
explicit reference-image manifest, and continuity/visual/QA reports. A provider
integration such as Google Flow is optional, not required.

## Pipeline

| Stage | Agent | Output |
| :--- | :--- | :--- |
| 1 | Comic Book Writer & Dialogue Lead | Panel-by-panel beat sheet, captions, speech bubbles |
| 2 | Lead Character & Art Designer | Art bible, character sheets, environments, props |
| 3 | Comic Cinematographer & Lighting Director | Shot list with framing, angles, and lighting |
| 4 | Scene Continuity Supervisor | Positions, orientations, prop states, transitions |
| 5 | Visual Storytelling Editor | Dominant idea, focal point, at most three secondary details |
| 6 | Senior Layout Artist & Script Compiler | Validated `ComicScriptOutput` with ID references |
| 7 | Prompt QA Auditor | Structured `QAReport` of objective problems |

After the crew finishes, `pipeline.finalize_script`:

1. Audits the draft and records mechanical problems.
2. Builds reusable character, environment, and prop reference prompts.
3. Rebuilds every image prompt from canonical references (provider-specific) and
   appends the exact reference files to supply.
4. Re-audits the repaired script and merges LLM + deterministic findings.
5. Builds the separate lettering/page-assembly plan and production package.

The crew runs `Process.sequential` with explicit `context=[...]` chaining,
`max_rpm=15`, and `memory=False` (no OpenAI embeddings are used).

## Canonical representation

`src/comic_crew/schemas.py` extends the original contract without breaking it:

- `ComicScriptOutput` still accepts `title`, `art_style_guide`, `characters`,
  and `panels`.
- New optional production fields: `story`, `art_bible`, `environments`, `props`,
  `character_references`, `environment_references`, `prop_references`,
  `reference_manifest`, `qa_report`, and `page_assembly`.
- `ComicPanel` still accepts `dialogue_and_sfx` and `image_generation_prompt`,
  and adds `character_ids`, `environment_id`, `prop_ids`, `composition`,
  `continuity`, `character_states`, `lettering`, `negative_prompt`, `provider`,
  and `reference_images`.
- `CharacterSheet` adds `id`, `anatomy`, `palette`, `distinctive_features`,
  `allowed_variations`, and `default_visual_style`.
- `ArtBible` adds visual references, shadow rules, atmosphere, camera and
  composition conventions, and typography.
- Reference assets are standalone `ReferencePrompt` records indexed by a
  `ReferenceManifest`; each panel lists the exact files to supply.
- `CharacterConcept` is a standalone character bible: narrative nature, voice,
  relationships, hooks, visual tokens, palette, props, and continuity notes. It
  converts to a `CharacterSheet` for use in a full comic.

IDs are derived from names when omitted (`"Mara Quill"` -> `"mara_quill"`).
Prompts are assembled once per panel by `src/comic_crew/prompts.py`; full
descriptions are never pasted into every panel by the writer.

## Setup

```powershell
uv venv --python 3.11 .venv
.venv\Scripts\activate
uv pip install -e .
Copy-Item .env.example .env
```

Add your OpenRouter key to `.env` (the example file contains a placeholder only):

```text
OPENROUTER_API_KEY=sk-or-...
```

Get a key at <https://openrouter.ai/keys>. Free `:free` models allow **20
requests/minute** and 50 requests/day, rising to 1,000/day after purchasing
$10 of credits.

## Usage

```powershell
python -m comic_crew.main `
  --premise "A clockmaker discovers one pocket watch in his shop ticks backward whenever someone lies." `
  --panels 5 `
  --style "European bande dessinee meets moody cyberpunk, crisp ink lines, warm amber vs teal lighting" `
  --output outputs/clockmaker_issue1
```

Or via the installed console script:

```powershell
comic-crew --premise "..." --panels 5 --output outputs/clockmaker_issue1
```

Validate the CLI, schemas, prompt assembly, QA, and exporters without an API key
or model calls:

```powershell
python -m comic_crew.main --dry-run --panels 3 --output outputs/smoke
```

Run the built-in regression fixtures through the full deterministic pipeline (no
model calls):

```powershell
python -m comic_crew.main --fixture dark --output outputs/dark_that_listens
python -m comic_crew.main --fixture backward_hour --output outputs/backward_hour
```

Rebuild references, prompts, QA, and the production package from an existing
canonical JSON spec without calling a model:

```powershell
python -m comic_crew.main --spec outputs/backward_hour.json --output outputs/backward_hour_rebuild
```

Generate a standalone character bible from a high-level description. This does
not create a comic script, panels, or a production package:

```powershell
python -m comic_crew.main `
  --character "A 70-year-old clockmaker who lies to protect his daughter and keeps the only running watch in a shop of stopped clocks." `
  --name "Vaszary" `
  --style "European bande dessinee neo-noir, amber and teal" `
  --output outputs/character_vaszary
```

Use `--character-only` as an alias, and add `--dry-run` to get a deterministic
offline scaffold without a model call. The live character director writes
`outputs/character_vaszary.json` and `outputs/character_vaszary.md` with nature,
voice, relationships, story hooks, prompt-ready visual tokens, anatomy, palette,
and continuity notes. Use `--character-name` or `--name` to force the name.

Limit package generation to one workflow stage while still writing the flat
`.json`/`.md` artifacts:

```powershell
python -m comic_crew.main --fixture dark --workflow characters --output outputs/dark_chars
python -m comic_crew.main --fixture dark --workflow references --output outputs/dark_refs
python -m comic_crew.main --fixture dark --workflow panels --output outputs/dark_panels
python -m comic_crew.main --fixture dark --workflow qa --output outputs/dark_qa
python -m comic_crew.main --fixture dark --no-package --output outputs/dark_flat
```

Choose an image-provider prompt format and optionally bake lettering into image
prompts:

```powershell
python -m comic_crew.main --fixture dark --provider google_flow --output outputs/dark_flow
python -m comic_crew.main --fixture dark --lettering-in-image --output outputs/dark_lettered
```

### Artifacts

Each run writes the flat files:

- `outputs/clockmaker_issue1.json` — validated `ComicScriptOutput` including the
  story overview, Art Bible, environments, props, reference prompts/manifest,
  per-panel continuity, composition, character states, lettering, provider
  prompts, page-assembly plan, and QA report.
- `outputs/clockmaker_issue1.md` — human-readable production script with the Art
  Bible, Character Reference Cards, Environments, Props, Scene Continuity,
  panel-by-panel table, Lettering & Page Assembly, and a QA findings table.

Unless `--no-package` is used, it also writes a production-package directory:

```text
outputs/clockmaker_issue1/
├── story.md
├── art_bible.md
├── reference_manifest.md
├── characters/
│   ├── character_manifest.md
│   ├── <id>_profile.md
│   ├── <id>_full_body_prompt.md
│   └── <id>_face_expression_prompt.md
├── environments/<id>_reference_prompt.md
├── props/<id>_reference_prompt.md
├── panels/panel_NN_script.md
├── panels/panel_NN_prompt.md
└── quality/
    ├── continuity_report.md
    ├── visual_storytelling_report.md
    └── prompt_qa_report.md
```

Panel prompt files include a `REFERENCE IMAGES TO PROVIDE` section listing the
exact character, environment, and prop reference files that must be supplied
with that panel.

## Prompt providers

`src/comic_crew/prompts.py` is the only module that converts canonical data into
image prompts. Current providers:

| Provider | Reference images | Baked lettering |
| :--- | :---: | :---: |
| `generic` | no | no |
| `google_flow` | yes | no |
| `sdxl` | no | no |

Artwork prompts exclude speech bubbles, captions, SFX, and lettering by default.
Dialogue stays in the canonical `lettering` plan and in the page-assembly
instructions. `--lettering-in-image` is an explicit opt-in for workflows that
require baked-in text.

## Regression fixtures

`--fixture dark` reconstructs *The Dark That Listens* as a deliberately
imperfect script. It exercises the known failure modes:

- lettering and repeated Art Bible text leaking into prompts;
- a missing environment ID on panel 2;
- contradictory daylight/midnight lighting on panel 3;
- missing Tiger anatomy/visual tokens on panel 4;
- five competing secondary details on panel 5;
- The One cast but only mentioned off-panel;
- unexplained prop-state changes and a missing transition.

`--fixture backward_hour` canonicalises the existing *THE BACKWARD HOUR* live
smoke output. Story, panel action, and dialogue are preserved while canonical
IDs, Art Bible rules, references, composition, continuity, and character states
are added. Lettering instructions are removed from visual-action fields.

The deterministic pipeline must detect the seeded issues, auto-fix the mechanical
prompt problems, preserve creative flags for human approval, and emit a passing
QA report with all critical findings marked as auto-fixed.

## Quality assurance

`src/comic_crew/qa.py` performs reproducible checks for unknown references,
missing character references, ambiguous non-human anatomy, missing composition,
continuity gaps, unexplained character/prop-state changes, palette drift,
light-source conflicts, reference-prompt leakage, missing panel reference
instructions, contradictory lighting, lettering leakage, prompt duplication, and
prompt/reference drift.

Findings include `severity`, `why_it_matters`, `recommended_correction`,
`human_approval_required`, and `auto_fixed`. Current fixture results:

- *The Dark That Listens*: 37 findings (5 critical, 9 major, 19 minor, 2 info, 2
  suggestion); 29 auto-fixed; PASS.
- *THE BACKWARD HOUR*: 8 findings (1 critical, 2 major, 3 minor, 2 suggestion);
  5 auto-fixed; PASS.

All critical findings are auto-fixed, so the reports pass while creative and
continuity flags remain visible for human review.

## Models

Configured in `src/comic_crew/config.py`:

| Agent | OpenRouter model | Temp |
| :--- | :--- | :--- |
| `story_writer` | `google/gemma-4-31b-it:free` | 0.75 |
| `character_designer` | `google/gemma-4-26b-a4b-it:free` | 0.65 |
| `cinematographer` | `nvidia/nemotron-3.5-super-vl:free` | 0.45 |
| `scene_continuity` | `nvidia/nemotron-3.5-super-vl:free` | 0.30 |
| `visual_storyteller` | `google/gemma-4-26b-a4b-it:free` | 0.50 |
| `panel_editor` | `nvidia/nemotron-3-ultra-550b-a55b:free` | 0.25 |
| `prompt_qa` | `baidu/ernie-5.5-flash-preview:free` | 0.15 |
| `character_director` (standalone `--character`) | `google/gemma-4-31b-it:free` | 0.55 |

Free models come and go, so each role can be overridden without editing source:

```powershell
$env:COMIC_CREW_STORY_MODEL = "baidu/ernie-5.5-flash-preview:free"
$env:COMIC_CREW_CHARACTER_MODEL = "baidu/ernie-5.5-flash-preview:free"
$env:COMIC_CREW_CHARACTER_DIRECTOR_MODEL = "baidu/ernie-5.5-flash-preview:free"
$env:COMIC_CREW_CINEMATOGRAPHER_MODEL = "nvidia/nemotron-3.5-super-vl:free"
$env:COMIC_CREW_CONTINUITY_MODEL = "nvidia/nemotron-3.5-super-vl:free"
$env:COMIC_CREW_VISUAL_STORYTELLING_MODEL = "baidu/ernie-5.5-flash-preview:free"
$env:COMIC_CREW_PANEL_EDITOR_MODEL = "baidu/ernie-5.5-flash-preview:free"
$env:COMIC_CREW_PROMPT_QA_MODEL = "baidu/ernie-5.5-flash-preview:free"
$env:COMIC_CREW_FALLBACK_MODEL = "openrouter/free"
```

If an upstream model returns `429` or `503`, the crew automatically retries once
using the `openrouter/free` router. The original spec referenced
`qwen/qwen3.8-27b:free`, which OpenRouter retired in October 2026; it has been
replaced with `google/gemma-4-26b-a4b-it:free`.

## Tests

```powershell
.venv\Scripts\python.exe -m pytest -q
```

The 43-test suite covers canonical IDs, reference resolution, character
consistency, standalone character bibles, Tiger anatomy ambiguity, environment
autofill, character/prop-state transitions, prompt assembly and de-duplication,
provider separation, lettering separation, reusable character/environment/prop
references, panel reference manifests, palette drift, lighting-source conflicts,
package workflow scopes, `--spec` deterministic rebuilds, QA auto-fix/merge
behavior, backward compatibility, Markdown export, and the CLI fixture modes.

## Troubleshooting

- **`Configuration error: OPENROUTER_API_KEY is not set`** — create `.env` from
  `.env.example` and add your key, or export it in the shell.
- **`Upstream model error`** — free models are rate-limited or temporarily
  unavailable. Wait a minute and retry, or swap the model ids in `config.py`.
- **Guardrail retry messages** — the compiler or QA output failed structural
  validation. The task retries up to 3 times before failing.

## Limitations

- No image rendering or lettering placement is performed; the project produces
  prompts, reference-package files, and a page-assembly plan for external tools.
- Free-model availability changes frequently; live runs can fail even when the
  deterministic pipeline is healthy.
- The *Dark That Listens* fixture is a reconstruction from reported issues, not
  an imported production manuscript. *THE BACKWARD HOUR* is canonicalised from
  the existing live smoke output.
- Deterministic QA uses keyword/structure heuristics; it complements, rather than
  replaces, the LLM Prompt QA review.
