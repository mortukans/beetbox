# App Privacy answers (App Store Connect)
Beetbox itself sends nothing to us: no backend, no accounts, no analytics SDK. The answers exist because of the **Google Mobile Ads SDK** and Google's consent SDK. On submission day compare with Google's page "Prepare for Apple's App Store data disclosure requirements" and with the privacy manifests inside the shipped SDK version. If they differ, Google's current page wins.

**Do you or your third-party partners collect data from this app?** Yes.

| Data type | Collected | Linked to the user | Used for tracking | Purposes |
|---|---|---|---|---|
| Identifiers: Device ID | Yes. IDFA only from people of 16 or older who allow tracking, other device identifiers from everybody who gets ads | Yes | **Yes** | Third-Party Advertising, Analytics |
| Usage Data: Product Interaction | Yes, app launches and taps on ads as seen by the SDK | Yes | **Yes** | Third-Party Advertising, Analytics |
| Usage Data: Advertising Data | Yes, ads seen | Yes | **Yes** | Third-Party Advertising, Analytics |
| Location: Coarse Location | Yes, estimated by Google from the IP address. The app never asks for location | Yes | **Yes** | Third-Party Advertising, Analytics |
| Diagnostics: Crash Data | Yes, as seen by the SDK | No | No | Analytics, App Functionality |
| Diagnostics: Performance Data | Yes | No | No | Analytics, App Functionality |

One label covers all users. So the label shows the strictest case (an adult who allows tracking), although children are treated differently. Do not weaken it because of the child settings.

## Not collected
* **Age.** The year is used once on the device and dropped. The group ("under 16" or "16 or older") stays in UserDefaults. It is not sent to us. **It does have an effect outside:** ad requests carry Google's child treatment flag when the group is "under 16". That is a signal about the request, not a birth date. The privacy policy says so.
* Audio data: the microphone is not used. Films and songs: made on the device, shared only by the person.
* Purchases: StoreKit, no server of ours. Contacts, name, email, photos, health, precise location, browsing: not collected.

## Tracking
Tracking: **Yes** (for people of 16 or older). Apple's prompt appears after the consent form and never when the group is "under 16". Refusal has no consequence.
Purpose text in `ios/project.yml`: "This lets Google show ads that fit you better. Beetbox works the same if you say no."
`NSPrivacyTracking` in our `PrivacyInfo.xcprivacy` is false, because our own code tracks nothing and Google's SDKs bring their own manifests. After archiving choose Generate Privacy Report in the Organizer and compare.

## What the code has to do for this story to be true (check on the device)
- [ ] No request to Google before the age question is answered (proxy log on a fresh install)
- [ ] Under 16: `ageRestrictedTreatment = .child` is set before `MobileAds.shared.start`, no tracking prompt, under-age tag for the consent SDK
- [ ] Everybody: `maxAdContentRating = .general`
- [ ] After "Change the age answer" loaded ads are thrown away
- [ ] The year is found nowhere in UserDefaults or in the log

## AdMob account
Blocking controls: maximum content rating G, block sensitive categories (dating, gambling, alcohol, weight loss and others). Privacy & messaging: European regulations message with "Consent" and "Do not consent" equally visible, US states message.
**Whether the free version may ask for consent of 13 to 15 year olds differs by country** (13 in Latvia, 16 in Germany). The app avoids the question by treating everybody under 16 as a child.

## TODO(owner), legal
In the US, COPPA counts an app as "directed to children" by its look and content, also when it is not in the Kids category. Bright singing vegetables can count. The neutral age question with child treatment is the usual way for a mixed audience, but have a lawyer look at it once before the US launch. The simplest alternative is child treatment for everybody: set `.child` in `Ads.applyAudience` regardless of age. It costs ad income and removes most of the risk.
