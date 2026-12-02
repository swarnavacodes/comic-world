# Project Specification: Multi-Agent Comic Production Pipeline (CrewAI + OpenRouter `:free`)

## 1. Objective
Build a modular Python project using **CrewAI** and **OpenRouter** (`:free` tier models) that simulates a technical comic-book production studio. Given a story premise, the crew sequentially drafts the narrative script, locks character and art design bibles, specifies camera angles and lighting setups, and compiles a production-ready panel-by-panel JSON and Markdown script ready for illustration or automated image generation.

---

## 2. Project Directory Structure
Create the following clean repository layout:

```text
comic-crew/
├── .env.example              # Environment variable template (OPENROUTER_API_KEY)
├── pyproject.toml            # Dependencies (crewai, pydantic, python-dotenv, openai)
├── README.md                 # Setup and CLI execution instructions
└── src/
    └── comic_crew/
        ├── __init__.py
        ├── config.py         # OpenRouter LLM factory & rate-limit settings
        ├── schemas.py        # Pydantic models for structured panel & character outputs
        ├── agents.py         # Specialized comic production CrewAI agents
        ├── tasks.py          # Sequential tasks with explicit context chaining
        ├── crew.py           # Crew orchestration (Process.sequential, max_rpm=15)
        └── main.py           # CLI entrypoint with --premise, --pages, and --output flags
```

---

## 3. Technical Requirements & Guardrails

1. **OpenRouter Integration (`config.py`):**
   - Base URL: `https://openrouter.ai/api/v1`
   - API Key: Read from `OPENROUTER_API_KEY`.
   - Instantiate CrewAI's `LLM` class with `custom_openai=True`, `base_url`, `api_key`, and per-role `temperature`.
   - Include a fallback model constant (`openrouter/free` or `baidu/ernie-5.5-flash-preview:free`) in case an upstream free model encounters rate-limiting or downtime.
2. **Rate Limit Management:**
   - OpenRouter `:free` accounts with $\ge\$10$ balance allow 1,000 requests/day at **20 requests/minute (RPM)**.
   - Configure `Crew(..., max_rpm=15)` to prevent `429 Too Many Requests` errors.
3. **Disable Default OpenAI Embeddings:**
   - Explicitly set `memory=False` on the `Crew` instance so CrewAI does not attempt to call `api.openai.com` for embeddings. Rely on explicit `context=[...]` task chaining instead.
4. **Structured Output (`schemas.py`):**
   - Use Pydantic v2 models (`CharacterSheet`, `ComicPanel`, `ComicScriptOutput`) attached via `output_pydantic=ComicScriptOutput` on the final compilation task.
   - Automatically export both a `.json` file (machine-readable for image generation pipelines) and a formatted `.md` production table in `outputs/`.

---

## 4. Agent Roster & OpenRouter `:free` Model Mapping

| Agent ID | Role Title | OpenRouter `:free` Model | Temp | Core Technical Responsibility |
| :--- | :--- | :--- | :--- | :--- |
| `story_writer` | **Comic Book Writer & Dialogue Lead** | `google/gemma-4-31b-it:free` | `0.75` | Story pacing, dramatic page turns, scene beats, and punchy speech-bubble dialogue ($\le 25$ words per bubble). |
| `character_designer` | **Lead Character & Art Designer** | `qwen/qwen3.8-27b:free` | `0.65` | Visual character sheets (silhouette, hair, facial features, wardrobe, color hex/palette, signature props) and environment design. |
| `cinematographer` | **Comic Cinematographer & Lighting Director** | `nvidia/nemotron-3.5-super-vl:free` | `0.45` | Shot framing (ECU, MS, OTS, Wide), camera angles (low-angle, Dutch tilt, bird's-eye), focal depth, and lighting (key/rim light, shadow contrast, color temp). |
| `panel_editor` | **Senior Layout Artist & Script Compiler** | `nvidia/nemotron-3-ultra-550b-a55b:free` | `0.25` | Synthesizes story, locked character tokens, camera angles, lighting, and dialogue into strict panel-by-panel schemas and cohesive image-generation prompts. |

---

## 5. Structured Output Schema (`src/comic_crew/schemas.py`)

Implement the following Pydantic models so the final output is deterministic and ready for downstream image generators (e.g., Flux, SDXL, ComfyUI):

```python
from typing import List, Optional
from pydantic import BaseModel, Field

class CharacterSheet(BaseModel):
    name: str = Field(..., description="Character name")
    visual_tokens: str = Field(
        ...,
        description="Immutable visual description (age, build, hair, face, exact outfit, colors, signature props) to inject into image prompts."
    )

class ComicPanel(BaseModel):
    panel_number: int = Field(..., description="Sequential panel number on the page")
    panel_layout: str = Field(..., description="Panel shape and aspect ratio (e.g., 'Wide 16:9 establishing banner', 'Tall vertical 2:3')")
    camera_shot_and_angle: str = Field(..., description="Shot size, camera angle, and lens feel (e.g., 'Low-angle medium close-up, 35mm')")
    lighting_and_mood: str = Field(..., description="Key light direction, color temperature, shadow density, and atmosphere")
    visual_action: str = Field(..., description="Detailed staging of characters, poses, facial expressions, and background elements")
    dialogue_and_sfx: List[str] = Field(default_factory=list, description="Speech bubbles, narrative captions, and sound effects (SFX)")
    image_generation_prompt: str = Field(
        ...,
        description="Self-contained text-to-image prompt combining art style, locked character visual_tokens, pose, camera angle, and lighting (no speech bubbles)."
    )

class ComicScriptOutput(BaseModel):
    title: str = Field(..., description="Working title of the comic issue/scene")
    art_style_guide: str = Field(..., description="Global rendering style, linework, coloring medium, and era aesthetic")
    characters: List[CharacterSheet] = Field(..., description="Locked character reference sheets for visual consistency")
    panels: List[ComicPanel] = Field(..., description="Ordered list of scripted comic panels")
```

---

## 6. Task Pipeline (`src/comic_crew/tasks.py`)

1. **`story_task` (`story_writer`):**
   - **Input:** `{premise}`, `{panel_count}` (default: `5`), `{art_style}` (default: `"Neo-noir graphic novel, inked linework with moody atmospheric cel-shading"`).
   - **Output:** Panel-by-panel narrative beat sheet with action, emotional subtext, captions, and concise speech bubbles.
2. **`art_design_task` (`character_designer`):**
   - **Context:** `[story_task]`
   - **Output:** Global Art Style Guide + `CharacterSheet` entries with repeatable visual descriptors so characters look identical across every panel.
3. **`camera_lighting_task` (`cinematographer`):**
   - **Context:** `[story_task, art_design_task]`
   - **Output:** Technical shot list specifying panel aspect ratio, camera angle, foreground/background layering, key/rim lighting direction, and color temperature for each panel.
4. **`compile_script_task` (`panel_editor`):**
   - **Context:** `[story_task, art_design_task, camera_lighting_task]`
   - **Output:** `output_pydantic=ComicScriptOutput` merging all upstream outputs into the final structured JSON and Markdown deliverable.

---

## 7. CLI Interface (`src/comic_crew/main.py`)

Support running the crew directly from the terminal:

```bash
python -m comic_crew.main \
  --premise "A clockmaker discovers one pocket watch in his shop ticks backward whenever someone lies." \
  --panels 5 \
  --style "European bande dessinée meets moody cyberpunk, crisp ink lines, warm amber vs teal lighting" \
  --output outputs/clockmaker_issue1
```

### Expected Artifacts Generated per Run:
- `outputs/clockmaker_issue1.json` — Raw validated `ComicScriptOutput` JSON for programmatic image generation.
- `outputs/clockmaker_issue1.md` — Clean, human-readable Markdown production script containing the Art Bible, Character Reference Cards, and Panel-by-Panel Production Table.

---

## 8. OpenCode Build Instructions
1. Initialize the project using `uv` or `pip` with `crewai>=0.100.0`, `pydantic>=2.0`, and `python-dotenv`.
2. Create all modules under `src/comic_crew/` strictly adhering to the schemas, model IDs, and `max_rpm=15` constraint above.
3. Add clean error handling in `config.py` / `crew.py` if `OPENROUTER_API_KEY` is missing or if an upstream `:free` model returns a `429`/`503` error.
4. Run a smoke test or dry-run validation on the CLI parser and Pydantic schemas to confirm everything imports and validates cleanly.