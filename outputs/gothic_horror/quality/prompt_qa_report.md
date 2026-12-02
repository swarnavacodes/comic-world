# Prompt QA Report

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
| QA-008 | critical | 1 | prompt_lettering | Panel 1 prompt contains lettering or dialogue instructions. | Remove bubbles, captions, SFX, and text; keep lettering in the canonical script only. | no |
| QA-009 | major | 1 | prompt_missing_character | Panel 1 prompt omits locked visual tokens for 'Aldric, the Oathbound'. | Include the canonical visual_tokens for every visible character. | no |
| QA-010 | major | 1 | prompt_missing_character | Panel 1 prompt omits locked visual tokens for 'Lady Elowen, the Unrememberer'. | Include the canonical visual_tokens for every visible character. | no |
| QA-011 | major | 1 | prompt_missing_character | Panel 1 prompt omits locked visual tokens for 'The Choir of Four'. | Include the canonical visual_tokens for every visible character. | no |
| QA-012 | minor | 1 | prompt_palette | Panel 1 prompt contains none of the locked Art Bible palette values. | Include at least the key palette anchors. | no |
| QA-013 | critical | 2 | prompt_lettering | Panel 2 prompt contains lettering or dialogue instructions. | Remove bubbles, captions, SFX, and text; keep lettering in the canonical script only. | no |
| QA-014 | major | 2 | prompt_missing_character | Panel 2 prompt omits locked visual tokens for 'Aldric, the Oathbound'. | Include the canonical visual_tokens for every visible character. | no |
| QA-015 | major | 2 | prompt_missing_character | Panel 2 prompt omits locked visual tokens for 'Lady Elowen, the Unrememberer'. | Include the canonical visual_tokens for every visible character. | no |
| QA-016 | major | 2 | prompt_missing_character | Panel 2 prompt omits locked visual tokens for 'The Wraith of the Unremembered Knight'. | Include the canonical visual_tokens for every visible character. | no |
| QA-017 | minor | 2 | prompt_palette | Panel 2 prompt contains none of the locked Art Bible palette values. | Include at least the key palette anchors. | no |
| QA-018 | critical | 3 | prompt_lettering | Panel 3 prompt contains lettering or dialogue instructions. | Remove bubbles, captions, SFX, and text; keep lettering in the canonical script only. | no |
| QA-019 | major | 3 | prompt_missing_character | Panel 3 prompt omits locked visual tokens for 'Aldric, the Oathbound'. | Include the canonical visual_tokens for every visible character. | no |
| QA-020 | major | 3 | prompt_missing_character | Panel 3 prompt omits locked visual tokens for 'Lady Elowen, the Unrememberer'. | Include the canonical visual_tokens for every visible character. | no |
| QA-021 | major | 3 | prompt_missing_character | Panel 3 prompt omits locked visual tokens for 'The Choir of Four'. | Include the canonical visual_tokens for every visible character. | no |
| QA-022 | minor | 3 | prompt_palette | Panel 3 prompt contains none of the locked Art Bible palette values. | Include at least the key palette anchors. | no |
| QA-023 | critical | 4 | prompt_lettering | Panel 4 prompt contains lettering or dialogue instructions. | Remove bubbles, captions, SFX, and text; keep lettering in the canonical script only. | no |
| QA-024 | major | 4 | prompt_missing_character | Panel 4 prompt omits locked visual tokens for 'Aldric, the Oathbound'. | Include the canonical visual_tokens for every visible character. | no |
| QA-025 | major | 4 | prompt_missing_character | Panel 4 prompt omits locked visual tokens for 'Lady Elowen, the Unrememberer'. | Include the canonical visual_tokens for every visible character. | no |
| QA-026 | major | 4 | prompt_missing_character | Panel 4 prompt omits locked visual tokens for 'The Hollow (Mirror Double of Aldric)'. | Include the canonical visual_tokens for every visible character. | no |
| QA-027 | minor | 4 | prompt_palette | Panel 4 prompt contains none of the locked Art Bible palette values. | Include at least the key palette anchors. | no |
| QA-028 | major | 5 | prompt_missing_character | Panel 5 prompt omits locked visual tokens for 'Aldric, the Oathbound'. | Include the canonical visual_tokens for every visible character. | no |
| QA-029 | minor | 5 | prompt_palette | Panel 5 prompt contains none of the locked Art Bible palette values. | Include at least the key palette anchors. | no |
| QA-030 | critical | 1 | Continuity | LIGHT-01 ends Panel 1 SPUTTERING but Panel 2 lists as key without recovery beat | Add LIGHT-01 recovery beat between P1-P2 or keep SPUTTERING into P2 opening | yes |
| QA-031 | critical | 2 | Continuity | PRP-02 state jump: AJAR+FINGER (P1) → BREACHED (P2) without cause | Define breach sequence or keep AJAR/FINGER through P2 | yes |
| QA-032 | major | 2 | Continuity | CH-04 visible circling P1, off-panel P2, scattered P3 - unexplained transitions | Stage clear exit between P1-P2 or keep in P2 | yes |
| QA-033 | major | 2 | Continuity | CH-02 veil state for Panel 2 not locked in assembly | Lock P2 veil state (likely VEIL-UP per beat sheet) | yes |
| QA-034 | critical | 3 | Continuity | PRP-06 sequence: P3 RADIANT-FORMING→CONTRACTING, P4 CONTRACTING→RACING, P5 DEVOURING but P4 transition says devouring | Align sequence: P3 ends CONTRACTING, P4 moves to RACING or DEVOURING based on chalice shatter | yes |
| QA-035 | critical | 4 | Continuity | PRP-03 chalice state sequence inconsistent: assembly PRESENTED→FRACTURED→RELEASED vs beat 'chalice shatters' vs prop states FRACTURED/SHATTERED/RELEASED | Use PRESENTED→FRACTURED→SHATTERED→RELEASED or direct SHATTERED/RELEASED with clear cause | yes |
| QA-036 | critical | 5 | Continuity | LIGHT-05 conflict: bible says Panels 3-5, Panel 5 shot list says LIGHT-04 only | Keep LIGHT-05 active in P5 if PRP-06 DEVOURING active, or change sigil state | yes |
| QA-037 | major | 5 | Continuity | ENV-01.E sealed door 'never opened on-page' but Panel 5 goes through to ENV-04 | Keep door sealed or stage opening with cause; ENV-04 accessed narratively only | yes |
| QA-038 | critical | 4 | Art Bible Compliance | FX-01 shadow-lag faces wrong way in Panel 4; never explained/fixed per bible | Either remove wrong-way direction or add supernatural cause/explanation | yes |
| QA-039 | major | 3 | Art Bible Compliance | Panel 3 overloaded per visual storytelling review: too many competing actions (lightning, shards, warning bubble) | Focus on Aldric's swing and energy shards; tone down lightning and/or warning bubble | yes |
