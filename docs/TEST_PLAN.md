# Beetbox: test plan, round 1
Fill in Result (pass, fail, blocked) and Note. Copy the finished table into DEV_REPORT.md. "Demo" means launch with `-demoData -noAds -skipOnboarding`. **Listen on a phone speaker, on wired or Bluetooth headphones, and once on a good speaker.**

## A. Must pass before TestFlight
| # | Test | Expected | Result | Note |
|---|---|---|---|---|
| A1 | `swift test` in `ios/Core` | all green, no fixture edited | | |
| A2 | Fresh install to first singing vegetable | under 15 seconds, no paywall, no ad, no permission prompt | | |
| A3 | Plant all 7 holes one after the other | each enters on the bar, everything stays in sync | | |
| A4 | Leave 7 vegetables playing for 15 minutes | no drift, no click at the loop point, no drop-out | | |
| A5 | Change variations as fast as possible for one minute | no crackle, no stuck voice, no crash | | |
| A6 | Solo, mute, pull, harvest, water, shake | as in the brief, audio and picture agree | | |
| A7 | Phone call, Siri, alarm, headphones in and out, Bluetooth on and off while playing | pauses and comes back in sync, or stays stopped with a clear button. Also: two minutes in the background, then back | | |
| A8 | Switch gardens 20 times | memory returns to the same level each time, no crash | | |
| A9 | Any 7 loops together at full volume | no distortion; attach three recordings | | |
| A10 | Silent switch on | behaves as described in ARCHITECTURE.md | | |
| A11 | Record 30 s, share as video and as audio | picture and sound in sync, file plays in Photos and in a chat app | | |
| A12 | Screen recording refused | friendly message, music continues | | |
| A13 | Save, rename, reopen, delete a mix; kill the app in between | nothing lost | | |
| A14 | All 9 combos | found with the solutions in ARCHITECTURE.md, show plays, page filled once | | |
| A15 | Age question: a child's year and an adult's year | child: no tracking prompt, child age treatment, grown-up check before paywall, links, restore, sharing a film or song and ad choices. Year itself is not stored | | |
| A16 | Ads with test units | never on the stage, never while music plays, rewarded unlock works and ends after 24 h | | |
| A17 | Buy yearly, monthly, lifetime with the StoreKit file; restore; expire; refund | Pro turns on and off, saved mixes stay | | |
| A18 | Paywall | price, trial length, renewal text, close button visible at once, Restore, Terms, Privacy work | | |

## B. Quality
| # | Test | Expected | Result | Note |
|---|---|---|---|---|
| B1 | Every screen next to its design PNG | no difference above 4 pt, right colours and fonts | | |
| B2 | 7 characters singing on the oldest iPhone available | 60 fps, no heat warning after 10 minutes; note CPU and battery | | |
| B3 | Mouths and bounce | on the beat, also after an interruption | | |
| B4 | Smallest iPhone, and text size XXL | nothing cut off, every hole reachable | | |
| B5 | All languages: stage, picker, paywall, settings | no cut words, nothing left in English | | |
| B6 | VoiceOver: plant, change, remove, record | possible without looking | | |
| B7 | Reduce Motion | calm version, still understandable | | |
| B8 | Three people play for 5 minutes without help | write down where they stop smiling | | |

## C. Recordings to return (with sound)
1. First launch to full band. 2. Each garden with 7 vegetables. 3. One combo per garden. 4. Water and drop. 5. Record and share. 6. Age question, both ways. 7. Paywall and restore. 8. Ads flow.
