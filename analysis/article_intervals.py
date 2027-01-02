"""Recomputes the 95% intervals of the article that include both image and training-seed variance.

Run from the repository root:  python analysis/article_intervals.py
Reads tables in results/tables/ and writes analysis/article_intervals.csv. Needs pandas and scipy.

Method (post hoc, approximate; the planned intervals are in the stage 5 and stage 6 tables):
  image SE = width of the 95% bootstrap interval over duplicate groups / 3.92
  seed SE  = sqrt(s_a^2 / 3 + s_b^2 / 3), with s the standard deviation over the three training seeds
  interval = difference of the seed means (each rounded to two decimals) +/- t * sqrt(image SE^2 + seed SE^2), Welch-Satterthwaite degrees of freedom

External-set contrasts are NOT computed here, because the stage 6 external scores are superseded.
They are in analysis/external_contrasts.csv (see external_corrected_analysis.py). Notebooks 22 and 23 compute their own.
"""
import math
import pandas as pd
from scipy.stats import t

R = "results/tables/"
rows = []


def add(source, comparison, metric, a, b, lo, hi, means=None):
    img = (hi - lo) / 3.92
    va, vb = pd.Series(a).var() / 3, pd.Series(b).var() / 3
    se2 = img ** 2 + va + vb
    df = se2 ** 2 / (va ** 2 / 2 + vb ** 2 / 2)
    ma, mb = means or (pd.Series(a).mean(), pd.Series(b).mean())
    d = round(ma, 2) - round(mb, 2)
    h = t.ppf(0.975, df) * math.sqrt(se2)
    rows.append(dict(source=source, comparison=comparison, metric=metric, difference=round(d, 2), se_image=round(img, 2),
                     se_seed=round(math.sqrt(va + vb), 2), ci_lo=round(d - h, 2), ci_hi=round(d + h, 2)))


# validation surfaces (stage 5)
s5 = pd.read_csv(R + "stage5/08a_per_seed.csv")
for r in pd.read_csv(R + "stage5/10_paired_differences_3seeds.csv").itertuples():
    a, b = r.comparison.split(" - ")
    col = {"worst of 5 sets": "unseen_worst_F1"}.get(r.metric, r.metric + "_F1")
    add("stage5", r.comparison, r.metric, s5[s5.model == a][col], s5[s5.model == b][col], r.ci_lo, r.ci_hi)

# in-domain test set (stage 6)
s6 = pd.read_csv(R + "stage6/09_final_results_long.csv").set_index(["model", "set"])
scores = lambda m: [float(x) for x in s6.loc[(m, "test"), "per_seed"].split(",")]
d6 = pd.read_csv(R + "stage6/10_paired_differences.csv")
for r in d6[(d6.set == "test") & (d6.seeds_a == d6.seeds_b) & (d6.seeds_a.astype(str).str.len() >= 8)].itertuples():
    a, b = r.comparison.split(" - ")
    add("stage6", r.comparison, "test", scores(a), scores(b), r.ci_lo, r.ci_hi,
        means=(s6.loc[(a, "test"), "mean"], s6.loc[(b, "test"), "mean"]))

# MobileNetV3-L + ClothRand with three seeds (notebook 21)
p = pd.read_csv(R + "posthoc_clothrand_3seeds/07_per_seed.csv")
for r in pd.read_csv(R + "posthoc_clothrand_3seeds/08_paired_differences.csv").itertuples():
    a, b = r.comparison.split(" - ")
    col = "unseen_worst" if "worst" in r.metric else r.metric
    add("posthoc_clothrand_3seeds", r.comparison, r.metric, p[p.model == a][col], p[p.model == b][col],
        r.ci_groups_lo, r.ci_groups_hi)

out = pd.DataFrame(rows)
out.to_csv("analysis/article_intervals.csv", index=False)
print(out.to_string())
