# Beetbox audio contract (v1, stable: names and fields below will not change)

Rebuild everything from source with `src/build_all.sh`. Bundle `loops/`, `fx/`, `ui/`, `loops.json`; leave out `demo/`, `pictures/`, `src/`, `build/`.

## Gardens
| id | store name | tempo | samples per loop (4 bars, 44.1 kHz) | samples per beat | swing |
|---|---|---|---|---|---|
| `morning` | Morning Bed | 112 | 378000 | 23625 | 57 % (16ths) |
| `night` | Night Soil | **84** (brief said 82) | 504000 | 31500 | 61 % |
| `greenhouse` | Greenhouse | 100 | 423360 | 26460 | 50 % |

84 instead of 82 BPM on purpose: at 82 four bars are 516292.68 samples. At 112 / 84 / 100 a beat, a bar and a loop are
all whole numbers of samples, so the transport can do integer arithmetic only. Beat = 1/16 loop, bar = 1/4 loop.

## Characters (id = file name stem)
`beet` drums · `peas` hats · `carrot` bass · `onion` voice · `corn` arp · `aubergine` pad · `chili` lead · `mushroom` perc

## Files
* `loops/<garden>/<character>_<n>.caf`, n = 1, 2, 3 — ALAC 16 bit, 44.1 kHz. 72 files. Every file of a garden decodes to exactly
  the same number of samples. Position 0 is the downbeat of bar 1. Tails are already wrapped into the loop start:
  play with `.loops`, no crossfade at the seam. Fade in/out about 10 ms when a character starts or stops in mid-loop.
* Every loop is **stereo** (beet and carrot are dual mono, which costs ALAC almost nothing). So all player nodes share one
  format, and there is no pan-law question about how a mono node is upmixed.
* `fx/<garden>_build.caf`, `fx/<garden>_drop.caf` — stereo, exactly one loop (4 bars) long, one-shot. Watering: start `build`
  on a bar line, start `drop` exactly one loop length later. In its last beat the build is silent except for one falling water drop.
  Optional but strongly recommended on the band bus: high-pass sweep 20 Hz → 500 Hz (exponential) across the build,
  band volume to 0 for the last beat (samples `loop - beat ..< loop`), everything back to flat at the drop.
* `ui/<name>.caf` one-shots: `sprout_1`, `sprout_2`, `sprout_3` (rotate), `pull` (swipe down into soil), `unpull` (back up),
  `harvest` (swipe up, removed), `water` (can pours, about 1.6 s), `next` (tap: next variation), `solo`,
  `record_start`, `record_stop`, `combo_morning`, `combo_night`, `combo_greenhouse` (shimmer in the garden's key), `unlock`.
* `loops.json` — all metadata, see below. `demo/*.m4a` is for people, do not bundle it.

## Mixing in the app
Levels are already mixed: play every loop at volume 1.0. Band bus → limiter (AUPeakLimiter, attack 5 ms, release 60 ms,
pre-gain from `master.pre_gain_db`) → output. Measured peaks are in MEASUREMENTS.md.
After decoding, assert `buffer.frameLength == samples_per_loop`; if an OS version ever decodes padding, trim to that value.

The limiter is required: a full garden peaks up to about +2 dBTP. If the limiter cannot be used, set the band to `master.no_limiter_gain_db`.
Memory: one garden as float32 stereo buffers is 24 loops, 73 MB (morning), 97 MB (night), 81 MB (greenhouse). Loading only the 8 loops that are
in use plus the next variation of each planted character needs a third to two thirds of that. Load one garden at a time.
Solo and mute: fade over 20 ms, never stop a player, so that everything stays in phase.
Some loops have attacks that begin a few ms before the bar line (shakers). They sit at the end of the file, this is intended.

## loops.json schema
```json
{
  "version": 1,
  "sample_rate": 44100,
  "steps_per_bar": 16, "bars": 4, "beats": 16,
  "master": {"pre_gain_db": 0.0, "ceiling_dbtp": -1.0, "no_limiter_gain_db": -3.0},
  "gardens": [{
    "id": "morning", "name": "Morning Bed", "tempo": 112, "samples_per_loop": 378000, "samples_per_beat": 23625,
    "duration": 8.571429, "swing": 0.57, "key": "F major",
    "chords": [{"beat": 0, "name": "Bbmaj9"}],
    "fx": {"build": "fx/morning_build.caf", "drop": "fx/morning_drop.caf"},
    "loops": [{
      "id": "morning.beet.1",
      "character": "beet", "variation": 1, "role": "drums",
      "title": "Four on the floor",
      "file": "loops/morning/beet_1.caf", "channels": 2,
      "lufs": -18.0, "true_peak_dbtp": -6.0,
      "energy":   [16 numbers 0…1],
      "energy64": [64 numbers 0…1],
      "sings": false,
      "mouth": [{"t": 0.0, "d": 0.21, "shape": "o", "open": 0.8, "note": 60}],
      "hits":  [{"t": 0.0, "v": 0.9, "kind": "kick"}]
    }]
  }],
  "ui": [{"id": "sprout_1", "file": "ui/sprout_1.caf", "duration": 0.62, "channels": 2, "samples": 27342}]
}
```
* `energy`: one value per beat of the whole loop (16 beats). `energy64`: one per 16th step. Both normalised per loop, perceptual
  (square-root of RMS), good for bounce and glow.
* `mouth`: for every loop, sorted by `t`, never overlapping. `t` and `d` in seconds from the loop start (`t + d` may exceed the duration for a note
  held over the seam: wrap it). `shape` is one of `a`, `o`, `m`, `smile`. `open` 0…1. Between events the mouth rests closed (`m`, or the character's idle).
  `sings: true` means the shapes are the real sung vowels; `false` means they are derived from the played notes.
  `note` is the MIDI number of the top voice, or null for drums.
* `hits`: note and drum onsets (`t` seconds, `v` 0…1, `kind` free text such as `kick`, `snare`, `hat`, `note`), for props and particles.
  Peas also carry `"who": 0|1|2` = which of the three heads. Corn also carries `"note"`, for which kernel lights up.
