# Prompt QA Report

**Result:** PASS

**Summary:** 8 finding(s): 1 critical, 2 major, 3 minor, 0 info, 2 suggestion; 5 auto-fixed.

| ID | Severity | Panel | Category | Description | Correction | Human approval |
| :---: | :--- | :---: | :--- | :--- | :--- | :---: |
| QA-001 | suggestion | — | palette_drift | Character 'VASZARY' uses colors outside the locked Art Bible palette: #DAD7D2, #A9A6A0, #C8A98B, #9C7B5E, #E3CBB0, #9FB0B0, #E3B85E, #3E7E82, #2B2A28, #1A1918, #1E2C36. | Approve these as intentional character accents or map them to Art Bible swatches. | yes |
| QA-002 | suggestion | — | palette_drift | Character 'THE WOMAN' uses colors outside the locked Art Bible palette: #211A18, #4A3B35, #3E7E82, #B98A6A, #8E6248, #D7AB8C, #3A2A22, #8D9A9C, #B08B3C, #6E5522, #232527, #17181A. | Approve these as intentional character accents or map them to Art Bible swatches. | yes |
| QA-003 | minor | 1 | prompt_spatial_continuity | Panel 1 prompt does not identify the locked environment 'Vaszary's Clock Shop'. | Include the environment visual tokens and layout. | no |
| QA-004 | minor | 2 | prompt_spatial_continuity | Panel 2 prompt does not identify the locked environment 'Vaszary's Clock Shop'. | Include the environment visual tokens and layout. | no |
| QA-005 | critical | 3 | prompt_lettering | Panel 3 prompt contains lettering or dialogue instructions. | Remove bubbles, captions, SFX, and text; keep lettering in the canonical script only. | no |
| QA-006 | major | 3 | prompt_missing_character | Panel 3 prompt omits locked visual tokens for 'VASZARY'. | Include the canonical visual_tokens for every visible character. | no |
| QA-007 | minor | 3 | prompt_spatial_continuity | Panel 3 prompt does not identify the locked environment 'Vaszary's Clock Shop'. | Include the environment visual tokens and layout. | no |
| QA-008 | major | — | lighting_source_conflict | The Art Bible locks exactly two light sources, but character or panel notes introduce a third practical/source. | Either approve the third practical as a named exception in the Art Bible or remove it from the panel/character notes. | yes |
