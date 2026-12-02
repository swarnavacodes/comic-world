# Prompt QA Report

**Result:** FAIL

**Summary:** 100 finding(s): 5 critical, 50 major, 39 minor, 0 info, 6 suggestion; 73 auto-fixed.

| ID | Severity | Panel | Category | Description | Correction | Human approval |
| :---: | :--- | :---: | :--- | :--- | :--- | :---: |
| QA-001 | critical | 6 | unknown_environment_reference | Panel 6 references unknown environment 'ENV-STN-01 + ENV-TRN-01'. | Define the environment or use an existing ID. | yes |
| QA-002 | critical | 8 | unknown_character_reference | Panel 8 references unknown character 'CREA-CRW-01'. | Add the character to the cast or remove the reference. | yes |
| QA-003 | critical | 12 | unknown_character_reference | Panel 12 references unknown character 'CHAR-CROWD-01'. | Add the character to the cast or remove the reference. | yes |
| QA-004 | major | 15 | unknown_prop_reference | Panel 15 references unknown prop 'PROP-PPR-01'. | Define the prop or remove the reference. | no |
| QA-005 | major | 16 | unknown_prop_reference | Panel 16 references unknown prop 'PROP-PPR-01'. | Define the prop or remove the reference. | no |
| QA-006 | critical | 18 | unknown_character_reference | Panel 18 references unknown character 'CHAR-CROWD-01'. | Add the character to the cast or remove the reference. | yes |
| QA-007 | suggestion | — | palette_drift | Character 'Arjun Young' uses colors outside the locked Art Bible palette: SK-01, #B07A52, #7E5233, #CE9A70, H-01, #221A16, W-01, #D6CDBA, W-02, #4A4038, INK, #2A3A52. | Approve these as intentional character accents or map them to Art Bible swatches. | yes |
| QA-008 | suggestion | — | palette_drift | Character 'The Figure' uses colors outside the locked Art Bible palette: SK-01, #B07A52, #7E5233, #CE9A70, H-01, #221A16, W-06, #4B3A2A, W-09, #EFEAE0. | Approve these as intentional character accents or map them to Art Bible swatches. | yes |
| QA-009 | suggestion | — | palette_drift | Character 'Arjun Elder' uses colors outside the locked Art Bible palette: SK-02, #A97650, #74492D, #C79570, H-03, #4A423C, H-02, #8D8A85, W-06, #4B3A2A, W-09, #EFEAE0. | Approve these as intentional character accents or map them to Art Bible swatches. | yes |
| QA-010 | suggestion | — | palette_drift | Character 'Weary Passenger' uses colors outside the locked Art Bible palette: SK-04, #9C6A45, #6B4529, #BC8A62, H-01, #221A16, H-02, #8D8A85, W-05, #C08A3E, W-05b, A-04, A-05, #C08A3E, A-04, #7E3B2C, SILVER, #B8BCC0. | Approve these as intentional character accents or map them to Art Bible swatches. | yes |
| QA-011 | suggestion | — | palette_drift | Character 'The Villager' uses colors outside the locked Art Bible palette: SK-03, #8A5A3A, #5F3A22, #AC7550, H-01, #221A16, H-02, #8D8A85, W-07, #D9CFB8, W-07, #C9C1AC, HAT, #3F3227. | Approve these as intentional character accents or map them to Art Bible swatches. | yes |
| QA-012 | suggestion | — | palette_drift | Character 'The Conductor' uses colors outside the locked Art Bible palette: SK-05, #A5734C, #6F4A2C, #C08E66, H-01, #221A16, W-08, #8E8B62, W-08, #9B7B3E, W-08, #6F6D4C. | Approve these as intentional character accents or map them to Art Bible swatches. | yes |
| QA-013 | major | 1 | prompt_missing_character | Panel 1 prompt omits locked visual tokens for 'Arjun Young'. | Include the canonical visual_tokens for every visible character. | no |
| QA-014 | minor | 1 | prompt_palette | Panel 1 prompt contains none of the locked Art Bible palette values. | Include at least the key palette anchors. | no |
| QA-015 | major | 2 | prompt_missing_character | Panel 2 prompt omits locked visual tokens for 'Arjun Young'. | Include the canonical visual_tokens for every visible character. | no |
| QA-016 | major | 2 | prompt_missing_character | Panel 2 prompt omits locked visual tokens for 'The Figure'. | Include the canonical visual_tokens for every visible character. | no |
| QA-017 | minor | 2 | prompt_spatial_continuity | Panel 2 prompt does not identify the locked environment 'Surki Halt Village Station Platform'. | Include the environment visual tokens and layout. | no |
| QA-018 | minor | 2 | prompt_palette | Panel 2 prompt contains none of the locked Art Bible palette values. | Include at least the key palette anchors. | no |
| QA-019 | major | 3 | prompt_missing_character | Panel 3 prompt omits locked visual tokens for 'Arjun Young'. | Include the canonical visual_tokens for every visible character. | no |
| QA-020 | major | 3 | prompt_missing_character | Panel 3 prompt omits locked visual tokens for 'Weary Passenger'. | Include the canonical visual_tokens for every visible character. | no |
| QA-021 | minor | 3 | prompt_palette | Panel 3 prompt contains none of the locked Art Bible palette values. | Include at least the key palette anchors. | no |
| QA-022 | major | 4 | prompt_missing_character | Panel 4 prompt omits locked visual tokens for 'Arjun Young'. | Include the canonical visual_tokens for every visible character. | no |
| QA-023 | major | 4 | prompt_missing_character | Panel 4 prompt omits locked visual tokens for 'The Figure'. | Include the canonical visual_tokens for every visible character. | no |
| QA-024 | minor | 4 | prompt_spatial_continuity | Panel 4 prompt does not identify the locked environment 'Old Bridge Over Dried Riverbed'. | Include the environment visual tokens and layout. | no |
| QA-025 | minor | 4 | prompt_palette | Panel 4 prompt contains none of the locked Art Bible palette values. | Include at least the key palette anchors. | no |
| QA-026 | major | 5 | prompt_missing_character | Panel 5 prompt omits locked visual tokens for 'Arjun Young'. | Include the canonical visual_tokens for every visible character. | no |
| QA-027 | major | 5 | prompt_missing_character | Panel 5 prompt omits locked visual tokens for 'Weary Passenger'. | Include the canonical visual_tokens for every visible character. | no |
| QA-028 | minor | 5 | prompt_palette | Panel 5 prompt contains none of the locked Art Bible palette values. | Include at least the key palette anchors. | no |
| QA-029 | major | 6 | prompt_missing_character | Panel 6 prompt omits locked visual tokens for 'Arjun Young'. | Include the canonical visual_tokens for every visible character. | no |
| QA-030 | major | 6 | prompt_missing_character | Panel 6 prompt omits locked visual tokens for 'Weary Passenger'. | Include the canonical visual_tokens for every visible character. | no |
| QA-031 | major | 6 | prompt_missing_character | Panel 6 prompt omits locked visual tokens for 'The Figure'. | Include the canonical visual_tokens for every visible character. | no |
| QA-032 | minor | 6 | prompt_palette | Panel 6 prompt contains none of the locked Art Bible palette values. | Include at least the key palette anchors. | no |
| QA-033 | major | 7 | prompt_missing_character | Panel 7 prompt omits locked visual tokens for 'Arjun Young'. | Include the canonical visual_tokens for every visible character. | no |
| QA-034 | major | 7 | prompt_missing_character | Panel 7 prompt omits locked visual tokens for 'Weary Passenger'. | Include the canonical visual_tokens for every visible character. | no |
| QA-035 | major | 7 | prompt_missing_character | Panel 7 prompt omits locked visual tokens for 'The Conductor'. | Include the canonical visual_tokens for every visible character. | no |
| QA-036 | major | 7 | prompt_missing_character | Panel 7 prompt omits locked visual tokens for 'The Figure'. | Include the canonical visual_tokens for every visible character. | no |
| QA-037 | minor | 7 | prompt_spatial_continuity | Panel 7 prompt does not identify the locked environment 'Train Compartment'. | Include the environment visual tokens and layout. | no |
| QA-038 | minor | 7 | prompt_palette | Panel 7 prompt contains none of the locked Art Bible palette values. | Include at least the key palette anchors. | no |
| QA-039 | major | 8 | prompt_missing_character | Panel 8 prompt omits locked visual tokens for 'Arjun Young'. | Include the canonical visual_tokens for every visible character. | no |
| QA-040 | minor | 8 | prompt_spatial_continuity | Panel 8 prompt does not identify the locked environment 'Train Compartment'. | Include the environment visual tokens and layout. | no |
| QA-041 | minor | 8 | prompt_palette | Panel 8 prompt contains none of the locked Art Bible palette values. | Include at least the key palette anchors. | no |
| QA-042 | major | 9 | prompt_missing_character | Panel 9 prompt omits locked visual tokens for 'Arjun Young'. | Include the canonical visual_tokens for every visible character. | no |
| QA-043 | minor | 9 | prompt_spatial_continuity | Panel 9 prompt does not identify the locked environment 'Surki Halt Village Station Platform'. | Include the environment visual tokens and layout. | no |
| QA-044 | minor | 9 | prompt_palette | Panel 9 prompt contains none of the locked Art Bible palette values. | Include at least the key palette anchors. | no |
| QA-045 | major | 10 | prompt_missing_character | Panel 10 prompt omits locked visual tokens for 'Arjun Young'. | Include the canonical visual_tokens for every visible character. | no |
| QA-046 | major | 10 | prompt_missing_character | Panel 10 prompt omits locked visual tokens for 'The Figure'. | Include the canonical visual_tokens for every visible character. | no |
| QA-047 | minor | 10 | prompt_spatial_continuity | Panel 10 prompt does not identify the locked environment 'Surki Halt Village Station Platform'. | Include the environment visual tokens and layout. | no |
| QA-048 | minor | 10 | prompt_palette | Panel 10 prompt contains none of the locked Art Bible palette values. | Include at least the key palette anchors. | no |
| QA-049 | major | 11 | prompt_missing_character | Panel 11 prompt omits locked visual tokens for 'Arjun Young'. | Include the canonical visual_tokens for every visible character. | no |
| QA-050 | major | 11 | prompt_missing_character | Panel 11 prompt omits locked visual tokens for 'Arjun Elder'. | Include the canonical visual_tokens for every visible character. | no |
| QA-051 | major | 11 | prompt_missing_character | Panel 11 prompt omits locked visual tokens for 'The Figure'. | Include the canonical visual_tokens for every visible character. | no |
| QA-052 | minor | 11 | prompt_spatial_continuity | Panel 11 prompt does not identify the locked environment 'Surki Halt Village Station Platform'. | Include the environment visual tokens and layout. | no |
| QA-053 | minor | 11 | prompt_palette | Panel 11 prompt contains none of the locked Art Bible palette values. | Include at least the key palette anchors. | no |
| QA-054 | major | 12 | prompt_missing_character | Panel 12 prompt omits locked visual tokens for 'Arjun Young'. | Include the canonical visual_tokens for every visible character. | no |
| QA-055 | major | 12 | prompt_missing_character | Panel 12 prompt omits locked visual tokens for 'Arjun Elder'. | Include the canonical visual_tokens for every visible character. | no |
| QA-056 | minor | 12 | prompt_palette | Panel 12 prompt contains none of the locked Art Bible palette values. | Include at least the key palette anchors. | no |
| QA-057 | minor | 13 | prompt_spatial_continuity | Panel 13 prompt does not identify the locked environment 'The Void'. | Include the environment visual tokens and layout. | no |
| QA-058 | minor | 13 | prompt_palette | Panel 13 prompt contains none of the locked Art Bible palette values. | Include at least the key palette anchors. | no |
| QA-059 | major | 14 | prompt_missing_character | Panel 14 prompt omits locked visual tokens for 'Arjun Young'. | Include the canonical visual_tokens for every visible character. | no |
| QA-060 | major | 14 | prompt_missing_character | Panel 14 prompt omits locked visual tokens for 'Arjun Elder'. | Include the canonical visual_tokens for every visible character. | no |
| QA-061 | minor | 14 | prompt_spatial_continuity | Panel 14 prompt does not identify the locked environment 'The White Room'. | Include the environment visual tokens and layout. | no |
| QA-062 | minor | 14 | prompt_palette | Panel 14 prompt contains none of the locked Art Bible palette values. | Include at least the key palette anchors. | no |
| QA-063 | major | 15 | prompt_missing_character | Panel 15 prompt omits locked visual tokens for 'Arjun Young'. | Include the canonical visual_tokens for every visible character. | no |
| QA-064 | major | 15 | prompt_missing_character | Panel 15 prompt omits locked visual tokens for 'The Villager'. | Include the canonical visual_tokens for every visible character. | no |
| QA-065 | minor | 15 | prompt_spatial_continuity | Panel 15 prompt does not identify the locked environment 'The Village Square Night'. | Include the environment visual tokens and layout. | no |
| QA-066 | minor | 15 | prompt_palette | Panel 15 prompt contains none of the locked Art Bible palette values. | Include at least the key palette anchors. | no |
| QA-067 | major | 16 | prompt_missing_character | Panel 16 prompt omits locked visual tokens for 'Arjun Young'. | Include the canonical visual_tokens for every visible character. | no |
| QA-068 | major | 16 | prompt_missing_character | Panel 16 prompt omits locked visual tokens for 'The Villager'. | Include the canonical visual_tokens for every visible character. | no |
| QA-069 | minor | 16 | prompt_spatial_continuity | Panel 16 prompt does not identify the locked environment 'The Void'. | Include the environment visual tokens and layout. | no |
| QA-070 | minor | 16 | prompt_palette | Panel 16 prompt contains none of the locked Art Bible palette values. | Include at least the key palette anchors. | no |
| QA-071 | major | 17 | prompt_missing_character | Panel 17 prompt omits locked visual tokens for 'Arjun Young'. | Include the canonical visual_tokens for every visible character. | no |
| QA-072 | major | 17 | prompt_missing_character | Panel 17 prompt omits locked visual tokens for 'The Villager'. | Include the canonical visual_tokens for every visible character. | no |
| QA-073 | minor | 17 | prompt_spatial_continuity | Panel 17 prompt does not identify the locked environment 'The Village Square Night'. | Include the environment visual tokens and layout. | no |
| QA-074 | minor | 17 | prompt_palette | Panel 17 prompt contains none of the locked Art Bible palette values. | Include at least the key palette anchors. | no |
| QA-075 | major | 18 | prompt_missing_character | Panel 18 prompt omits locked visual tokens for 'Arjun Young'. | Include the canonical visual_tokens for every visible character. | no |
| QA-076 | major | 18 | prompt_missing_character | Panel 18 prompt omits locked visual tokens for 'The Villager'. | Include the canonical visual_tokens for every visible character. | no |
| QA-077 | minor | 18 | prompt_spatial_continuity | Panel 18 prompt does not identify the locked environment 'The Village Square Night'. | Include the environment visual tokens and layout. | no |
| QA-078 | minor | 18 | prompt_palette | Panel 18 prompt contains none of the locked Art Bible palette values. | Include at least the key palette anchors. | no |
| QA-079 | critical | 19 | prompt_lettering | Panel 19 prompt contains lettering or dialogue instructions. | Remove bubbles, captions, SFX, and text; keep lettering in the canonical script only. | no |
| QA-080 | minor | 19 | prompt_spatial_continuity | Panel 19 prompt does not identify the locked environment 'The Void'. | Include the environment visual tokens and layout. | no |
| QA-081 | minor | 19 | prompt_palette | Panel 19 prompt contains none of the locked Art Bible palette values. | Include at least the key palette anchors. | no |
| QA-082 | major | 20 | prompt_missing_character | Panel 20 prompt omits locked visual tokens for 'Arjun Young'. | Include the canonical visual_tokens for every visible character. | no |
| QA-083 | major | 20 | prompt_missing_character | Panel 20 prompt omits locked visual tokens for 'The Figure'. | Include the canonical visual_tokens for every visible character. | no |
| QA-084 | minor | 20 | prompt_spatial_continuity | Panel 20 prompt does not identify the locked environment 'The Dusk Platform Bench'. | Include the environment visual tokens and layout. | no |
| QA-085 | minor | 20 | prompt_palette | Panel 20 prompt contains none of the locked Art Bible palette values. | Include at least the key palette anchors. | no |
| QA-086 | major | 10 | Spatial | Shot list specifies AXIS-2 (village axis: Arjun screen-left, Villager screen-right, lantern frame-center-left) for an ENV-STN-01 platform panel, but AXIS-2 is locked to village geometry; AXIS-1 is the train/platform axis. | Use AXIS-1 for Panel 10 (train frame-left, bench frame-right, Figure facing screen-left). Do not apply village axis to platform geometry without a continuity review (CR). | no |
| QA-087 | major | 10 | Continuity | Beat specifies Figure 'sits on the bench, facing away' while shot list indicates P-STAND; RULE OF STILLNESS requires fixed seated silhouette (bench seat 0.45 m, hat crown 1.28 m, no motion lines) across platform appearances. | Keep Figure seated on the bench (not standing), facing screen-left toward Arjun per AXIS-1. If narrative requires 'facing away,' show the back of the head while retaining bench seat and hat crown 1.28 m. | no |
| QA-088 | major | 4 | Continuity | Figure stands on the embankment under the streetlamp, but CHAR-FIG-00 and RULE OF STILLNESS establish a fixed seated silhouette (bench seat 0.45 m, hat crown 1.28 m, no motion lines) across all platform appearances. Panel 4 is ENV-BRG-01, so not strictly bound by bench coordinates, but the posture change is unexplained. | Depict Figure seated on a bench or object on the embankment, maintaining hat crown 1.28 m and zero motion lines; or file a CR approving standing for Panel 4 only. | no |
| QA-089 | major | 5 | Lighting | Beat mentions 'flicker of motion ... in the wash of the lantern,' but light state is LT-DAWN (diffuse, shadowless, 3 percent contrast, no lantern source). | Either add LT-LANTERN as a practical source outside the window, or change narrative to 'wash of dawn light' to resolve to a single resolved light state. | no |
| QA-090 | major | 5 | Continuity | Shot list lists PROP-NBK-01 NBK-S3 (figure sketches), but those sketches first appear in Panel 8. Panel 5 should show a closed or blank notebook. | Use NBK-S1-CLOSED or NBK-S2-OPEN-BLANK in Panel 5; reserve NBK-S3 for Panel 8. | no |
| QA-091 | major | 5 | Continuity | Shot list lists PROP-PHO-01 PHO-S1 (in pleat), but Panel 3 had the photo drawn/held open (S3). Unless returned to the pleat off-panel, it should be PHO-S4-TUCKED-AWAY. | Use PHO-S4-TUCKED-AWAY in Panel 5, or add a beat showing the photo returned to the sari pleat. | no |
| QA-092 | major | 8 | Continuity | Beat describes footprints outside the window, but shot list gives no window state for Panel 8 (only W-CLEAR + W-CROW). Without a clear window state, the exterior footprints may not read through the glass. | Add PROP-WIN-01 W-CLEAR (or W-GRIME) so the platform and GR-DEW-FTS footprints are visible through the glass. | no |
| QA-093 | major | 12 | Continuity | Shot list lists PROP-NBK-01 NBK-S2 (open blank), but beat says pages show the repeated phrase 11 times (NBK-S5-PHRASE). | Use NBK-S5-PHRASE in Panel 12. | no |
| QA-094 | minor | 12 | Spatial | CHAR-CROWD-01 placed inside a 1.95 m x 1.90 m compartment is physically cramped; the compartment has two berths and a corridor, not space for a full crowd. | Limit crowd to corridor/doorway silhouettes only (1-2 figures max); do not fill the compartment interior with full bodies. | no |
| QA-095 | major | 14 | Spatial | Shot list says AXIS-2 (mirrored) for ENV-RM-01 interior, but AXIS-2 is village-specific; the white room is a non-village interior space. | Use a neutral interior axis or omit the AXIS tag for Panel 14. | no |
| QA-096 | minor | 15 | Style | Shot list says ST-s2 to s3 within one panel, but BIBLE-MAIN assigns ST-s2 to Panels 14-15 and ST-s3 to 16-20. | Treat Panel 15 as ST-s2 with a ST-s3 lighting accent, or file a CR for a split-state panel with clear justification. | no |
| QA-097 | major | 16 | Continuity | Shot list says ENV-VOID-01 (ground), but ENV-VOID-01 has no geometry, no ground, and no camera; it is a field with no ground plane and no cast shadow. | Remove '(ground)'; treat as a prop insert on the void field with no ground plane and no cast shadow, per the environment's locked notes. | no |
| QA-098 | minor | 19 | Lettering | Beat lists a speech bubble 'The page remembers' with no speaker; CR-003 already flags this as balloon without owner forbidden. | Recast as a caption in Libre Baskerville Italic per CR-003; no speech bubble without an owner. | yes |
| QA-099 | minor | 5 | Style | Shot list says ST-s0 to s1, but BIBLE-MAIN assigns ST-s0 to Panels 1-9 (excluding Panel 8 tail). Panel 5 should be ST-s0. | Keep Panel 5 ST-s0; begin ST-s1 at Panel 8 final beat as per bible, or file a CR. | no |
| QA-100 | major | — | Spatial | Panel assembly table and detailed shot list disagree on axis for Panel 10 (table: AXIS-1; text: AXIS-2). Panel 14 and 20 use AXIS-2 for non-village spaces, creating inconsistency across the production script. | Standardize: Panel 10 = AXIS-1; Panel 14 = neutral interior axis; Panel 20 = AXIS-2 is acceptable by analogy (two figures on a bench) but note it departs from strict village definition. Document the call in continuity log. | yes |
