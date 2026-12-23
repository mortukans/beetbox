# Beetbox: architecture

**Nothing in this project has been compiled or run in Swift.** It was written on a machine without a Swift compiler. What was
checked instead is listed under "Checks". Expect a round of small compiler fixes at the first build; "First compile" says where to look.

## Start
```
brew install xcodegen          # Xcode 26.2 or newer
cd ios
make core-test                 # the rules of the game on the Mac, seconds
make build                     # project.yml -> Beetbox.xcodeproj -> simulator
xcodebuild build -project Beetbox.xcodeproj -scheme Beetbox -configuration Release -destination 'generic/platform=iOS' CODE_SIGNING_ALLOWED=NO
make test                      # core, unit and UI tests
make screenshots               # pictures named like design/screens/png
make check                     # texts, pictures, sounds, fixtures
```
iOS 17.0, iPhone, portrait, Swift 5 mode. Packages: Google Mobile Ads 13.4+, UMP 3+, local `Core`. Before release search for `TODO(owner)` and `TODO(dev)`.

## Map (`ios/`)
| Folder | What |
|---|---|
| `Core/` | Package `BeetboxCore`: every rule, pure Foundation, value types, no sentences. `now`, seeds and calendars are passed in |
| `reference/` | Independent Python version of the rules. `make_fixtures.py` writes the JSON that the Core tests assert on |
| `App/App` | App entry, root view, `AppServices` (long-lived objects, age gate, rewards), launch arguments, demo data |
| `App/Audio` | `GardenAudio` (decoded loops), `BandGraph` (nodes), `BandEngine` (live), `SongExporter` (offline), clock, audio session |
| `App/Stage` | `StageModel` (fingers -> rules -> sound and picture), recording, ReplayKit, tilt and shake |
| `App/Drawing` | Rig and scene from the designer's JSON, the painter for one vegetable, particles, per-frame state |
| `App/Data` | `AppSettings` (UserDefaults), `MixLibrary` (SwiftData, the only code that touches the database) |
| `App/Services` | `Store`, `AdPolicy`, `ReviewPrompter` from the shared kit; `Ads` extended for ages; `AppConfig` |
| `App/Design`, `App/Features` | Colours, type, buttons, names of things; one folder per screen group |
| `App/Resources/Sound` | Folder reference, copied from `../audio` by `tools/import_sound.py` |
| `tools/` | `import_assets`, `import_sound`, `build_strings` generate; `check_*`, `swiftcheck` verify |

Generated, never edit by hand: `Assets.xcassets`, `rig.json`, `stage.json`, `Sound/`, both `.xcstrings`, `App/Info.plist`, the Xcode project.

## The audio engine
```
24 loop players -> 8 vegetable mixers -> band -> high-pass -> echo -> sum -> peak limiter -> main mixer (-1 dB) -> output
2 pairs of watering players, 3 players for short sounds -------------------^
```
* **All 24 loops of a garden always run.** They start once, at one common host time, with `.loops`. Playing a vegetable means opening a volume, so nothing can get out of step. A vegetable stands in one hole at most, so its mixer is the mixer of that hole.
* **Clock.** The beat comes from the render position of one player (`lastRenderTime`, `playerTime`). An 8 ms timer on the audio queue only asks; it never counts. `BandClock` hands the last reading to the main thread, which adds the time since then and subtracts the output latency, so mouths also fit over Bluetooth.
* **`MixPlan`** answers "how loud is this loop at beat x". The live engine asks for the end of the next render buffer, the export for each block of 512 frames. A volume changes from 42 to 10 ms before the grid line: the first drum hit after the line is complete.
* **Grid.** New vegetable and new tune: next bar. Pull, wake, solo, harvest: next beat. A tap has to come 75 ms before the line, otherwise the next one counts. The very first seed restarts the players and sounds after about 0.15 s.
* **Trouble.** Any stop (call, route change with a new sample rate, media services reset, background, ad) ends in `run(from:)` at the next loop line. The bed is data, so it survives. After unplugged headphones the band waits for a tap on Play. The session is activated first; when the output format has changed the graph is built again before the start.
* **Silent switch.** Category `playback`: the band is heard although the phone is on silent, like any music app. Settings can follow the switch (`soloAmbient`) and mix with other apps (`mixWithOthers`, or `ambient` with both).
* **Background.** No audio background mode. The band fades and stops, the audio session is given back, and everything comes back on return.
* **Memory.** One garden is 79 to 105 MB of decoded float samples (calculated). `BandEngine.close` drops graph, engine and buffers. A song of the open garden is rendered from the same buffers.
* **Watering.** `WaterRun`: 16 beats of build-up (high-pass 20 to 500 Hz, a little echo, the garden's build sound), silence in the last beat, drop. Both sounds are scheduled on exact frames of the common time line. A cancelled watering is silenced by volume and the next one uses the other pair of players, because a stopped player loses its time line.
* **Export.** The same `BandGraph` in manual rendering mode, AAC 192 kbit/s. A recorded take plays its list of plans again; a saved mix is arranged by `SongArranger` (entrances one by one, watering, eight bars of everybody, fade).

## The picture
`StageCanvas` = `TimelineView(.animation)` + one `Canvas` for scene, vegetables and particles. Pictures are decoded once per garden (`ScenePictures`), parents are indexes, transforms are reused, particles are functions of their age. 60 frames per second while the band plays, 30 while the garden rests, none while loading, behind a cover or when the scene is not active. `SceneState` holds springs and bursts and is deliberately not observable. Views above it see `StageModel.bed`, which changes only when somebody comes, goes or changes.
Movement: `Motion` in Core. Hops and sway follow the loudness of the surrounding beats (`flow`), stretch and mouth follow the moment (`energy`). Reduce Motion keeps a small pulse, mouths and blinks.

## Ages, grown-ups, ads
* `AgeQuestionView` appears with the first visit to the home screen, or earlier when somebody taps something for sale, a link, a rewarded ad or "Share". Only `underSixteen` or `sixteenOrOlder` is stored. With the year alone the younger possible age counts (16 needs a difference of 17).
* `Ads.start` does nothing without a bracket. Order: rating G and child treatment -> consent (with the under-age tag) -> tracking prompt (never under sixteen) -> SDK start. A corrected age throws loaded ads away and runs all of it again. No form starts to load once somebody has gone back into a garden.
* `GateView` is one cover for age question, sum and paywall. It is presented by the topmost UIKit controller, because SwiftUI cannot open a cover above a sheet. Children: sum first, for paywall, links, restore, sharing a film or song, ad choices, managing the subscription and changing the age (`AppServices.afterCheck`). No Pro card and no rating prompt for them.
* Banner only in My mixes and Diary, 24 pt from the content above and from the tab buttons below. Interstitial only after leaving a garden with at least 3 minutes of music, then the caps in `AppConfig.AdRules`. The engine is closed before the callback runs. Rewarded ads first suspend the band.

## Secret combinations (solutions, for testing)
Hold for one bar. Extra singers do not matter.
| Page | Who |
|---|---|
| morning_1 | Beet, Carrot, Corn, any tune |
| morning_2 | Onion tune 2, Aubergine, Mushroom |
| morning_3 | Beet, Peas, Chili, all on tune 3 |
| night_1 | Peas, Carrot, Onion |
| night_2 | Beet, Onion tune 3, Corn tune 2 |
| night_3 | Aubergine tune 2, Mushroom tune 3, Chili (Pro) |
| greenhouse_1 | Beet, Corn, Aubergine |
| greenhouse_2 | Peas, Carrot tune 3, Chili tune 2 |
| greenhouse_3 | any seven at once |

## Launch arguments (Debug)
`-demoData` own settings drawer, three mixes, four pages, a band on the stage; with it `-emptyStage`, `-noPass`, `-noMixes` · `-failSound` the error state of a garden · `-skipOnboarding` no hints, age answered with sixteen or older, `-asChild` under sixteen · `-noAds` · `-forcePro` · `-forceFree` ·
`-screen morning|night|greenhouse|gardens|mixes|diary|settings|paywall|age|changeAge`

## Tuned constants
| What | Value | Where |
|---|---|---|
| Fade before a grid line | from 42 to 10 ms | `FadeWindow` |
| Latest tap for a line | 75 ms before | `StageTiming` |
| Start of the players | 140 ms ahead | `BandEngine.run` |
| Limiter | attack 5 ms, release 60 ms, pre-gain from `loops.json`, output -1 dB | `BandGraph` |
| Filter while watering | 20 to 500 Hz, echo up to 22 %, dotted eighth | `WaterRun`, `BandGraph` |
| Hold for a combination, length of the show | 4 beats, 16 beats | `ComboTracker`, `ComboShow` |
| Hop, sway, stretch per vegetable | table | `Motion.personality` |
| Hold gesture, swipe | 0.38 s, 46 pt | `HoleTouch` |
| Ads | second visit with 3 minutes of music, third launch, 24 h after install, 10 minutes apart, 3 per day | `AppConfig.AdRules`, `PlaySession` |

The arrangement of `SongArranger` was mixed from the real loops with `reference/render_song.py`: 50 to 62 s, seven voices, peaks up to +2.5 dBFS before the limiter, which works on 0.01 % of the samples or less.

## Decisions and differences from brief and design
* **Night Soil plays at 84 BPM**, not 82: a beat is then a whole number of samples (sound designer's choice, contract).
* **Every vegetable can stand in the bed once.** Tapping a planted packet makes it hop.
* **Holding** plays solo as long as the finger stays and then leaves a small menu with the same actions for eight seconds. VoiceOver has them as actions.
* **Change of tune waits for the bar**, everything else for the beat. The vegetable answers the finger at once, the music on the grid.
* **Status bar hidden on the stage**; the pictures show it. Dark text on the night sky would not be readable. Controls on the stage always use the light palette.
* **Recording is 30, 45 or 60 s.**
* **A take is film and score at once.** If ReplayKit is refused or fails, the sound can still be recorded and exported.
* **Rewarded extra mix slots stay for ever**, a song credit is spent only after the file exists, a Greenhouse visit ends 24 h after the ad.
* **Pro ends:** saved mixes stay and can be played; mixes for locked gardens ask for the visit; locked vegetables of a mix are left out.
* **Age 16** is assumed only when the year alone proves it.

## First compile: look here first
1. `App/Services/Ads.swift`: names of the Google SDK 13 and UMP 3 were not checked against the SDK: `ageRestrictedTreatment` with `.child` and `.unspecified`, `maxAdContentRating = .general`, `isTaggedForUnderAgeOfConsent`, `largeAnchoredAdaptiveBanner`. If `.unspecified` does not exist, use the default value of the property. **Do not drop the child branch.**
2. `App/Data/AppSettings.swift`: `@Observable` with `didSet` and default values.
3. `App/Features/Stage/StageCanvas.swift`: calls main-actor code inside the `Canvas` closure. If the compiler objects, wrap the call in `MainActor.assumeIsolated`.
4. `App/Audio/BandEngine.swift`: `queue.async { [self] in ... }`, `DispatchSourceTimer`, `MainActor.assumeIsolated` on the main queue.
5. `App/Audio/BandGraph.swift`: `AudioUnitSetParameter` and the `kLimiterParam_...` constants (made generic because their integer type differs between SDKs).
6. `App/Stage/PhoneMovement.swift`: `motionEnded` is overridden in an extension of `UIWindow`. If that is refused, put a first-responder view controller behind the stage.
7. `project.yml`: folder reference `App/Resources/Sound` must appear as `Beetbox.app/Sound/loops.json`; `link: false` for the unit tests (if they do not link, remove it or set `ENABLE_DEBUG_DYLIB: NO`).
8. `Products.storekit` was written by hand. If Xcode refuses it, create the three products again with the same ids.

## Known risks, to test on a device
* **Nobody has heard the app.** Loops and songs were checked by numbers. Listen for clicks when a vegetable enters, changes and leaves (`FadeWindow`, preferred buffer of 11.6 ms).
* Start of 28 players at one host time: record a full bed and compare the first beat. If players are not sample-aligned on some device, raise the 140 ms.
* Frame rate with seven vegetables on an old iPhone. One frame draws about 90 pictures in one `Canvas`. First saving: 1/30 also while the band plays (`StageCanvas`), then fewer fireflies.
* Memory: 79 to 105 MB of sound and about 50 MB of pictures per garden, calculated from the files.
* ReplayKit does not work in the simulator, may change the audio route when it starts, and shows a system question. Test A11 and A12 on a phone.
* Lip sync over Bluetooth depends on what the headphones report as latency.
* Under-age tag and `canRequestAds`: if Google answers no for children in the EEA, they simply see no ads and cannot earn a visit.
* App size about 100 MB, two thirds of it sound and character layers.
* Translations were written by the engineer, no native speaker has read them.
* `SKAdNetworkItems` holds only Google's own id. `TODO(dev)` in `project.yml`.

## Checks that were run
`swiftcheck` (syntax tree, brackets, unknown types), `check_calls` (labels of about 1,280 calls against their declarations), `check_strings` (211 texts in 7 languages, plural forms, placeholders), `check_assets` (every picture in code, rig and stage), `check_sound` (headers and exact length of all files), fixtures from an independent Python version of the rules, `reference/render_band.py` (vegetables drawn with the same transforms as in Swift, looked at), `reference/render_song.py`. The Swift files were read again by hand. **No compiler, no simulator, no device.**
