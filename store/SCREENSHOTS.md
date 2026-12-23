# Store screenshots
**The app screens inside these frames are the design reference, not captures of the running app. Replace them, or confirm screen by screen that they match the shipped build, before you submit. Apple guideline 2.3.3 asks for screenshots that show the app in use.**

* `screenshots/en-US/` and `screenshots/de-DE/`: 7 frames each, 1320 x 2868, JPEG without alpha (App Store Connect takes JPEG and PNG; `compose.py --png` writes PNG, about 60 MB in total; 6.9 inch slot, smaller iPhones are scaled by Apple).
* `screenshots/ui/`: reference screens used in the frames. `screenshots/compose.py` builds everything.

| # | File | Message | App screen |
|---|---|---|---|
| 1 | 01_plant_a_seed | Plant a seed. Hear it sing. | 02_stage_morning, full screen |
| 2 | 02_meet_the_band | Meet the band | none, the app's own characters |
| 3 | 03_water | Water them. Wait for the drop. | 06_stage_water |
| 4 | 04_night_soil | Slow beats by moonlight | 03_stage_night, full screen |
| 5 | 05_secret_shows | Find nine secret shows | 07_combo_found |
| 6 | 06_greenhouse | Neon grows in the Greenhouse | 04_stage_greenhouse, full screen |
| 7 | 07_film | Film your band | 13_recording |

## Replace with real captures
1. `cd ios && make screenshots` saves pictures with the same names as the design references. By hand: iPhone with Dynamic Island, light mode, `xcrun simctl status_bar booted override --time 9:41 --batteryState charged --batteryLevel 100 --cellularBars 4 --wifiBars 3`, start arguments `-demoData -noAds -screen morning`, then `xcrun simctl io booted screenshot 02_stage_morning.png`.
2. English into `captures/en`, German into `captures/de`.
3. `python3 screenshots/compose.py --captures captures`. The script lists every screen that is still the reference. That list must be empty.
4. Take the stage pictures while several mouths are open. Take five, choose one.

The signs cover the sky between y 118 and 250 pt. Hint bubbles must be gone when you take the picture.
Frame 6 says the Greenhouse is not free. Keep that sentence: 2.3.2 asks to say when something shown needs a purchase or an unlock.
No frame says "for kids" (2.3.8). Other languages: add texts to `T`, `N`, `J`. Until then the App Store shows the primary language.
