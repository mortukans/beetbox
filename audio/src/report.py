"""Writes MEASUREMENTS.md and the loop list in SCORE.md from the measured json files"""
import sys, os, json, statistics as st; HERE = os.path.dirname(os.path.abspath(__file__)); R = HERE + '/../'
r, d, v, e, J = [json.load(open(p)) for p in (R + 'build/measure.json', R + 'build/demo.json', R + 'build/verify.json', R + 'build/export.json', R + 'loops.json')]
L = {k: x for k, x in r.items() if 'seam' in x}; o = []; w = o.append; roles = 'beet peas carrot onion corn aubergine chili mushroom'.split()
rng_ = lambda k, c: '%.1f … %.1f' % (min(x[k] for i, x in L.items() if f'.{c}.' in i), max(x[k] for i, x in L.items() if f'.{c}.' in i))
w('# Measurements\n\nEverything here is measured by `src/measure.py` and `src/verify.py`. Nobody has listened to this music yet: it was composed and mixed by numbers and pictures.\n')
w(f"""## Pass / fail
| Check | Result |
|---|---|
| Loop length | {sum(x['ok'] for x in L.values())} of 72 exact; decoded CAF files bit-identical to the 16 bit master, `pakt` table says valid = loop length, priming 0 |
| Seam | {sum(x['seam'] <= max(-50, x['seam_ref']) for x in L.values())} of 72 pass. Test: a 24-pole predictor trained on the last 68 ms predicts the first 3 samples of the loop. Pass = error below −50 dBFS, or not above the same error at the other three bar lines (hats, shakers and gated snares are noise, unpredictable everywhere). {sum(x['seam'] <= -50 for x in L.values())} loops pass the strict −50 dBFS, the other {sum(x['seam'] > -50 for x in L.values())} ({', '.join(k for k, x in L.items() if x['seam'] > -50)}) by comparison with their own bar lines |
| DC | worst {max(x['dc'] for x in L.values()):.0f} dBFS before 16 bit rounding |
| Loudness meter | own BS.1770 meter against ffmpeg `ebur128` on all delivered loops: at most {v['ebur_max']:.2f} LU apart |
| Schema, events, duplicates | {'no problems' if not v['problems'] else v['problems']} |
| Score | 0 notes outside the scale of the moment, 0 semitone or minor-ninth clashes longer than 1.6 steps between any two of the melodic characters (bass, voice including its low octave, arp, lead, pad chords; all pairs of variations, `src/clash.py`). Colour notes that the pad chord itself contains are allowed. Tuned percussion and pea pips are not in this check |
| Size | {v['mb']:.1f} MB for 72 loops, 6 watering layers, {len(J['ui'])} UI sounds |
""")
w('## Per role (range over 9 loops)\n| Role | LUFS | True peak dBTP | Crest dB | Side/mid dB | Written note found within 40 cents |\n|---|---|---|---|---|---|')
for c in roles: t = [x['tuned'] for i, x in L.items() if f'.{c}.' in i and x['tuned'] is not None]; w(f"| {c} | {rng_('lufs', c)} | {rng_('tp', c)} | {rng_('crest', c)} | {'mono' if c in ('beet', 'carrot') else rng_('width', c)} | {'%.0f %% (worst loop %.0f %%)' % (100 * st.mean(t), 100 * min(t)) if t else 'n/a'} |")
w("""
The brief asked for about −20 LUFS per loop. A hat as loud as a kick is not a mix, so −20 is the drums' value and the others sit below it by role; the sum of seven is what matters.
"Tuned" below 100 % comes from glides (talking carrot, wobble bass, bow-legged solo), sleepy pad bends, and 16th notes shorter than the analysis window; steady notes measure 0-8 cents off, the deliberately detuned pads up to about 25.
""")
w('## Random gardens\n| Garden | Combinations | Highest true peak | Median peak of 7 | Over 0 dBFS without limiter | Loudness of 7 (min, median, max LUFS) |\n|---|---|---|---|---|---|')
for g in ('morning', 'night', 'greenhouse'): c = r['combo.' + g]; w(f"| {g} | {c['n']} | {c['tp_max']:+.1f} | {c['peak7_med']:.1f} | {100 * c['over0']:.0f} % | {c['lufs7_min']:.1f}, {c['lufs7']:.1f}, {c['lufs7_max']:.1f} |")
w(f"\nHalf of the combinations have 7 characters, the rest 2 to 7. So a limiter is needed for a full garden, and it only has to catch about {max(r['combo.' + g]['tp_max'] for g in ('morning', 'night', 'greenhouse')) + 1:.0f} dB. Without any limiter a fixed gain of {J['master']['no_limiter_gain_db']} dB keeps every measured combination below −1 dBTP.\n")
B = '20-60 60-120 120-250 250-500 500-1k 1-2k 2-4k 4-8k 8-16k'.split(); REF = [-2.8, 3.2, 1.2, .2, -1.3, -3.3, -5.8, -7.8, -10.8]; REFN = [-2.8, 3.2, 1.2, .2, -1.3, -3.3, -7.8, -11.8, -15.8]
w('## Spectral balance of random full mixes (dB per octave band, relative to the mean of 60 Hz-2 kHz)\n| | ' + ' | '.join(B) + ' |\n|' + '---|' * 10)
import numpy as np
for g in ('morning', 'night', 'greenhouse'): b = np.array(r['combo.' + g]['bands']); b = b - b[1:6].mean(); w(f'| {g} | ' + ' | '.join(f'{x:.1f}' for x in b) + ' |')
w('| guide curve, pop / synthwave | ' + ' | '.join(map(str, REF)) + ' |\n| guide curve, lo-fi | ' + ' | '.join(map(str, REFN)) + ' |')
w('\nThe guide curves are my working assumption of what such records look like, from general mixing knowledge. They were not measured from reference tracks.\n')
sys.path.insert(0, HERE); from measure import masking; M = masking()
w('## Masking in the full garden of eight\nFirst number: the 1/3-octave band where the role stands best against the sum of the other seven, and by how much. Second: the share of its energy in bands where it is no more than 3 dB below that sum.\n\n| Role | morning | night | greenhouse |\n|---|---|---|---|')
for c in roles: w(f'| {c} | ' + ' | '.join(f"{M[f'{g}.{c}']['best_hz']:.0f} Hz {M[f'{g}.{c}']['above']:+.0f} dB, {100 * M[f'{g}.{c}']['free']:.0f} %" for g in ('morning', 'night', 'greenhouse')) + ' |')
w('\nWeakest spot: greenhouse 500 Hz to 2 kHz, where voice, lead, pad and percussion share the room. Different rhythm slots and panning help there, frequency separation alone does not.\n')
w('## Timing\n| Loops with clear attacks | Median distance from the swung grid | Spread (MAD) |\n|---|---|---|')
for g in ('morning', 'night', 'greenhouse'): a = [x for i, x in L.items() if i.startswith(g) and x['onset'] is not None]; w(f"| {g} ({len(a)}) | {st.median(x['onset'] for x in a):+.0f} ms | {st.median(x['onset_mad'] for x in a):.0f} ms |")
w('\nNight is late on purpose: snare +11 to +14 ms, everything else +2 to +10 ms with 4-7 ms of human spread. Odd 16ths come 0.14 step (morning, 57 %) and 0.22 step (night, 61 %) late; greenhouse is straight.\n')
w('## Demo mixes\n| Demo | Seconds | LUFS | True peak | Peak to loudness | Deepest limiting |\n|---|---|---|---|---|---|')
for k, x in d.items(): w(f"| {k} | {x['sec']:.1f} | {x['lufs']:.1f} | {x['tp']:.1f} | {x['plr']:.1f} dB | {x['gr']:.1f} dB |")
w("""
## What was changed in each round, and why
1. **First render.** Every loop had the right length and key, but peaks were wild: hats 26-31 dB crest, a vinyl tick at +5 dBTP, random gardens up to +7.5 dBTP, 74-84 % of them over full scale. The mix was dark: 2-4 kHz was 9 dB below 500 Hz-1 kHz.
2. **Peaks, brightness, timing.** All targets 2 dB lower. A soft clipper plus look-ahead limiter per loop with a ceiling per role. Upper voice formants raised, lead and arp low-shelved and opened, kick +2.5 dB below 75 Hz. Shakers peaked 27 ms after the beat because of their slow attack: they now start early. Notes on step 1 can no longer start before sample 0.
3. **Voice, harmony.** The spectrogram showed Onion as three or four lonely partials, because at 500-900 Hz the harmonics are too far apart to draw a vowel. The tune is now carried an octave lower, the written octave is a halo, and formant movement is visible. Breath noises halved. `clash.py` found 17 semitone or minor-ninth clashes (voice A flat over pad G, D over C sharp, walking bass G under A flat and others): pad voicings and melodies rewritten. A last check that also counts the new low octave found two more (C against the D flat of C7b9), fixed as well. Vinyl hiss −9 dB. Pad bends shortened so chords settle in 70 ms.
4. **Width, harshness, levels.** Crickets and brush swirl made night 4-8 kHz 8 dB too strong: crickets −4 dB, brushes −5 dB shelf. Side signal above 250 Hz raised by role (+1 to +4.6 dB), full mixes moved from about −12 to −10 dB side/mid. Watering layers 3 to 4.5 dB lower, so the limiter does less at the drop. Night kick longer.
5. **Greenhouse.** The masking table showed corn and mushroom fully covered. Arps 1 and 2 moved up an octave (now 2-4 kHz), mushroom +2.2 dB. Dither removed: it cost file size and the material does not need it.

Pictures of every loop: `pictures/morning_all.png`, `night_all.png`, `greenhouse_all.png`, `demos.png` (coloured bar on top = mouth: red a, blue o, grey m, yellow smile).
""")
w('## All loops\n| Loop | LUFS | dBTP | Crest | Seam dBFS (bar lines) | Centroid Hz | Tonal energy on scale notes |\n|---|---|---|---|---|---|---|')
for k, x in L.items(): w(f"| {k} | {x['lufs']:.1f} | {x['tp']:.1f} | {x['crest']:.1f} | {x['seam']:.0f} ({x['seam_ref']:.0f}) | {x['cen']:.0f} | {'' if x['chroma'] is None else '%.0f %%' % (100 * x['chroma'])} |")
w('\nScale share: bass and low voices score lower because overtones are counted too, and the 5th and 7th overtone of a note are often outside the key (C sharp above an A, for example). That is how any real bass behaves. The written notes themselves are 100 % in the scale.')
open(R + 'MEASUREMENTS.md', 'w').write('\n'.join(o) + '\n')
s = open(R + 'SCORE.md').read().split('## The 72 loops')[0].rstrip() + '\n\n## The 72 loops\n'
s += '\n'.join(f"\n**{G['name']}**\n\n| Character | 1 | 2 | 3 |\n|---|---|---|---|\n" + '\n'.join('| ' + c + ' | ' + ' | '.join(m['title'] for m in G['loops'] if m['character'] == c) + ' |' for c in roles) for G in J['gardens']) + '\n'
s += '''
## Ideas behind the third loops
* Beet: mouth drums with a lip roll (morning), heartbeat, brushes and slippers going upstairs (night), a tuned tom melody (greenhouse).
* Peas: three heads pass "pips" to each other, a cricket trio in three pitches, a lawn sprinkler that springs back across the stereo field.
* Carrot: talks in vowels, plays a sliding upright solo, wobbles in 8ths, triplet-like threes and quarters.
* Onion: sobs up to a high note and sniffs twice, sings a lullaby over its own humming, a power ballad with a held top note.
* Corn: popcorn that gets denser each bar, a music box that sticks and is wound up again, falling crystals in groups of 5, 7, 6 and 9.
* Aubergine: snores in tune (rattle in on beats 1-2, whistle out on beat 3), snores under the moon, backwards swells.
* Chili: a tantrum that speeds up, explodes, lets off steam and ends in three innocent notes; too hot to sleep; a kettle that boils over.
* Mushroom: boings, a cuckoo and frogs; an owl that is answered by frogs; a robot frog with lasers.

Call and response: Chili 1 speaks on beats 1-2, Onion 1 answers on beats 3-4 in Morning Bed. In Night Soil Chili 1 fills bars 1 and 3, Onion enters in the middle of each bar.
The watering build uses the note every garden may hold over all its chords (C, G, E), stops one beat early, and one drop of water falls into the silence.
UI sounds are pitched on D, the only note that belongs to all three keys.
'''
open(R + 'SCORE.md', 'w').write(s)
