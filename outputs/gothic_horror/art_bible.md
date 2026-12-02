# Art Bible

**Style ID:** `STYLE-GOTHIC-EU-01`

## Overall Direction

Gothic European horror. Painterly-ink hybrid: fully resolved drawing under a soft oil glaze. Everything rendered as if lit by one dying flame in a stone room. Depth from value collapse, not detail. Background falls to CRYPTINK within 4 metres. No glossy 3D, no cel shading, no anime line reduction, no flat vector, no photoreal skin pore detail.

## Visual References

- Burgundian illuminated Hours (Rohan Master, Très Riches Heures night scenes) for candle logic
- Dürer Knight, Death and the Devil for silhouette weight
- Caspar David Friedrich Abbey in the Oakwood for architectural dread
- Piranesi Carceri for depth stacking
- Odilon Redon charcoal for mist
- Zdzisław Beksiński only for the void in ENV-04, never for figures

## Linework & Rendering

Brush-nib ink, variable weight 0.6pt→3.2pt at 1600px page width. Heaviest line always contact shadow (form meets ground or overlap); lightest lines interior texture. All lines broken, never closed uniformly. Gaps 20-30% perimeter on cloth and stone. Rock/stone edges: chisel-flat with chipped micro-notches. Cloth edges: dry-brush fray. Metal edges: single clean highlight line plus one broken shadow line. Crosshatching only in darkest 15% value range; spacing irregular, direction follows form. No pure black outline. Outline colour CRYPTINK or SLATE.

## Color Palette

`P01 VOID #06060A`, `P02 CRYPTINK #101019`, `P03 SLATE #1B2030`, `P04 BRUISE #2E2440`, `P05 COLDSTONE #39404F`, `P06 GRAVEMOSS #3B4436`, `P07 ASH #8A8C90`, `P08 WRAITHPALLOR #B7BEC9`, `P09 BONE #C8C1AF`, `P10 VELLUM #E7DFCC`, `P11 FLAMECORE #FFF4D6`, `P12 CANDLEGOLD #E2A94F`, `P13 CORRUPTGOLD #B27A1F`, `P14 OXBLOOD #4A1119`, `P15 ARTERIAL #7E1622`, `P16 RUST #6B3A22`, `P17 VERDIGRIS #2F5D52`, `P18 COBALT #1C3A6B`, `P19 SILVER #A7AEBB`, `P20 SILVERSPEC #E9EEF4`

## Lighting Rules

- Chiaroscuro only. One dominant key per panel from locked sources. Ambient fill forbidden; bounce faked with single P04 glaze at 12%.
- Shadow value floor is CRYPTINK, never #000000. Only P01 VOID is pure black, only outside panel art (vignette/blackout).
- Cast shadows hard-edged within 1.5m of source, soft beyond. Edge softness is distance cue, never decorative.
- Every figure carries contact shadow ellipse at ground plane, 40% opacity, P02.
- Undercostume occlusion: no white gaps in armpits, under jaw, under plate. Fill with P02.
- Wraith (CH-03) and Hollow (CH-05) cast NO cast shadow. Only Aldric's shadow misbehaves (FX-01).
- Locked light sources only: LIGHT-01 corona, LIGHT-02 votives, LIGHT-03 candelabra, LIGHT-04 moon shaft, LIGHT-05 sigil underlight (P3-4), LIGHT-06 arrow-loop (ENV-02), LIGHT-07 mirror bounce (ENV-03).

## Shadow & Highlight Rules

- Chiaroscuro only with single dominant key per panel
- Shadow floor CRYPTINK (P02), never pure black
- Contact shadow ellipses 40% opacity P02 under all figures
- Cast shadows hard within 1.5m, soft beyond
- No ambient fill; P04 glaze at 12% for bounce
- Wraith and Hollow cast no shadows
- Aldric's shadow lags 0.4s and faces wrong way in P4 (FX-01)

## Environmental Atmosphere

Palest mist, ground-hugging, 0.2-0.6m depth, never waist-high (FX-02). Air particulate: 40-80 dust motes per panel, single-pixel, P10 at 60%. Stone always damp - 5% specular sheen on all upward-facing stone. No dry environments. WRAITH-TRAIL variant: 55cm tall, 5-7 tendrils from CH-03 truncation.

## Camera & Composition Conventions

- CAM-01 WIDE SYMMETRICAL: 24mm, camera 1.5m, centred on coffin axis. Panels 1,2.
- CAM-02 LOW HEROIC: 35mm, camera 0.6m, up-angle ≤20°. Panel 3.
- CAM-03 EYE-LEVEL TWO-SHOT: 50mm, camera 1.65m. Panel 4.
- CAM-04 HIGH COLLAPSE: 28mm, camera 3.2m, down 45°. Panel 5.
- CAM-05 THRESHOLD POV: 40mm, from Aldric's eyeline 1.78m, arch framing 30%. Panel 2.
- Framing law: never crop head at eyeline; never place horizon above top third except CAM-04. Vanishing point always inside frame.

- Symmetry for ritual, asymmetry for hero. Aldric only element off-axis in ritual shots.
- Figures occupy 55-70% panel height. Architecture ≥40% panel area every panel.
- Coffin/altar on vertical centre line in CAM-01/02; doorway on left third line.
- 12% dead negative space in darkest corner every panel reserved for captions.
- Reading path: light → face → hands → weapon. Hands drawn at second-largest scale after faces.
- Panels bleed off three sides maximum; only Panel 5 bleeds fully.

## Typography & Lettering

Display/SFX: Angular blackletter-adjacent (Cinzel Decorative/UnifrakturCook class). All caps, 1.18 line height, hand-inked edge with 0.5px OXBLOOD inner shadow. Caption: Italic old-style serif (IM Fell English Italic/EB Garamond Italic). VELLUM #E7DFCC on 70% VOID→transparent gradient plate. 2 lines max, upper-left, 26% page width, first line 1pt larger. No caption box border. Dialogue: Same serif, roman, BONE letters. 3 lines max, 14-20 words max per bubble. Bubble shape: Angular six-sided shard, corners clipped 30%, hairline 0.75pt SILVER border, CRYPTINK fill 92%, tail straight taper never curve. Warning speech: double border. Inner monologue: Same shard, dashed hairline, italic, WRAITHPALLOR letters. Whisper/off-panel: Letters 70% opacity, no bubble, CANDLEGOLD. Panel 5 whisper: dead negative space bottom-right, 44pt, letterspaced +40. Rules: Never letterspace body copy. Never justify. Never hyphenate. Punctuation outside quote.

- Shard bubbles only (angular six-sided, clipped corners)
- Captions ≤2 lines, VELLUM on VOID gradient, upper-left
- Dialogue: BONE letters, roman, 3 lines max
- Warning speech: double border shard
- Inner monologue: dashed border, italic, WRAITHPALLOR
- Whisper: 70% opacity, no bubble, CANDLEGOLD
- SFX: Angular blackletter, OXBLOOD inner shadow
- Punctuation outside quotes
- No letterspacing body copy, no justification, no hyphenation

## Negative Visual Instructions

- No pure #000000 in panel art
- No glossy 3D, cel shading, anime line reduction, flat vector, photoreal pores
- No helm/cape/long clean hair/glowing veins/horns/bare chest/two-handed sword grip on Aldric
- No youthful/hood/crown/bare arms/black eyes/glowing eyes/right-hand staff on Elowen
- No legs/feet/jawbone/teeth/eyeballs/weapon/wings/tail/extra arms on Wraith
- No visible faces/individual marks/weapons/levitation on Choir
- No eyes/open mouth/colour/specular/outside mirror/sword on Hollow
- No CH-06 figure ever
- No more than 4 cantors ever
- No architecture <40% panel area
- No caption >2 lines
- No round balloons
- No letterspaced body copy
- No justified/hyphenated text
