# Review R0: Beetbox, before the first build
23 December 2026. Independent read of all app, Core and test files, `project.yml`, the resources and the store texts.
**No compiler, no simulator, no device, and nobody has heard the app.** "Fixed" means changed in the source, not proven by a build. Core and its fixtures were not changed.

## 1. Fixed
No blocker for the build was found by reading.

### High: children, rejection, dead ends
| # | File (`ios/App`) | Problem | Fix |
|---|---|---|---|
| H1 | `Take/TakeResultSheet`, `SongButton`, `Settings/SettingsPage` | Under 16, films and songs, Google's ad choices and Apple's subscription page opened without the grown-up check | `AppServices.afterCheck`: age question if needed, sum, then the action. New `ShareButton`. UI test added |
| H2 | `Services/Ads` | After a corrected age only the ads were reloaded. Someone corrected to 16 or older got no consent form, and an ad requested for the other group could still arrive | A change throws everything away and starts again with the right tag. Late ads of the other group are dropped |
| H3 | `Resources/PrivacyInfo.xcprivacy` | `mach_absolute_time` needs a declared reason. Upload warning or rejection | System boot time, 35F9.1 |
| H4 | `App/AppServices.open` | If a menu or alert was still closing, UIKit would ignore the cover and `isGateOpen` stayed true: no paywall, no question and no ads until restart | Waits up to 3 s for a free moment, checks that the cover is there, otherwise resets |
| H5 | `App/AppServices.earn` | A rewarded ad on the stage before the first visit home always ended in "No ad available", because no age was known | The age question comes first |
| H6 | `Audio/BandEngine`, `AudioSessionControl` | The session stayed active in the background. iOS can report that as an interruption after the return, which would stop the band that has just restarted | Session given back in the background, late report ignored |
| H7 | `Services/Ads` (`AdBanner`) | Only 6 pt between banner and tab buttons | 24 pt on both sides |

### Medium
| # | File | Problem | Fix |
|---|---|---|---|
| M1 | `Audio/BandGraph` | Emptying the bed during watering and planting again at once: the old build-up went on and the drop came into the new band | Cancelled runs are silenced, two pairs of players used in turn. Unit test added |
| M2 | `Audio/BandEngine.run` | Nodes were wired before the session was active, and a changed sample rate while resting is not announced | Category before building, session before start, rebuild if the format differs |
| M3 | `Audio/GardenAudio` | A short read was filled with silence: a loop with a hole and no message | Reads on until complete. More than 8,192 missing frames are an error |
| M4 | `AppServices.earn` | After an ad for a song, the band started to play under the open recording | Stays quiet until the sheet closes |
| M5 | `Ads`, `HomeView` | Consent form or tracking prompt could appear in a garden entered in the meantime. A reward asked during the start got "no ad" | Checked right before each question; callers share one start |
| M6 | `GardensPage` (`UnlockSheet`) | After buying, sheet and paywall closed at the same time | One after the other |
| M7 | `Stage/StageCanvas`, `StageView` | Drew at 60 fps behind paywall and result sheet, and while resting | Paused behind covers and when not active, 30 fps at rest. Not paused at rest: the garden still breathes and blinks |
| M8 | `SongButton` | A song from the open garden decoded all sounds a second time (up to 97 MB) | Uses the loaded ones |
| M9 | `GardensPage` | Shade lay across the whole bottom of the garden cards, over the faces | Bottom left corner only, as in the design |

### Low
| # | File | Fix |
|---|---|---|
| L1 | `BandGraph` | Lift after the drop (+0.8 dB) set a mixer volume above its documented maximum of 1; now in the filter unit |
| L2 | `StageModel` | "Try again" did nothing if the engine itself had failed |
| L3 | `StageView` | Shaking under a recording result changed the band; rating prompt also appeared when the age was unknown |
| L4 | `StageControls` | The diary card no longer appears in a film |
| L5 | `BandEngine` | Headphones pulled out, but iOS reports the interruption first: still waits for a tap |
| L6 | Store texts in 8 languages, review notes, launch plan, `12_record_sheet` | 15, 30, 60 s is now 30, 45, 60 s |
| L7 | `support.html`, both privacy pages, `age_rating.md` | Sharing and ad choices added to the grown-up check; film length; no promise of notices inside the app, which do not exist |

## 2. Artwork and size
* `import_assets.py` was run again. Only the three garden cards had changed; `rig.json` and `stage.json` were already current (scales 0.72 and 0.95, all 30 faces have "happy").
* All three gardens were composed from the app's own files and looked at next to 02, 03 and 04: same positions, feet in the pit. Title capsule and seed tray in the code match 02, 03, 04 and 07; the card shade was calculated from the design's CSS. The SwiftUI screens themselves were not seen.
* Pictures 55.4 MB, sounds 42.7 MB, together 98 MB before Google's SDK. Below the limit of 100 MB, so nothing was changed. Possible savings: vegetables at 3.2 instead of 4 pixels per point (estimate 7 MB, also less memory); lossy compression in the catalog for skies, cards and paywall picture (11.5 MB of files). No duplicate scales found.

## 3. Suspected, needs the compiler or a device
| Where | What may happen | Try |
|---|---|---|
| `Services/Ads.swift`, `applyAudience` | `.child` agrees with Google's documentation of today; the spelling of the unspecified case and of `.general` was not checked | Follow the header. Never drop the child branch |
| `Services/Ads.swift`, `gatherConsent` | `loadAndPresentIfRequired` loads and shows in one step. On a slow network the form can still appear just after entering a garden | Split into load and present |
| `StageView.body` | `ignoresSafeArea` inside `GeometryReader`: picture could start below the Dynamic Island | Put it on the `GeometryReader` and read the insets from the window |
| `BandGraph.apply` | Assumes that mixers glide to a new volume within one buffer. If not: soft clicks at every entry | Longer `FadeWindow`, or ramps with `AVAudioUnitEQ.globalGain` per vegetable |
| `BandEngine.interruption` | `InterruptionReason.appWasSuspended` is deprecated: a warning | Leave it |
| `StageCanvas` | Main-actor calls in the `Canvas` closure | `MainActor.assumeIsolated` |
| `PhoneMovement` | Override in an extension of `UIWindow` | First-responder controller behind the stage |
| `ScreenRecorder` | ReplayKit may change the audio route at the start: the band jumps to a new loop line and film and song differ by that gap | Compare both on a phone |
| `BandGraph.tuneEffects` | Limiter with 5 ms attack may let short peaks through; the output is 1 dB lower | Record seven at once, look at the peaks |

Not changed, worth a decision:
* Children can watch rewarded ads (with child treatment). Lawyer question, see `app_privacy_answers.md`.
* People with Pro are asked for their age too, because links and sharing depend on it.
* All AdMob ids are still Google's test ids; `SKAdNetworkItems` has one entry (`TODO`).

## 4. Test first
1. `make core-test`, `make build`, then a **Release build** at once.
2. `SoundTests`: exact loops, export in time, cancelled watering.
3. Fresh install on a phone with headphones: first seed, seven vegetables, change tunes quickly. Clicks? Same beat after ten minutes?
4. Watering, empty the bed in the middle, bring the band back, water again.
5. Background for two minutes and back; call; headphones out; AirPods in. "The band is waiting" only after the call or the unplugged headphones.
6. As a child: paywall, links, restore, share a film, share a song, ad choices. The sum comes every time. As nobody (no age yet): the age question comes first.
7. EEA region in the consent SDK's debug settings: adult, child, then corrected from child to adult. Form, tracking prompt and ads must follow the last answer.
8. From "Make a song file" choose "See Pro", and "Watch an ad" on the stage of a fresh install.
9. Banner in My mixes and Diary: 24 pt above and below.
10. Memory after 20 garden changes, and with an open film while a song is made.

## 5. Checks run after the changes
`swiftcheck` 75 files, 0 hits. `check_calls` 1,284 calls, 0 problems. `check_strings` 211 texts, 0 problems. `check_assets`, `check_sound` 0 problems. Fixtures regenerated, identical. `build_metadata.py`: all limits pass. Tools parsed as Python 3.9.
