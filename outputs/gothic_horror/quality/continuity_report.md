# Continuity Report

**Result:** FAIL

**Summary:** 39 finding(s): 10 critical, 17 major, 5 minor, 1 info, 6 suggestion; 22 auto-fixed.

| ID | Severity | Panel | Category | Description | Correction | Human approval |
| :---: | :--- | :---: | :--- | :--- | :--- | :---: |
| QA-001 | suggestion | — | palette_drift | Character 'Aldric, the Oathbound' uses colors outside the locked Art Bible palette: P02 CRYPTINK, P03 SLATE, P19 SILVER 15%, P14 OXBLOOD, #2A1D16 umber leather, P04 BRUISE, P09 BONE. | Approve these as intentional character accents or map them to Art Bible swatches. | yes |
| QA-002 | suggestion | — | palette_drift | Character 'Lady Elowen, the Unrememberer' uses colors outside the locked Art Bible palette: #1A1A1F wool, P19 SILVER, P20 SILVERSPEC 1%, P02 CRYPTINK, P09/P10 face light, P04 BRUISE, P17 VERDIGRIS 4%. | Approve these as intentional character accents or map them to Art Bible swatches. | yes |
| QA-003 | suggestion | — | palette_drift | Character 'The Wraith of the Unremembered Knight' uses colors outside the locked Art Bible palette: P16 RUST 45%, P08 WRAITHPALLOR 20%, P09 BONE 10%, P17 VERDIGRIS 12%, P07 ASH (mist), P12 CANDLEGOLD (eye pinpricks ≤0.5%), P02 CRYPTINK (core shadow). | Approve these as intentional character accents or map them to Art Bible swatches. | yes |
| QA-004 | suggestion | — | palette_drift | Character 'The Choir of Four' uses colors outside the locked Art Bible palette: P02 70%, P01 (hood interior) 12%, P09 (cord, feet) 10%, P12 0.2%. | Approve these as intentional character accents or map them to Art Bible swatches. | yes |
| QA-005 | suggestion | — | palette_drift | Character 'The Hollow (Mirror Double of Aldric)' uses colors outside the locked Art Bible palette: P10 30%, P09 25%, P04 20%, P03 20%, P01 5%. | Approve these as intentional character accents or map them to Art Bible swatches. | yes |
| QA-006 | suggestion | — | palette_drift | Character 'She Who Binds (Off-Page Entity)' uses colors outside the locked Art Bible palette: P13 CORRUPTGOLD (rim light only). | Approve these as intentional character accents or map them to Art Bible swatches. | yes |
| QA-007 | info | — | unused_character | Character 'She Who Binds (Off-Page Entity)' (CH-06) is defined but never appears visually in any panel. | Keep as intentional foreshadowing, or add a panel reference if the character must be seen. | yes |
| QA-009 | major | 1 | prompt_missing_character | Panel 1 prompt omits locked visual tokens for 'Aldric, the Oathbound'. | Include the canonical visual_tokens for every visible character. | no |
| QA-010 | major | 1 | prompt_missing_character | Panel 1 prompt omits locked visual tokens for 'Lady Elowen, the Unrememberer'. | Include the canonical visual_tokens for every visible character. | no |
| QA-011 | major | 1 | prompt_missing_character | Panel 1 prompt omits locked visual tokens for 'The Choir of Four'. | Include the canonical visual_tokens for every visible character. | no |
| QA-012 | minor | 1 | prompt_palette | Panel 1 prompt contains none of the locked Art Bible palette values. | Include at least the key palette anchors. | no |
| QA-014 | major | 2 | prompt_missing_character | Panel 2 prompt omits locked visual tokens for 'Aldric, the Oathbound'. | Include the canonical visual_tokens for every visible character. | no |
| QA-015 | major | 2 | prompt_missing_character | Panel 2 prompt omits locked visual tokens for 'Lady Elowen, the Unrememberer'. | Include the canonical visual_tokens for every visible character. | no |
| QA-016 | major | 2 | prompt_missing_character | Panel 2 prompt omits locked visual tokens for 'The Wraith of the Unremembered Knight'. | Include the canonical visual_tokens for every visible character. | no |
| QA-017 | minor | 2 | prompt_palette | Panel 2 prompt contains none of the locked Art Bible palette values. | Include at least the key palette anchors. | no |
| QA-019 | major | 3 | prompt_missing_character | Panel 3 prompt omits locked visual tokens for 'Aldric, the Oathbound'. | Include the canonical visual_tokens for every visible character. | no |
| QA-020 | major | 3 | prompt_missing_character | Panel 3 prompt omits locked visual tokens for 'Lady Elowen, the Unrememberer'. | Include the canonical visual_tokens for every visible character. | no |
| QA-021 | major | 3 | prompt_missing_character | Panel 3 prompt omits locked visual tokens for 'The Choir of Four'. | Include the canonical visual_tokens for every visible character. | no |
| QA-022 | minor | 3 | prompt_palette | Panel 3 prompt contains none of the locked Art Bible palette values. | Include at least the key palette anchors. | no |
| QA-024 | major | 4 | prompt_missing_character | Panel 4 prompt omits locked visual tokens for 'Aldric, the Oathbound'. | Include the canonical visual_tokens for every visible character. | no |
| QA-025 | major | 4 | prompt_missing_character | Panel 4 prompt omits locked visual tokens for 'Lady Elowen, the Unrememberer'. | Include the canonical visual_tokens for every visible character. | no |
| QA-026 | major | 4 | prompt_missing_character | Panel 4 prompt omits locked visual tokens for 'The Hollow (Mirror Double of Aldric)'. | Include the canonical visual_tokens for every visible character. | no |
| QA-027 | minor | 4 | prompt_palette | Panel 4 prompt contains none of the locked Art Bible palette values. | Include at least the key palette anchors. | no |
| QA-028 | major | 5 | prompt_missing_character | Panel 5 prompt omits locked visual tokens for 'Aldric, the Oathbound'. | Include the canonical visual_tokens for every visible character. | no |
| QA-029 | minor | 5 | prompt_palette | Panel 5 prompt contains none of the locked Art Bible palette values. | Include at least the key palette anchors. | no |
