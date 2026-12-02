# Continuity Report

**Result:** FAIL

**Summary:** 100 finding(s): 5 critical, 50 major, 39 minor, 0 info, 6 suggestion; 73 auto-fixed.

| ID | Severity | Panel | Category | Description | Correction | Human approval |
| :---: | :--- | :---: | :--- | :--- | :--- | :---: |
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
| QA-080 | minor | 19 | prompt_spatial_continuity | Panel 19 prompt does not identify the locked environment 'The Void'. | Include the environment visual tokens and layout. | no |
| QA-081 | minor | 19 | prompt_palette | Panel 19 prompt contains none of the locked Art Bible palette values. | Include at least the key palette anchors. | no |
| QA-082 | major | 20 | prompt_missing_character | Panel 20 prompt omits locked visual tokens for 'Arjun Young'. | Include the canonical visual_tokens for every visible character. | no |
| QA-083 | major | 20 | prompt_missing_character | Panel 20 prompt omits locked visual tokens for 'The Figure'. | Include the canonical visual_tokens for every visible character. | no |
| QA-084 | minor | 20 | prompt_spatial_continuity | Panel 20 prompt does not identify the locked environment 'The Dusk Platform Bench'. | Include the environment visual tokens and layout. | no |
| QA-085 | minor | 20 | prompt_palette | Panel 20 prompt contains none of the locked Art Bible palette values. | Include at least the key palette anchors. | no |
