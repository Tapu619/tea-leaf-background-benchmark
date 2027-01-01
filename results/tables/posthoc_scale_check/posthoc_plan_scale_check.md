# Post hoc analysis plan

Written (UTC): 2027-01-01T15:09:13+00:00

SHA-256 of the JSON block: 7c132ad62bc94dd1ab76c2d81756ef5aa81007292e7e5616226756169595ea78

```json
{
  "title": "Does leaf scale explain the external advantage of the isolating models?",
  "status": "POST HOC. Requested by the supervisor after the external results were known. Exploratory, not confirmatory.",
  "technical failure corrected here": "notebook 17 named cached external images without the file extension, so the .jpg and the .png of 147 names shared one cached image (294 of 728 rows). Here every photograph has its own name, its MD5 is checked, and all archived models are rescored. The scoring rules and statistics of A9 are unchanged. The published external numbers are kept in the record next to the corrected ones",
  "known before writing": "published external macro-F1 (3-seed means, affected by the mix-up): LeafFocusNet 40.92, MobileNetV3-S + BroadRand 30.41; no external result existed for Ab2 or for RandomResizedCrop. On 4 of 4 white-paper example photos checked, the archived LabCrop mask covered the whole photo, because black padding was added before the mask was computed",
  "models (3 seeds: 42, 43, 44)": {
    "Ab1": "MobileNetV3-S + BroadRand, archived checkpoints",
    "LFN": "LeafFocusNet, archived checkpoints",
    "Ab2": "box crop without mask; seed 42 archived (locator seed 42); seeds 43-44 trained here with the archived locator of the same seed; recipe of A6",
    "LabCrop (secondary)": "archived checkpoints of both LabCrop models, tested with the archived external crops and with crops whose mask is computed before padding; nothing else changes",
    "Ab1RRC": "recipe of Ab1 (30 epochs, AdamW 5e-4, wd 0.05, cosine, label smoothing 0.1, BroadRand p = 0.8) with RandomResizedCrop applied after the background change"
  },
  "RandomResizedCrop": "torchvision defaults: area 0.08-1.0, aspect ratio 3/4-4/3, 10 attempts. One addition: a crop must keep at least 50% of the leaf mask, otherwise it is redrawn; the whole image is used after 10 failures. Reason: the median leaf covers about 10% of the image, so unconstrained crops would sometimes carry a disease label without the diseased leaf",
  "outcome": "external macro-F1, 4 shared classes, as A9. Primary: all 728 images. Secondary: the two subgroups",
  "contrasts": {
    "cropping": "Ab2 - Ab1",
    "masking": "LFN - Ab2",
    "scale augmentation": "Ab1RRC - Ab1",
    "test-time zoom (secondary)": "Ab1+zoom - Ab1 and Ab1RRC+zoom - Ab1RRC",
    "remaining gap": "LFN - Ab1RRC",
    "LabCrop mask fault (secondary)": "LabCrop + MobileNetV3-S with the corrected mask minus the archived version, and each of the two minus Ab1; the same correction for MobileNetV3-L"
  },
  "intervals": "95% bootstrap (2,000) over duplicate groups AND training seeds; groups-only interval also shown. Three seeds are few, so seed variance is still likely to be understated",
  "rule": "an effect is called 'shown' if the difference is >= 2.0 points and the seed-and-group interval lies above 0; otherwise 'not shown' (which is not proof of no effect)",
  "reading": {
    "cropping shown, scale augmentation shown": "consistent with scale explaining part of the advantage; report the size of both effects",
    "cropping shown, scale augmentation not shown": "cropping helps, but scale augmentation alone does not reproduce it; cropping also centres the leaf and removes surroundings, so scale is not isolated",
    "cropping not shown, scale augmentation shown": "scale augmentation helps whole-image models, but the advantage of LeafFocusNet is not attributed to its crop",
    "neither shown": "no evidence here that scale explains the advantage"
  },
  "limits fixed now": "RandomResizedCrop only enlarges leaves and also adds shifts and partial views; cropping also changes centring and surroundings. Neither is a pure test of scale. Every result is reported whatever its direction"
}
```
