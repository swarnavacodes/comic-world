# Prompt QA Report

**Result:** PASS

**Summary:** 37 finding(s): 5 critical, 9 major, 19 minor, 2 info, 2 suggestion; 29 auto-fixed.

| ID | Severity | Panel | Category | Description | Correction | Human approval |
| :---: | :--- | :---: | :--- | :--- | :--- | :---: |
| QA-001 | minor | 2 | missing_environment | Panel 2 does not reference the only defined environment. | Reference the canonical environment ID. | no |
| QA-002 | suggestion | — | palette_drift | Character 'The One' uses colors outside the locked Art Bible palette: #5E6B73. | Approve these as intentional character accents or map them to Art Bible swatches. | yes |
| QA-003 | info | — | unused_character | Character 'The One' (the_one) is defined but never appears visually in any panel. | Keep as intentional foreshadowing, or add a panel reference if the character must be seen. | yes |
| QA-004 | suggestion | — | palette_drift | Character 'The Tiger' uses colors outside the locked Art Bible palette: #C96A1E, #12100F, #E8D9B5. | Approve these as intentional character accents or map them to Art Bible swatches. | yes |
| QA-005 | info | 5 | offpanel_character_mention | Panel 5 mentions 'The One' in lettering but does not depict them. | Confirm the off-panel mention is intentional. | no |
| QA-006 | major | 5 | competing_visual_elements | Panel 5 has 5 secondary details (limit 3). | Pick one dominant visual idea and move the remaining details to other panels or background texture. | yes |
| QA-007 | minor | 3 | missing_transition | Panel 3 has no transition from the previous panel. | Describe the camera, character, or time transition. | no |
| QA-008 | minor | 3 | unexplained_prop_state_change | Prop 'oil_lamp' changes from 'lit' to 'guttering' without a transition. | Show or state the action that changes the prop. | no |
| QA-009 | minor | 3 | unexplained_prop_state_change | Prop 'manuscript' changes from 'open' to 'clutched' without a transition. | Show or state the action that changes the prop. | no |
| QA-010 | critical | 1 | prompt_lettering | Panel 1 prompt contains lettering or dialogue instructions. | Remove bubbles, captions, SFX, and text; keep lettering in the canonical script only. | no |
| QA-011 | minor | 1 | prompt_duplication | Panel 1 prompt repeats clauses or the Art Bible. | Assemble the prompt from canonical references once per panel. | no |
| QA-012 | major | 1 | prompt_missing_character | Panel 1 prompt omits locked visual tokens for 'Devika'. | Include the canonical visual_tokens for every visible character. | no |
| QA-013 | minor | 1 | prompt_spatial_continuity | Panel 1 prompt does not identify the locked environment 'Devika's Room'. | Include the environment visual tokens and layout. | no |
| QA-014 | minor | 1 | prompt_palette | Panel 1 prompt contains none of the locked Art Bible palette values. | Include at least the key palette anchors. | no |
| QA-015 | critical | 2 | prompt_lettering | Panel 2 prompt contains lettering or dialogue instructions. | Remove bubbles, captions, SFX, and text; keep lettering in the canonical script only. | no |
| QA-016 | minor | 2 | prompt_duplication | Panel 2 prompt repeats clauses or the Art Bible. | Assemble the prompt from canonical references once per panel. | no |
| QA-017 | major | 2 | prompt_missing_character | Panel 2 prompt omits locked visual tokens for 'Devika'. | Include the canonical visual_tokens for every visible character. | no |
| QA-018 | minor | 2 | prompt_palette | Panel 2 prompt contains none of the locked Art Bible palette values. | Include at least the key palette anchors. | no |
| QA-019 | critical | 3 | prompt_lettering | Panel 3 prompt contains lettering or dialogue instructions. | Remove bubbles, captions, SFX, and text; keep lettering in the canonical script only. | no |
| QA-020 | minor | 3 | prompt_duplication | Panel 3 prompt repeats clauses or the Art Bible. | Assemble the prompt from canonical references once per panel. | no |
| QA-021 | major | 3 | prompt_missing_character | Panel 3 prompt omits locked visual tokens for 'Devika'. | Include the canonical visual_tokens for every visible character. | no |
| QA-022 | minor | 3 | prompt_spatial_continuity | Panel 3 prompt does not identify the locked environment 'Devika's Room'. | Include the environment visual tokens and layout. | no |
| QA-023 | minor | 3 | prompt_palette | Panel 3 prompt contains none of the locked Art Bible palette values. | Include at least the key palette anchors. | no |
| QA-024 | major | 3 | contradictory_lighting | Panel 3 prompt asks for contradictory lighting: 'daylight' vs 'night', 'noon' vs 'midnight'. | Keep one lighting state per panel. | no |
| QA-025 | critical | 4 | prompt_lettering | Panel 4 prompt contains lettering or dialogue instructions. | Remove bubbles, captions, SFX, and text; keep lettering in the canonical script only. | no |
| QA-026 | minor | 4 | prompt_duplication | Panel 4 prompt repeats clauses or the Art Bible. | Assemble the prompt from canonical references once per panel. | no |
| QA-027 | major | 4 | prompt_missing_character | Panel 4 prompt omits locked visual tokens for 'Devika'. | Include the canonical visual_tokens for every visible character. | no |
| QA-028 | major | 4 | prompt_missing_character | Panel 4 prompt omits locked visual tokens for 'The Tiger'. | Include the canonical visual_tokens for every visible character. | no |
| QA-029 | minor | 4 | prompt_spatial_continuity | Panel 4 prompt does not identify the locked environment 'Devika's Room'. | Include the environment visual tokens and layout. | no |
| QA-030 | minor | 4 | prompt_palette | Panel 4 prompt contains none of the locked Art Bible palette values. | Include at least the key palette anchors. | no |
| QA-031 | critical | 5 | prompt_lettering | Panel 5 prompt contains lettering or dialogue instructions. | Remove bubbles, captions, SFX, and text; keep lettering in the canonical script only. | no |
| QA-032 | minor | 5 | prompt_duplication | Panel 5 prompt repeats clauses or the Art Bible. | Assemble the prompt from canonical references once per panel. | no |
| QA-033 | major | 5 | prompt_missing_character | Panel 5 prompt omits locked visual tokens for 'Devika'. | Include the canonical visual_tokens for every visible character. | no |
| QA-034 | major | 5 | prompt_missing_character | Panel 5 prompt omits locked visual tokens for 'The Tiger'. | Include the canonical visual_tokens for every visible character. | no |
| QA-035 | minor | 5 | prompt_spatial_continuity | Panel 5 prompt does not identify the locked environment 'Devika's Room'. | Include the environment visual tokens and layout. | no |
| QA-036 | minor | 5 | prompt_palette | Panel 5 prompt contains none of the locked Art Bible palette values. | Include at least the key palette anchors. | no |
| QA-037 | minor | 2 | prompt_spatial_continuity | Panel 2 prompt does not identify the locked environment 'Devika's Room'. | Include the environment visual tokens and layout. | no |
