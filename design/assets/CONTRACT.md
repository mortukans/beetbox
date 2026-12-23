# Beetbox asset contract (design -> iOS). v1.1, 23 Dec 2026. Where the first part and "v1.1 additions" differ (hole scales), v1.1 counts
Names here are fixed. New files may be added, none will be renamed. `READY.txt` appears when everything exists.
All files are PNG, sRGB, straight alpha. File base name == image name in the asset catalog (all names are globally unique).

## Ids
gardens `morning` `night` `greenhouse`
characters `beet` `pea` `carrot` `onion` `corn` `aubergine` `chili` `mushroom`

## Characters: `characters/<garden>/<garden>_<character>_<layer>.png`
Outfit and light of the garden are baked in, so there is one full set per garden. **Read `rig.json`, do not hard-code layers**; it is
data-driven because the pea pod has three heads, the corn has lit kernels and so on.
Design canvas of every character: **160 x 220 pt, origin top left, y down**, pixels = 4 per pt. PNGs are trimmed; `frame` says where they sit on the canvas.
```
rig.json
{ "version":1, "canvas":{"w":160,"h":220,"pxPerPt":4},
  "groundY":196,                     // soil line on the canvas: this y sits on the hole centre
  "characters": { "beet": {
     "color":"#B0184F", "glow":"#FF5C93",
     "body_pivot":[80,196],          // squash, stretch, bounce, sway of the whole character
     "gardens": { "morning": {
        "layers":[ {"id":"leaves","image":"morning_beet_leaves","z":10,"pivot":[80,84],"frame":[x,y,w,h],"parent":"body","motion":"sway"}, ... ],
        "faces":[ {"id":"main","parent":"body","z":40,
                   "eyes": {"open":{"image":..,"frame":[..]},"half":..,"closed":..,"happy":..},
                   "mouth":{"a":..,"o":..,"m":..,"smile":..}} ] } } } } }
```
Layer ids used: `glow` (z 0, blend plusLighter/screen, opacity 0…1 with level), `leaves`, `body`, `arm_l`, `arm_r`, `prop`, `outfit`, `head_1…3` (pea), `peel_l/peel_r` (onion),
`lit_1…lit_4` (corn, additive, one per arpeggio step). Not every character has every layer. `parent` is another layer id: a child moves with its parent.
`motion`: `body` | `sway` (leaves: lag 0.12 beat behind the body) | `drum_l` `drum_r` (rotate about the pivot) | `bob` | `nod` | `lit` | `static`; amplitude in `amp` (degrees or pt).
Face layers are drawn exactly on top of the body in the body's transform. Always show exactly one eye image and one mouth image per face.
Mouth mapping: silence `smile`; loud vowel `a`; round or low `o`; closed or quiet consonant `m`.

## Stage: `stage.json`, `backgrounds/<garden>/`
Reference screen 402 x 874 pt, layers back to front: `<garden>_sky`, `<garden>_back`, `<garden>_mid`, `<garden>_bed` (soil surface), then holes and characters, then `<garden>_front` (planks and foreground plants).
Each layer has `frame` in reference points and `parallax` (pt of shift for 1.0 of tilt/drag) in `stage.json`. Bottom edge is anchored to the bottom of the screen; the sky is taller than the screen so that small and large phones are covered.
Seven holes: back row 4 (indexes 0-3, scale 0.80), front row 3 (4-6, scale 1.06), positions in `stage.json`. Draw order: holes 0-3 with characters, then 4-6.
Per hole: `<garden>_hole_back` under the character, `<garden>_hole_front` above it (the soil lip that hides the cut bottom). Clip the character below the lip line given as `clipY`.

## Growth and seeds
`sprout_1` `sprout_2` `sprout_3` (canvas 160 x 220, pivot 80,196) · `seed_<character>` (28 x 28 pt) · `packet_<character>` (92 x 124 pt, no text; shown at 46 x 62 in the tray) · `packet_back` · `watering_can` (120 x 100 pt)

## Particles `particles/`
`fx_note_1…4` `fx_leaf_1…3` `fx_firefly` `fx_drop` `fx_tear` `fx_steam` `fx_spark` `fx_soil_1…3` `fx_ray` (each about 24 x 24 pt at 4 px per pt; notes and sparks are white-cream, tint with `.colorMultiply`)

## Other
`garden_card_<garden>` (362 x 200 pt) · `diary_<combo_id>` nine pressed-leaf pages (150 x 190 pt; ids `morning_1…3`, `night_1…3`, `greenhouse_1…3`) · `diary_unknown` · `empty_mixes` `empty_diary` `error_garden` · `paywall_band` · `beetbox_mark` (video mark) ·
`AppIcon-1024.png` `AppIcon-1024-dark.png` `AppIcon-1024-tinted.png` (opaque) · `icons/<name>.svg` + `icons/<name>@3x.png` (template, 24 pt):
`play stop record share water shake solo mute harvest variation diary mixes garden settings lock unlock close back add done trash rename restore terms privacy mail star ad video audio globe volume info chevron warning grownup next`
Fonts in `design/fonts`. Colours in `colors.json`.

---
# v1.1 additions (nothing above changed its name)
* Characters are drawn exactly as before: canvas origin at (hole.x - 80*scale, hole.y - 196*scale). The frames in `rig.json` already contain the 10 pt by which the feet stand inside the pit.
  Frames may start above y 0 or reach below y 220, that is intended.
* `motion` in `rig.json` uses only `sway drum_l drum_r bob nod lit glow body static`. `amp` is set on purpose per layer (carrot plucks 7 degrees, chili shakes its fists 12, onion raises its hand 14).
* Every layer also has `"blend"`: `normal`, `add` (lit_*) or `screen` (glow).
* `stage.json`: `{"gardens": {"morning": {"layers": [{"id","image","frame","parallax"}], "holes": [{"index","x","y","scale","clipY"}], "hole": {"back": {"image","frame"}, "front": {"image","frame"}}}}, "sprites": {name: {"w","h"}}}`.
  `hole.back.frame` and `hole.front.frame` are in hole space: (0,0) is the hole centre, unit = pt at scale 1. Multiply by the hole's scale.
  Scales are now 0.72 (back row) and 0.95 (front row) so that arms and leaves of neighbours do not collide. Read them, do not hard-code.
* `sprites` lists the size in pt of every loose picture (seeds, packets, particles, can). `fx_ray` is 52 x 380 pt, bright at its lower end.
* `sprout_1..3` are full 160 x 220 canvases.
