# Post hoc analysis plan

Written (UTC): 2027-01-01T19:09:17+00:00

SHA-256 of the JSON block: 998070e59b142349f097e48ab344e568ab04bdaac7aac374bc4af897c12955d0

```json
{
  "title": "MobileNetV3-L + ClothRand over three seeds",
  "status": "POST HOC. Requested by the supervisor after the seed-42 result was known. Exploratory.",
  "known before writing": "unseen worst case at seed 42, 10 epochs: 56.13. MobileNetV3-S + BroadRand: 53.71, 56.15, 54.57 (mean 54.81)",
  "models": {
    "D10": "10 epochs, recipe of A3 (AdamW 5e-4, wd 0.05, batch 64, cosine, label smoothing 0.1, real cloth tiles p = 0.5); seed 42 archived, seeds 43-44 new",
    "D30": "the same recipe for 30 epochs, the budget of the core models; seeds 42-44 new"
  },
  "outcome": "unseen worst case = lowest macro-F1 over HS1-HS5 within each seed, then the mean over the three seeds (as in the paper)",
  "rules": {
    "claim": "the sentence 'no model reached 55' may be used only if the three-seed means of D10, D30 and every core model are all below 55; otherwise it is dropped or limited to the models for which it holds",
    "comparison with BroadRand": "a difference is called 'shown' if the 95% seed-and-group bootstrap interval excludes 0; otherwise the two are reported as not separable",
    "both lengths are reported": "whichever is higher"
  },
  "limits fixed now": "the backbones differ (MobileNetV3-L against MobileNetV3-S), so this does not compare ClothRand with BroadRand as methods; three seeds are few"
}
```
