# Age rating answers
Expected result: **4+**. Compare with the current questionnaire in App Store Connect, Apple changes the wording.

| Question | Answer | Why |
|---|---|---|
| Violence, weapons, horror, profanity, sexual content, nudity, alcohol, tobacco, drugs, medical information | None | Vegetables sing |
| Gambling, simulated gambling, contests, loot boxes | No | The surprise mix is free and random, nothing is won or bought |
| Unrestricted web access | No | Links open in Safari, behind a sum when the group is "under 16" |
| User-generated content | No | Films and songs leave only through the system share sheet, behind the sum when the group is "under 16". There is no feed, no upload to us and nothing by other people in the app |
| Messaging and chat | No | |
| Advertising | **Yes** | AdMob, rated G, never while music plays |
| Parental controls | **No** | The sum before purchases and links is a small obstacle, not parental control as Apple means it |
| Age assurance | **Answer according to the text on submission day.** The app asks for a year of birth, self-declared, not verified, only to choose ad settings and the sum. If the question includes self-declaration, answer Yes and describe exactly this. If it means verified age or restricted content, answer No | |
| Made for Kids | **No** | |

## Why not the Kids category
It does not allow third-party advertising and analytics except in narrow cases, and links and purchases need a parental gate for everybody. A free version with AdMob does not fit. So:
* No store text, screenshot or keyword says "for kids" or "for children" (guideline 2.3.8 keeps these words for the Kids category). "For all ages" is fine. `build_metadata.py` texts were written with that rule.
* We do not hide that children will play. The review notes say it openly, together with what the app does.

## The truthful all-ages story in five lines
1. One neutral question for the year of birth, before the first ad request. No hint what depends on it.
2. Only "under 16" or "16 or older" is kept, on the phone.
3. Under 16: child treatment in every ad request, no tracking prompt, a sum before paywall, links, restore, sharing a file, ad choices and changing the answer.
4. Everybody: ads rated G, none while music plays, no chat, no accounts, no uploads.
5. What it is not: no verification. A child can choose a wrong year. The policy says so.

Newer laws: some US states and other countries ask app makers to use age signals from the store (Apple's Declared Age Range API). TODO(owner): check which apply at launch. The age group in the app has one place in code (`AgeBracket`), so such a signal can be connected there.
