# Notes for App Review (paste in English)

> Beetbox is a music toy. You plant vegetables in a garden bed, each one sings a loop, and all loops of a garden fit together. No account or login is needed.
>
> How to test in two minutes:
> 1. On first launch tap the pulsing seed packet (Beet). It comes up and drums. Tap it for its next tune, then plant Carrot and Onion.
> 2. Hold a vegetable for its menu. Swipe it down to hide it, up to harvest it. The watering can starts a build-up and a drop. Shake the phone for a surprise mix.
> 3. Tap the record button for a film of 30, 45 or 60 seconds (ReplayKit, only our app, no microphone).
> 4. Tap the sprout button at the top left to leave the garden: gardens, my mixes, diary, settings.
> 5. A secret combination: Beet, Carrot and Corn in Morning Bed for one bar.
>
> Age question: it appears with the first visit to the garden list, before any ad request. It is neutral on purpose. We store only "under 16" or "16 or older". Under 16, ad requests use child treatment, there is no tracking prompt, and paywall, links, restore, sharing and ad choices come after a multiplication. The app is not in the Kids category, but children will use it and we want to handle that properly.
> Tracking: the App Tracking Transparency prompt appears only for 16 or older, after the consent form (EU) or directly (elsewhere). To see it, choose a year such as 1990 and wait on the garden list.
> Ads: Google AdMob, rating G. Banner in My mixes and Diary, a full-screen ad at most after leaving a garden with three minutes of music, optional rewarded ads. Never while music plays.
> Purchases: monthly, yearly (7 days free) and lifetime. Settings, Beetbox Pro. The paywall can be closed at once. Restore is on the paywall and in Settings.
> All characters, pictures and sounds are our own work. The sounds are synthesised by our own code, no samples are used.

## Before you submit
- [ ] Screenshots show the running build (see `SCREENSHOTS.md`)
- [ ] Production AdMob ids in the release build, test ids in debug, app id in `project.yml`
- [ ] Current SKAdNetwork list from Google in `project.yml`
- [ ] Privacy and support pages are online, no TODO left in them, `AppConfig` points to them
- [ ] Contact name, phone and email: TODO(owner)
- [ ] Export compliance: only Apple's standard encryption, exempt
- [ ] Content rights: no third-party content. Font DynaPuff is under the SIL Open Font License, keep the licence text in the project

## Likely questions
* **1.3 / 5.1.4 Children**: point to the age section above and to `privacy.html`, Children and families.
* **2.3.3 Screenshots**: marketing frames are allowed as long as the app in them is the real one.
* **2.3.8 Metadata**: no "for kids" anywhere.
* **3.1.2 Subscriptions**: price, period, trial, renewal, Terms and Privacy are on the paywall and in the description.
* **4.1 / 5.2 Copycats**: the idea is a garden (seeds, soil, growth, watering, harvest), not beatboxing people with icons. Characters were modelled by us, sources are in `design/src`.
