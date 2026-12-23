# ASO and launch plan
Known, assumed and guessed things are labelled. Nothing here is a promise.

## 1 Position
**The most charming music toy on the store, and calm about ads.** Demand is large (research of 23 Dec 2026: Beat Maker Pro 600K US ratings, Groovepad about 520K; "mobile synth and loop beat makers" demand 98, competition 55). The usual complaints there are ads at every button and weekly subscriptions. We have neither, and the first screenshot shows faces instead of pads.

### Search words (en-US)
| Group | Where | Why |
|---|---|---|
| beat, maker, loop, mixer | keywords | the big searches. We will not rank for "beat maker" at first, but for "vegetable beat", "garden loop", "band maker" combinations |
| band, music | name | indexed strongest |
| song, creator, jam, mix, rhythm | keywords | combine with music and band |
| lofi, funk, synth | keywords | the three gardens, less competition |
| toy, family, garden, vegetable | keywords | exact fit, almost no rival |

Rules: no competitor names, no word twice, no spaces. **No "kids", "children" or translations of them** in any field: guideline 2.3.8 keeps them for the Kids category. The script checks lengths, repeats and competitor names. Change one locale at a time every 4 weeks, note ranks before and after. Second round: `groove`, `drum pad`, `sing`, `character`, `sandbox`, `relax`, `plants`.

### Page tests (from month 2, need traffic)
First screenshot morning band against Greenhouse band · icon Beet against Pea trio (`design/icon_alternatives`) · subtitle "Plant seeds, grow a groove" against "Every tap sounds good".

## 2 Apple Search Ads, small
Ads are for learning words, not for growth: an install will most likely cost more than it brings (section 6).

| Campaign | Words | Match | Start bid | Day limit |
|---|---|---|---|---|
| Exact, music toy | music toy, loop maker, make music game, music mixer game | exact | $0.50 | $4 |
| Exact, mood | lofi maker, funk beat maker, singing vegetables | exact | $0.40 | $2 |
| Discovery | broad match of the same, Search Match on | broad | $0.30 | $2 |

US, UK, Germany. After 14 days or $110: pause words with 8 taps and no install. Move words below $0.80 per install to exact. Set the audience to adults, never aim campaigns at children. Bids are assumptions.

## 3 Organic video, the real chance
The product is a video: a seed drops, soil shakes, a face pops up on the beat. The app records 30 to 60 second films with a small Beetbox mark, so every shared film is an advert. 9:16, sound on, no intro. TikTok, Reels, Shorts, three a week for 12 weeks.

1. **One seed at a time.** Beet alone. Every two seconds one more. Full band at 14 s. No text.
2. **"Name this band."** Film of a mix, best comment becomes the mix name in the next video.
3. **Onion cries.** Only Onion, tune 2, tears in close-up. Text: "She gives everything."
4. **Water drop.** Build-up, silence, everybody jumps. Loops perfectly.
5. **Real carrot, app carrot.** Someone chops vegetables in time with the app.
6. **Mute challenge.** Pull vegetables into the soil one after another. "Who do you miss first?"
7. **"My aubergine is tired and so am I."** Night Soil, two minutes, lo-fi loop for studying.
8. **Musician reacts.** A real bass player plays along with Carrot.
9. **Riddle.** Read one diary riddle aloud, no solution. Solution in a week.
10. **Chili has had enough.** Solo of Chili's three moods.
11. **How a sound is made.** Screen of the code that draws a kick drum, then Beet plays it. "No samples, only maths."
12. **How Beet was made.** Grey model, eyes on, leaves on, hat on.
13. **Things my app will not do.** No ad while music plays, no weekly price, close button at once. Shows the real paywall.
14. **Grandparents test.** Somebody of 80 makes a song in 30 seconds (with their consent, no script).
15. **Three gardens, one band.** Same mix, cut on the bar from sun to moon to neon.

Honesty rule: only real recordings from the app, paid cooperation marked. No faces of children in our own videos.

### People to write to
20 small creators: loop musicians, vegetable gardeners, teachers of music in primary schools, animation makers. Offer Pro by promo code, no script, disclosure required. Teachers can use the free Morning Bed in class. Answer them first.

## 4 First 90 days
| Days | Do | Decide by |
|---|---|---|
| -14 to 0 | TestFlight with 20 people, 5 of them with a child beside them. Watch, do not explain | everybody has three vegetables singing within 60 s |
| 1 to 14 | Launch in all countries, 6 videos, answer every review within a day | crash-free sessions above 99.5 % |
| 15 to 30 | Watch which garden is played (ask, there is no analytics SDK) and the share of films in the wild (search the mark) | downloads per video |
| 31 to 45 | Keyword round 2, first page test | page conversion, at least 90 % confidence |
| 46 to 60 | Free part: five vegetables in Night Soil against eight | Pro sales per install |
| 61 to 75 | Fourth garden or a second set of tunes, whatever people ask for more often | returning users |
| 76 to 90 | Yearly $14.99 against $19.99, 14 days each | income per install |

Season: Easter and spring sowing (March, April) is the natural moment for a garden toy, harvest festivals in September, pumpkin outfit in October, snow over Night Soil in December. Ask Apple for featuring 6 to 8 weeks before each (form in App Store Connect).
**Kill or double on day 90:** below 10 downloads a day without paid ads and no video above 10,000 views, only maintain. Above 100 a day, build the next garden.

## 5 Things that can go wrong
* **Children and ads.** Many players will be under 16. Child treatment pays less, and that is right. The income below already assumes low ad prices.
* **Look-alike complaints.** Character mixers are crowded and some are legally shaky. Keep sources and dates (`design/src`, `audio/src`) as proof of our own work, never use other mixers' names in ads or comments.
* **App size.** Check the size in TestFlight. Below 200 MB is safe for mobile data.

## 6 Honest revenue maths
**Real benchmark:** 17 % of new subscription apps reach $1,000 monthly recurring revenue within two years, 4.6 % reach $10,000 (RevenueCat, 2026). Most do not get there. "Thousands within months" is possible but is the exception.

```
purchases per download = pay rate x (share monthly x 2.99 x months kept + share yearly x 14.99 + share lifetime x 29.99) x 0.85
ads per download       = active days x (banners x eCPM + full pages x eCPM + rewarded x eCPM) / 1000     (each per active day)
income per month       = downloads per month x (purchases + ads)
```
0.85 = Apple's 15 % fee in the Small Business Program (apply for it). VAT, refunds, renewals after year one and income tax are left out.

**All inputs are assumptions, not data.** They are lower than for a tool app, because many players are children and toys are bought less often.

| Input | Careful | Middle | Good |
|---|---|---|---|
| Downloads that pay in the end | 0.4 % | 1.0 % | 2.2 % |
| Monthly / yearly / lifetime | 30/50/20 % | 30/50/20 % | 25/55/20 % |
| Months a monthly plan is kept | 3 | 4 | 5 |
| Active days per user | 4 | 6 | 10 |
| Banners per day, eCPM | 2 at $0.15 | 3 at $0.25 | 4 at $0.40 |
| Full pages per day, eCPM | 0.15 at $2 | 0.3 at $4 | 0.5 at $6 |
| Rewarded per day, eCPM | 0.05 at $6 | 0.12 at $9 | 0.2 at $12 |

| Case | Purchases per download | Ads per download | Together | Downloads a month for $1,000 | for $3,000 |
|---|---|---|---|---|---|
| Careful | $0.055 | $0.004 | **$0.06** | 17,100 | 51,200 |
| Middle | $0.145 | $0.018 | **$0.16** | 6,100 | 18,400 |
| Good | $0.336 | $0.070 | **$0.41** | 2,500 | 7,400 |

What this says: income per person is small, so Beetbox lives from reach. One video that travels is worth more than any price test. Paid installs at $0.50 to $2 lose money in all three cases. After 60 days put your own numbers into the formulas and throw these away.
