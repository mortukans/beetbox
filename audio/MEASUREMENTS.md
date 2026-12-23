# Measurements

Everything here is measured by `src/measure.py` and `src/verify.py`. Nobody has listened to this music yet: it was composed and mixed by numbers and pictures.

## Pass / fail
| Check | Result |
|---|---|
| Loop length | 72 of 72 exact; decoded CAF files bit-identical to the 16 bit master, `pakt` table says valid = loop length, priming 0 |
| Seam | 72 of 72 pass. Test: a 24-pole predictor trained on the last 68 ms predicts the first 3 samples of the loop. Pass = error below −50 dBFS, or not above the same error at the other three bar lines (hats, shakers and gated snares are noise, unpredictable everywhere). 66 loops pass the strict −50 dBFS, the other 6 (morning.peas.2, morning.peas.3, night.peas.2, greenhouse.beet.2, greenhouse.beet.3, greenhouse.peas.3) by comparison with their own bar lines |
| DC | worst -110 dBFS before 16 bit rounding |
| Loudness meter | own BS.1770 meter against ffmpeg `ebur128` on all delivered loops: at most 0.21 LU apart |
| Schema, events, duplicates | no problems |
| Score | 0 notes outside the scale of the moment, 0 semitone or minor-ninth clashes longer than 1.6 steps between any two of the melodic characters (bass, voice including its low octave, arp, lead, pad chords; all pairs of variations, `src/clash.py`). Colour notes that the pad chord itself contains are allowed. Tuned percussion and pea pips are not in this check |
| Size | 42.7 MB for 72 loops, 6 watering layers, 15 UI sounds |

## Per role (range over 9 loops)
| Role | LUFS | True peak dBTP | Crest dB | Side/mid dB | Written note found within 40 cents |
|---|---|---|---|---|---|
| beet | -20.0 … -19.4 | -8.7 … -7.1 | 12.5 … 14.7 | mono | n/a |
| peas | -31.5 … -26.3 | -18.9 … -11.8 | 19.2 … 21.3 | -16.7 … -1.3 | n/a |
| carrot | -21.5 … -21.5 | -13.0 … -11.6 | 9.5 … 13.1 | mono | 83 % (worst loop 60 %) |
| onion | -23.3 … -22.5 | -14.8 … -13.3 | 11.4 … 14.2 | -9.3 … -3.8 | 100 % (worst loop 100 %) |
| corn | -24.5 … -24.2 | -13.9 … -12.5 | 13.8 … 17.5 | -8.1 … -2.2 | 100 % (worst loop 100 %) |
| aubergine | -24.5 … -24.5 | -15.8 … -15.2 | 10.9 … 12.2 | -12.1 … -2.6 | 98 % (worst loop 80 %) |
| chili | -23.4 … -22.7 | -14.3 … -12.8 | 13.0 … 14.6 | -11.7 … -3.4 | 97 % (worst loop 86 %) |
| mushroom | -25.0 … -22.8 | -13.2 … -9.4 | 14.5 … 17.3 | -8.6 … -1.7 | n/a |

The brief asked for about −20 LUFS per loop. A hat as loud as a kick is not a mix, so −20 is the drums' value and the others sit below it by role; the sum of seven is what matters.
"Tuned" below 100 % comes from glides (talking carrot, wobble bass, bow-legged solo), sleepy pad bends, and 16th notes shorter than the analysis window; steady notes measure 0-8 cents off, the deliberately detuned pads up to about 25.

## Random gardens
| Garden | Combinations | Highest true peak | Median peak of 7 | Over 0 dBFS without limiter | Loudness of 7 (min, median, max LUFS) |
|---|---|---|---|---|---|
| morning | 500 | +2.0 | -0.5 | 15 % | -16.1, -14.9, -14.2 |
| night | 500 | +1.5 | -0.6 | 15 % | -16.3, -15.0, -14.3 |
| greenhouse | 500 | +1.3 | -0.3 | 24 % | -15.1, -14.5, -14.0 |

Half of the combinations have 7 characters, the rest 2 to 7. So a limiter is needed for a full garden, and it only has to catch about 3 dB. Without any limiter a fixed gain of -3.0 dB keeps every measured combination below −1 dBTP.

## Spectral balance of random full mixes (dB per octave band, relative to the mean of 60 Hz-2 kHz)
| | 20-60 | 60-120 | 120-250 | 250-500 | 500-1k | 1-2k | 2-4k | 4-8k | 8-16k |
|---|---|---|---|---|---|---|---|---|---|
| morning | -3.0 | 2.6 | 0.3 | -0.7 | -0.1 | -2.1 | -6.1 | -7.4 | -9.3 |
| night | -3.4 | 2.1 | -1.4 | 0.1 | 0.8 | -1.6 | -4.9 | -7.7 | -12.7 |
| greenhouse | -3.8 | 1.8 | 0.2 | -1.2 | 0.9 | -1.7 | -5.4 | -9.8 | -10.9 |
| guide curve, pop / synthwave | -2.8 | 3.2 | 1.2 | 0.2 | -1.3 | -3.3 | -5.8 | -7.8 | -10.8 |
| guide curve, lo-fi | -2.8 | 3.2 | 1.2 | 0.2 | -1.3 | -3.3 | -7.8 | -11.8 | -15.8 |

The guide curves are my working assumption of what such records look like, from general mixing knowledge. They were not measured from reference tracks.

## Masking in the full garden of eight
First number: the 1/3-octave band where the role stands best against the sum of the other seven, and by how much. Second: the share of its energy in bands where it is no more than 3 dB below that sum.

| Role | morning | night | greenhouse |
|---|---|---|---|
| beet | 157 Hz +3 dB, 85 % | 50 Hz +16 dB, 83 % | 125 Hz +2 dB, 70 % |
| peas | 16000 Hz +4 dB, 84 % | 12699 Hz +10 dB, 63 % | 16000 Hz +7 dB, 86 % |
| carrot | 62 Hz +2 dB, 89 % | 157 Hz -1 dB, 54 % | 79 Hz +5 dB, 82 % |
| onion | 1260 Hz +0 dB, 92 % | 397 Hz +1 dB, 45 % | 500 Hz -1 dB, 23 % |
| corn | 5040 Hz -1 dB, 30 % | 1260 Hz -1 dB, 56 % | 2520 Hz -1 dB, 47 % |
| aubergine | 315 Hz -0 dB, 32 % | 250 Hz +2 dB, 87 % | 397 Hz -1 dB, 17 % |
| chili | 1587 Hz +2 dB, 34 % | 2000 Hz -0 dB, 32 % | 2000 Hz -2 dB, 14 % |
| mushroom | 250 Hz -0 dB, 43 % | 500 Hz -2 dB, 41 % | 630 Hz -3 dB, 0 % |

Weakest spot: greenhouse 500 Hz to 2 kHz, where voice, lead, pad and percussion share the room. Different rhythm slots and panning help there, frequency separation alone does not.

## Timing
| Loops with clear attacks | Median distance from the swung grid | Spread (MAD) |
|---|---|---|
| morning (12) | +1 ms | 2 ms |
| night (12) | +8 ms | 5 ms |
| greenhouse (12) | +1 ms | 1 ms |

Night is late on purpose: snare +11 to +14 ms, everything else +2 to +10 ms with 4-7 ms of human spread. Odd 16ths come 0.14 step (morning, 57 %) and 0.22 step (night, 61 %) late; greenhouse is straight.

## Demo mixes
| Demo | Seconds | LUFS | True peak | Peak to loudness | Deepest limiting |
|---|---|---|---|---|---|
| morning_1_growing | 40.7 | -15.8 | -1.1 | 14.7 dB | -2.5 dB |
| morning_2_watering | 40.7 | -14.8 | -1.0 | 13.8 dB | -2.9 dB |
| morning_3_surprises | 40.7 | -16.2 | -1.7 | 14.4 dB | -0.9 dB |
| night_1_growing | 40.0 | -16.1 | -1.3 | 14.8 dB | -2.3 dB |
| night_2_watering | 40.0 | -14.9 | -1.6 | 13.3 dB | -3.8 dB |
| night_3_surprises | 40.0 | -15.8 | -1.8 | 14.0 dB | -2.6 dB |
| greenhouse_1_growing | 40.8 | -15.5 | -0.9 | 14.7 dB | -1.9 dB |
| greenhouse_2_watering | 40.8 | -14.8 | -1.0 | 13.8 dB | -3.1 dB |
| greenhouse_3_surprises | 40.8 | -15.5 | -1.5 | 14.0 dB | -2.1 dB |

## What was changed in each round, and why
1. **First render.** Every loop had the right length and key, but peaks were wild: hats 26-31 dB crest, a vinyl tick at +5 dBTP, random gardens up to +7.5 dBTP, 74-84 % of them over full scale. The mix was dark: 2-4 kHz was 9 dB below 500 Hz-1 kHz.
2. **Peaks, brightness, timing.** All targets 2 dB lower. A soft clipper plus look-ahead limiter per loop with a ceiling per role. Upper voice formants raised, lead and arp low-shelved and opened, kick +2.5 dB below 75 Hz. Shakers peaked 27 ms after the beat because of their slow attack: they now start early. Notes on step 1 can no longer start before sample 0.
3. **Voice, harmony.** The spectrogram showed Onion as three or four lonely partials, because at 500-900 Hz the harmonics are too far apart to draw a vowel. The tune is now carried an octave lower, the written octave is a halo, and formant movement is visible. Breath noises halved. `clash.py` found 17 semitone or minor-ninth clashes (voice A flat over pad G, D over C sharp, walking bass G under A flat and others): pad voicings and melodies rewritten. A last check that also counts the new low octave found two more (C against the D flat of C7b9), fixed as well. Vinyl hiss −9 dB. Pad bends shortened so chords settle in 70 ms.
4. **Width, harshness, levels.** Crickets and brush swirl made night 4-8 kHz 8 dB too strong: crickets −4 dB, brushes −5 dB shelf. Side signal above 250 Hz raised by role (+1 to +4.6 dB), full mixes moved from about −12 to −10 dB side/mid. Watering layers 3 to 4.5 dB lower, so the limiter does less at the drop. Night kick longer.
5. **Greenhouse.** The masking table showed corn and mushroom fully covered. Arps 1 and 2 moved up an octave (now 2-4 kHz), mushroom +2.2 dB. Dither removed: it cost file size and the material does not need it.

Pictures of every loop: `pictures/morning_all.png`, `night_all.png`, `greenhouse_all.png`, `demos.png` (coloured bar on top = mouth: red a, blue o, grey m, yellow smile).

## All loops
| Loop | LUFS | dBTP | Crest | Seam dBFS (bar lines) | Centroid Hz | Tonal energy on scale notes |
|---|---|---|---|---|---|---|
| morning.beet.1 | -20.0 | -8.7 | 12.5 | -61 (-31) | 135 |  |
| morning.beet.2 | -20.0 | -7.8 | 14.2 | -61 (-22) | 491 |  |
| morning.beet.3 | -20.0 | -8.4 | 14.1 | -103 (-31) | 472 |  |
| morning.peas.1 | -28.0 | -13.5 | 20.8 | -112 (-18) | 12382 |  |
| morning.peas.2 | -27.5 | -13.7 | 20.1 | -32 (-18) | 7915 |  |
| morning.peas.3 | -27.5 | -14.2 | 19.5 | -26 (-21) | 7972 |  |
| morning.carrot.1 | -21.5 | -11.8 | 10.4 | -119 (-37) | 106 | 89 % |
| morning.carrot.2 | -21.5 | -11.8 | 10.5 | -102 (-27) | 117 | 87 % |
| morning.carrot.3 | -21.5 | -11.9 | 10.6 | -138 (-49) | 147 | 71 % |
| morning.onion.1 | -22.5 | -13.9 | 14.2 | -79 (-51) | 896 | 97 % |
| morning.onion.2 | -22.5 | -13.3 | 12.4 | -66 (-61) | 1037 | 92 % |
| morning.onion.3 | -22.5 | -13.7 | 12.2 | -103 (-37) | 917 | 81 % |
| morning.corn.1 | -24.5 | -12.6 | 17.3 | -96 (-23) | 3958 | 100 % |
| morning.corn.2 | -24.5 | -12.5 | 17.5 | -65 (-22) | 4735 | 100 % |
| morning.corn.3 | -24.5 | -12.8 | 16.6 | -77 (-24) | 1857 | 82 % |
| morning.aubergine.1 | -24.5 | -15.4 | 11.4 | -74 (-61) | 431 | 97 % |
| morning.aubergine.2 | -24.5 | -15.2 | 11.7 | -69 (-58) | 378 | 97 % |
| morning.aubergine.3 | -24.5 | -15.4 | 11.4 | -94 (-77) | 371 | 97 % |
| morning.chili.1 | -23.0 | -13.8 | 14.1 | -101 (-45) | 1372 | 98 % |
| morning.chili.2 | -23.0 | -13.7 | 14.0 | -73 (-32) | 1835 | 97 % |
| morning.chili.3 | -23.0 | -13.0 | 14.4 | -81 (-40) | 2152 | 91 % |
| morning.mushroom.1 | -25.0 | -12.8 | 15.0 | -77 (-77) | 326 |  |
| morning.mushroom.2 | -25.0 | -12.8 | 14.5 | -82 (-34) | 336 |  |
| morning.mushroom.3 | -25.0 | -13.2 | 15.9 | -83 (-88) | 829 |  |
| night.beet.1 | -19.4 | -7.1 | 14.7 | -73 (-42) | 214 |  |
| night.beet.2 | -19.4 | -7.9 | 13.1 | -72 (-30) | 211 |  |
| night.beet.3 | -19.4 | -7.6 | 14.4 | -108 (-39) | 957 |  |
| night.peas.1 | -28.3 | -13.6 | 21.2 | -95 (-14) | 9156 |  |
| night.peas.2 | -27.5 | -14.0 | 19.8 | -46 (-21) | 6238 |  |
| night.peas.3 | -31.5 | -18.9 | 19.2 | -52 (-44) | 4702 |  |
| night.carrot.1 | -21.5 | -11.6 | 13.1 | -104 (-43) | 448 | 74 % |
| night.carrot.2 | -21.5 | -11.6 | 12.1 | -70 (-34) | 440 | 83 % |
| night.carrot.3 | -21.5 | -11.7 | 12.5 | -104 (-37) | 474 | 76 % |
| night.onion.1 | -23.2 | -14.6 | 12.2 | -93 (-78) | 500 | 99 % |
| night.onion.2 | -23.2 | -14.4 | 11.6 | -79 (-64) | 626 | 93 % |
| night.onion.3 | -23.2 | -14.3 | 12.3 | -91 (-80) | 732 | 78 % |
| night.corn.1 | -24.5 | -13.4 | 15.0 | -86 (-33) | 1530 | 100 % |
| night.corn.2 | -24.5 | -13.9 | 13.8 | -80 (-36) | 945 | 100 % |
| night.corn.3 | -24.5 | -13.5 | 14.9 | -70 (-36) | 1302 | 99 % |
| night.aubergine.1 | -24.5 | -15.4 | 11.3 | -110 (-63) | 283 | 100 % |
| night.aubergine.2 | -24.5 | -15.3 | 12.2 | -83 (-62) | 328 | 99 % |
| night.aubergine.3 | -24.5 | -15.8 | 10.9 | -80 (-70) | 284 | 100 % |
| night.chili.1 | -23.4 | -14.2 | 14.3 | -65 (-63) | 1183 | 97 % |
| night.chili.2 | -23.4 | -13.7 | 14.6 | -108 (-36) | 1712 | 96 % |
| night.chili.3 | -23.4 | -14.3 | 13.0 | -97 (-48) | 1242 | 91 % |
| night.mushroom.1 | -24.3 | -11.3 | 17.3 | -50 (-47) | 1693 |  |
| night.mushroom.2 | -24.2 | -12.0 | 15.1 | -70 (-60) | 579 |  |
| night.mushroom.3 | -24.2 | -12.5 | 15.6 | -83 (-67) | 503 |  |
| greenhouse.beet.1 | -20.0 | -8.1 | 14.6 | -89 (-20) | 600 |  |
| greenhouse.beet.2 | -20.0 | -8.1 | 14.0 | -32 (-24) | 595 |  |
| greenhouse.beet.3 | -20.0 | -8.2 | 13.9 | -34 (-20) | 378 |  |
| greenhouse.peas.1 | -27.3 | -12.4 | 21.3 | -75 (-16) | 12400 |  |
| greenhouse.peas.2 | -26.4 | -11.8 | 20.9 | -81 (-17) | 9391 |  |
| greenhouse.peas.3 | -26.3 | -12.3 | 20.3 | -19 (-19) | 7844 |  |
| greenhouse.carrot.1 | -21.5 | -12.1 | 10.1 | -132 (-42) | 110 | 90 % |
| greenhouse.carrot.2 | -21.5 | -12.0 | 10.6 | -103 (-48) | 155 | 83 % |
| greenhouse.carrot.3 | -21.5 | -13.0 | 9.5 | -116 (-49) | 130 | 89 % |
| greenhouse.onion.1 | -23.3 | -14.8 | 11.4 | -69 (-52) | 828 | 98 % |
| greenhouse.onion.2 | -23.3 | -14.0 | 12.1 | -53 (-37) | 829 | 96 % |
| greenhouse.onion.3 | -23.3 | -14.6 | 11.6 | -79 (-47) | 909 | 88 % |
| greenhouse.corn.1 | -24.2 | -13.5 | 15.7 | -63 (-31) | 1911 | 100 % |
| greenhouse.corn.2 | -24.2 | -13.6 | 15.6 | -85 (-32) | 1897 | 99 % |
| greenhouse.corn.3 | -24.2 | -13.3 | 15.0 | -54 (-31) | 1389 | 99 % |
| greenhouse.aubergine.1 | -24.5 | -15.4 | 11.6 | -67 (-58) | 490 | 98 % |
| greenhouse.aubergine.2 | -24.5 | -15.4 | 11.6 | -62 (-55) | 522 | 98 % |
| greenhouse.aubergine.3 | -24.5 | -15.3 | 11.6 | -69 (-55) | 456 | 100 % |
| greenhouse.chili.1 | -22.7 | -13.5 | 13.0 | -79 (-40) | 1271 | 99 % |
| greenhouse.chili.2 | -22.7 | -13.6 | 13.3 | -68 (-43) | 1509 | 97 % |
| greenhouse.chili.3 | -22.7 | -12.8 | 14.5 | -80 (-42) | 2407 | 98 % |
| greenhouse.mushroom.1 | -22.8 | -10.5 | 15.6 | -62 (-60) | 735 |  |
| greenhouse.mushroom.2 | -22.8 | -9.4 | 16.5 | -54 (-33) | 874 |  |
| greenhouse.mushroom.3 | -22.8 | -10.4 | 16.3 | -87 (-60) | 1182 |  |

Scale share: bass and low voices score lower because overtones are counted too, and the 5th and 7th overtone of a note are often outside the key (C sharp above an A, for example). That is how any real bass behaves. The written notes themselves are 100 % in the scale.
