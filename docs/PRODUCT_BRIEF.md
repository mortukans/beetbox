# Beetbox — product brief
**One line.** Plant vegetables, hear them sing. Every seed is a loop, everything always sounds good together, and nobody needs to know music.
**Store name:** `Beetbox: Veggie Band Music` (backups: Jam Patch, Rootbeat). Bundle id `com.beetbox.app`. Primary **Music**, secondary **Entertainment**.

## Why (evidence 23 Dec 2026)
* Demand: Beat Maker Pro 600K US ratings, Groovepad about 520K. Character mixers are a phenomenon: one Android Sprunki mod alone shows 7.6M installs, about 572K new per month.
* "Mobile synth & loop beat makers": demand 98, competition 55, est. pool $354k–1.6M/month, 28 of 30 indies.
* Weak spot: reviews hate the ads ("another ad with every button") and weekly subscriptions ($4.99–7.99/week). Mods are ugly, buggy, legally shaky.
Positioning: the most charming music toy on the store. Original characters, original sounds, calm monetisation.
**Originality rule:** no human beatboxers in a row, no icons dragged onto blank figures, nothing that looks or sounds like Incredibox/Sprunki or any known character. Our idea is a garden: seeds, soil, growth, harvest.

## How it plays
A raised garden bed with 7 holes. Seed packets below. Tap (or drag) a seed into a hole: it sprouts on the next bar and a vegetable character pops out and sings its loop, in sync. Tap a vegetable: next variation (3 each). Hold: solo. Swipe down: pull it into the soil (mute). Swipe up: harvest (remove). Shake: surprise mix. Water it: 4-bar build-up and drop effect on the whole band.
**8 characters per garden**, one per musical role, with distinct body language: Beet (kick and drums, the band leader), Pea trio in a pod (hi-hats/shakers, three little heads), Carrot (bass), Onion (vocal "ah/oh", layers peel, cries on high notes), Corn (arpeggio, kernels light up), Aubergine (warm pad, sleepy), Chili (lead, fast temper), Mushroom (percussion and odd sounds).
**3 gardens in v1**: *Morning Bed* (sunny funk/house, 112 BPM, free), *Night Soil* (lo-fi, 82 BPM, free for the first 5 characters), *Greenhouse* (dreamy synth-wave, 100 BPM, Pro or unlock by rewarded ads). Same band in other outfits and light.
**Combos**: 9 hidden combinations (3 per garden) that trigger a short show (lights, fireflies, synchronous dance) and fill a Garden Diary. Reason to explore and to return.
**Record**: 30–60 s, share as video (ReplayKit in-app recording of the clean stage view) or audio (offline render, m4a). Small Beetbox mark in the free version.
**My mixes**: save, name, replay; free 3, Pro unlimited.

## Free vs Pro
Free with ads. Pro `$2.99/mo`, `$14.99/yr` with 7-day free trial, `$29.99` lifetime: all gardens, unlimited mixes, no ads, no mark, audio export.
Ads: banner only in "My mixes" and "Garden Diary", never on the stage. Interstitial only when leaving the stage after at least 3 minutes, AdRules caps. Rewarded: unlock Greenhouse for 24 h, one more mix slot, one audio export. Never an ad while music plays.
**All-ages safety.** Children will use this although it is not in the Kids Category. Neutral age question (birth year wheel, no hint why) once before the first ad request. Under 16: `MobileAds.shared.requestConfiguration.ageRestrictedTreatment = .child` (SDK 13; replaces tagForChildDirectedTreatment), no Apple tracking prompt, no purchase pushes, links and paywall behind a simple grown-up check. Everyone: `maxAdContentRating` G. Only the bracket is stored, never the year. No chat, no accounts, no user content upload. Extend the kit's Ads.swift for this and set it before the SDK starts.

## Sound (this decides everything)
Synthesised by us in Python + C (drum synthesis, FM, subtractive, formant voices, plucked strings), deterministic from code, no samples from anywhere, so all rights are clean. Per garden: 8 characters × 3 loops = 24 loops, exactly 4 bars, sample-exact seamless loops at 44.1 kHz, same key and chord progression, each role in its own frequency range so any combination works; mixed to about −20 LUFS per loop so 7 together stay below clipping with a master limiter. Real groove (swing, velocity, ghost notes), call and response between roles, characterful voices. Tails wrap round into the loop start.
Verification: loop length exact, click at the seam below −50 dB, no DC, spectral overlap table, peak of all 3^7 × subsets sampled randomly, chroma analysis proves the key, spectrogram pictures looked at.
Format: ALAC in CAF or M4A, mono where possible, whole audio under 45 MB.
Engine: AVAudioEngine; all loops of the garden prepared as PCM buffers, players scheduled with `.loops` at one common host time and faded by volume, so everything is always in sync; changes happen on the next beat or bar; interruptions, route changes and background handled; `playback` category, mix toggle.
Core package `BeetboxCore` (pure Foundation, tested): transport clock and quantisation, stage state machine, combo detection, mix serialisation, sway/pose curves from beat position, unlock rules, age-bracket logic, seeded surprise mixes that always contain rhythm + bass + something melodic.

## Screens
Splash into play in under 3 s (first run: a guided first seed, not a tutorial) · Stage (portrait, the bed in two staggered rows, big characters) · Garden picker (three terraced beds) · Garden Diary (combos as pressed-leaf pages) · My mixes · Record/share · Age question · Paywall · Settings · empty and error states.

## Design: "after-hours vegetable garden"
3D clay-like characters rendered with Blender (`bpy` 5.3 from PyPI is installed: Cycles CPU, 512 px at 32 samples about 7 s per frame), soft studio light, rich real-vegetable colour, big readable eyes, no black outlines. Each character as separate transparent layers (body, leaves, eyes open/half/closed, 4 mouth shapes, arms or props, back glow) on one canvas with pivots in `rig.json`, so SwiftUI can bounce, stretch, sing and blink on the beat. Outfits per garden. Backgrounds: layered scenes (dawn allotment, moonlit bed with fireflies, glowing glasshouse).
Tokens: beet #B0184F, soil #3B2320, leaf #2F9E5B, sprout #B6E36A, carrot #FF7A1A, corn #FFC933, night #1B1F4B, dusk #6A5ACD, cream #FFF6E6. Type: **Fredoka** or a better chunky OFL face for titles (fetch TTFs from npm `@expo-google-fonts/<name>`, check Latvian glyphs), SF for the rest.
Languages: en, de, fr, es, lv, pl, pt-BR (few strings).
