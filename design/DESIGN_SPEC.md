# Beetbox design specification
Reference canvas 402 x 874 pt (Dynamic Island iPhone), PNG at 3x. All values in points. `screens/build_screens.py` regenerates every screen from the real assets and the app's own texts (`ios/tools/strings_*.txt`). Asset names: `assets/CONTRACT.md`.

**Idea: after-hours vegetable garden.** Sculpted clay vegetables in a real raised bed. The band is the interface: no pads, no sliders, no waveforms. The interface around it is quiet cream clay, one beet-coloured action per screen.

## 1 Tokens
| Token | Light | Dark | Use |
|---|---|---|---|
| canvas | #FFF6E6 | #15183A | page background |
| surface | #FFFFFF | #232858 | cards, round buttons, tab bar |
| sunken | #F5E6CB | #1B1F4B | fields, wheel band, menu buttons |
| line | #EBD7B5 | #343A72 | 4 pt clay edge below cards, hairlines |
| ink | #3B2320 | #FFF6E6 | text (13.5:1 on canvas) |
| inkSoft | #7A5A50 | #C3BEE4 | secondary text (5.7:1) |
| beet / beetShade | #B0184F / #7C0E37 | #E8467F / #A62457 | the one main action / its edge |
| link | #B0184F | #FF8DB2 | links, active tab, settings icons |
| leaf | #23804A | #7BD095 | ticks, switches |
| sprout | #B6E36A | same | water button, "watch an ad" button. Text on it is always soil |
| corn | #FFC933 | same | Pro card. Text on it is always soil |
| soil / cream | #3B2320 / #FFF6E6 | same | everything that lies on the picture |

White on dark-mode beet is 3.7:1: only at 19 pt semibold or larger. The stage does not change with light and dark mode, its gardens have their own light.
Spacing 4, 8, 12, 14, 18, 20, 30. Side margin 20. Radius: card 24, garden card 28, button 22, sheet 32, field 18.

## 2 Type
DynaPuff for titles, buttons, names (complete for de, fr, es, lv, pl, pt). SF Pro for sentences.
| Style | Font | Size | Where |
|---|---|---|---|
| Page title | DynaPuff Bold | 32 | home pages, paywall |
| Sheet title | DynaPuff Bold | 26 | sheets |
| Garden name on card | DynaPuff Bold | 25 | garden cards |
| Stage title | DynaPuff Bold | 20, cream on a soil capsule (62 %, padding 16 x 4). Not on the bare sky: cream on the morning sky is only 1.4:1 | stage |
| Button | DynaPuff SemiBold | 19 | all big buttons |
| Mix name | DynaPuff SemiBold | 18 | list |
| Hint | DynaPuff Medium | 16 | bubble on the stage |
| Body / secondary | SF Pro | 17 / 16 | sentences |
| Small print | SF Pro | 13 | renewal rule, dates |
All sizes scale with Dynamic Type. Names shrink to 70 % before they are cut.

## 3 Components
* **Clay button** 56 high, radius 22, 5 pt edge below in the shade colour. Pressed: moves 4 pt down into its edge, 0.1 s ease out. Kinds: beet, leaf (sprout), plain (surface). Disabled 45 %.
* **Round button** 44, on the stage 50, water 60. Icon 52 % of the size. Pressed: scale 0.92, spring 0.2 / 0.6.
* **Card** surface, radius 24, 4 pt edge in `line`. No blur, no glass.
* **Seed packet** 46 x 62, 2 pt gap, eight in one row, so all seeds are always visible. Behind the row lies one tray: soil at 60 %, 6 pt wider and 7 to 9 pt higher than the packets, radius 18. Without it faded packets drown in the grass. The eight dots at the bottom are the rhythm of the role. Planted: 45 % opacity, 6 pt lower, leaf badge. Locked: 45 %, soil badge with lock.
* **Hint bubble** cream capsule, 117 pt from the top, one sentence.
* **Hole menu** four 44 pt buttons with labels, surface, radius 26, above the vegetable, closes after 8 s.
* **Banner slot** 320 x 50, reserved height 66 above the tab bar, 24 pt away from any button. Only in My mixes and Diary.
* **Icons** 24 pt grid, 2.3 pt round strokes, one 32 % tone. Template images.

## 4 The stage
Back to front: sky, back, mid, bed, per hole (hole_back, vegetable, hole_front), front planks, interface. Back row four holes at scale 0.72, front row three at 0.95, in `stage.json`. Vegetables pass in front of the back board and overlap a little: a crowd, not a row.
The feet stand 10 pt inside the pit, `hole_front` covers them. Nothing of a vegetable is drawn below `clipY`.

| Moment | Motion |
|---|---|
| Seed planted | seed falls 0.25 s ease in, 9 soil crumbs, sprout 1 to 3 until the bar, trembling before it |
| Pop | scale 0 to 1 in 2 beats, one overshoot of about 12 %, crumbs, one note |
| Singing | hop and sway on the beat, body language per role (Core `Motion`), leaves 0.1 to 0.3 beats late |
| Mouth | `smile` at rest, `a` loud, `o` round or low, `m` quiet consonants. Change without crossfade |
| Eyes | blink 0.18 s (half, closed, half), happy on the drop, in a combo and when touched. Onion shuts them on loud notes |
| Tap | squash 16 %, wiggle, decays in 0.5 s, before the music answers |
| Alone | others fade to 35 to 42 % |
| Hide | sinks 150 pt behind the lip, spring, eyes closed |
| Harvest | flies up with one turn, 0.8 s, happy |
| Water | can glides over the bed 2.2 s, everybody ducks 4 bars, last beat still, jump of 46 pt on the drop |
| Combo | rays turn 9 degrees per second, fireflies, common dance for 4 bars, diary card from the top |
| Tilt | layers shift by `parallax` pt |
Reduce Motion: no hops, sway, rays, parallax. Mouths, blinks and a 35 % pulse stay. Nothing flashes faster than 3 times a second.

## 5 Characters
| | Role | Personality | Morning | Night | Greenhouse |
|---|---|---|---|---|---|
| Beet | drums | proud leader, twig sticks | straw hat | headlamp | round neon glasses, light sticks |
| Peas | shakers | three siblings: dreamer, joker, show-off | hat, daisy, bow | bobble hats | star, round and heart glasses |
| Carrot | bass | too cool, plays a trowel | gingham scarf | striped scarf | square shades |
| Onion | voice | all feelings, real lashes, peel like a skirt | daisy | ear muffs | bow and glowing pearls |
| Corn | bells | overexcited, husk cape, kernels light up | sweatband | string of lamps | star glasses |
| Aubergine | chords | asleep on its feet | sleep mask | night cap | round amber glasses |
| Chili | lead | short temper, flame-shaped quiff | headband | striped scarf | goggles |
| Mushroom | odd sounds | puzzled, unequal eyes, acorn shakers | snail passenger | lantern | glowing spots |
Rules for new pictures: never line them up as portraits, never as heads on blank bodies, no headphones-and-hoodie look, always in soil.

## 6 Screens
| PNG | State and layout |
|---|---|
| `01_first_seed` | first start: empty bed, hint, Beet packet pulses 1.0 to 1.12. Record, water, save, clear at 50 % |
| `02_stage_morning` `03_stage_night` `04_stage_greenhouse` | full band. Top bar y 63, tools y 706, tray y 778 |
| `05_stage_solo` | Beet alone, menu open |
| `06_stage_water` | build-up, everybody ducks |
| `07_combo_found` | show and diary card |
| `08_gardens` (+ dark) | three cards 362 x 200, gap 18, badge top right. Shade behind the words runs from the bottom left corner (soil 86 %) to nothing at 58 % of the width, so the faces on the right stay bright. Not a shade across the whole bottom |
| `09_my_mixes` (+ dark) | rows 96 high, banner slot |
| `10_diary` (+ dark) | 3 x 3 pages, unknown pages show "?" |
| `11_diary_page` | found: recipe and "Hear it again". Not found: riddle and "Go and look" |
| `12_record_sheet` `13_recording` `14_film_ready` | length (30, 45 or 60 s), film or sound; while recording only mark and ring remain |
| `15_age_question` `16_grown_up_check` | neutral, no hint why; Continue disabled until the wheel moved |
| `17_paywall` (+ dark) | band picture 250 high, close button from the first second, yearly preselected and named |
| `18_settings` | Pro card hidden for the group under 16 |
| `19_visit_greenhouse` | one ad for 24 hours, or Pro |
| `20_save_mix` | name is prefilled |
| `21_empty_mixes` `22_garden_quiet` | empty and error state |
| `23_night_free` | Night Soil in the free version, three locked packets |

## 7 Accessibility
Touch areas 44 pt or more (packets 46 x 62). Every vegetable is one element: name, role, tune, state; actions next tune, alone, hide, harvest. Colour is never the only sign (badges, labels). Text over pictures always on a shade, a bubble or with a shadow.
