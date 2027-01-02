"""Corrected external-set analysis of the article, recomputed from the per-image predictions of notebook 20.

Run from the repository root:  python analysis/external_corrected_analysis.py
Needs numpy, pandas and scipy. Writes to analysis/:
  external_contrasts.csv             differences between models with the planned interval (planned_lo, planned_hi) and the
                                     article's interval, which also includes seed variance (lo, hi)
  external_per_class_corrected.csv   per-class recall, precision, prediction share and confidence (replaces the external
                                     values of notebook 18)
Short names: LFN LeafFocusNet; Ab1 MobileNetV3-S + BroadRand; RRC Ab1 + RandomResizedCrop; Ab2 LeafFocusNet, box crop
without mask; C / Cs LabCrop + MobileNetV3-L / -S as run in stage 6; CF / CsF the same with the mask computed before padding;
tea m-EfficientNetB0-ECA; A MobileNetV3-L (seed 42 only); ending z: tested on box crops.
"""
import math, itertools, numpy as np, pandas as pd
from scipy.stats import t as T
D, EXT, OUT = "results/tables/posthoc_scale_check", "data/external_test.csv", "analysis"; SH = ["algal_spot", "brown_blight", "gray_blight", "healthy"]; SEEDS = [42, 43, 44]
e = pd.read_csv(EXT); p = pd.read_csv(f"{D}/external_predictions_per_image.csv")
S = {"LFN": "LeafFocusNet", "Ab1": "MobileNetV3-S + BroadRand", "RRC": "MobileNetV3-S + BroadRand + RandomResizedCrop", "Ab2": "LeafFocusNet (box crop, no mask)",
     "Ab1z": "MobileNetV3-S + BroadRand, tested on box crops", "RRCz": "MobileNetV3-S + BroadRand + RandomResizedCrop, tested on box crops",
     "Cs": "LabCrop + MobileNetV3-S (mask after padding, as published)", "CsF": "LabCrop + MobileNetV3-S (mask before padding)",
     "C": "LabCrop + MobileNetV3-L (mask after padding, as published)", "CF": "LabCrop + MobileNetV3-L (mask before padding)",
     "tea": "m-EfficientNetB0-ECA (Lien & Lai)", "A": "MobileNetV3-L"}
Y = e.label.map({c: i for i, c in enumerate(SH)}).values; G = e.group_id.values
V = {"all": np.ones(len(e), bool), "white": (e.subgroup == "white_paper_jpg").values, "removed": (e.subgroup == "background_removed_png").values}
L = {}
for (m, s), g in p.groupby(["model", "seed"]):
    k = [c for c, n in S.items() if n == m]; assert len(k) == 1, m
    g = g.set_index("md5_file"); assert g.index.is_unique and set(g.index) == set(e.md5_file); L[k[0], s] = g.loc[e.md5_file, SH].values
def f1(y, q, w=None):
    cm = np.bincount(y * 4 + q, weights=w, minlength=16).reshape(4, 4); d = cm.sum(0) + cm.sum(1)
    return 100 * np.mean(np.where(d > 0, 2 * np.diag(cm) / np.maximum(d, 1e-9), 0)[cm.sum(1) > 0])
seeds = lambda m: [42] if m == "A" else SEEDS
per = {(m, v): [f1(Y[k], L[m, s].argmax(1)[k]) for s in seeds(m)] for m in S for v, k in V.items()}
# 1. against the notebook's own table
nb = pd.read_csv(f"{D}/09_results_long.csv"); nb = pd.concat([nb, pd.read_csv(f"{D}/tables_published_analysis_corrected/09_final_results_long.csv")[["model", "set", "mean", "per_seed"]]])
mx = 0
for m in S:
    for v, st in (("all", "external"), ("white", "external_white_paper"), ("removed", "external_bg_removed")):
        r = nb[(nb.model == S[m]) & (nb.set == st)]; assert len(r), (m, v)
        mx = max(mx, max(abs(float(a) - b) for a, b in zip(str(r.per_seed.iloc[0]).split(","), per[m, v])))
print("largest difference from the notebook's per-seed scores:", round(mx, 3))
# 2. contrasts: planned interval (A9: groups, seeds pooled) and the article's interval (image SE + seed SE, Welch-Satterthwaite t)
def contrast(a, b, v, n=2000):
    k = V[v]; ug, inv = np.unique(G[k], return_inverse=True); y = np.tile(Y[k], 3); w3 = np.tile(inv, 3); rng = np.random.default_rng(0)
    qa, qb = (np.concatenate([L[m, s].argmax(1)[k] for s in SEEDS]) for m in (a, b)); bt = np.empty(n)
    for i in range(n):
        w = np.bincount(rng.integers(0, len(ug), len(ug)), minlength=len(ug)).astype(float)[w3]; bt[i] = f1(y, qa, w) - f1(y, qb, w)
    lo, hi = np.percentile(bt, [2.5, 97.5]); A, B = per[a, v], per[b, v]; g = (round(hi, 2) - round(lo, 2)) / 3.92; va, vb = np.var(A, ddof=1) / 3, np.var(B, ddof=1) / 3
    se2 = g * g + va + vb; df = se2 ** 2 / (va * va / 2 + vb * vb / 2); d = round(np.mean(A), 2) - round(np.mean(B), 2); h = T.ppf(.975, df) * math.sqrt(se2)
    return {"contrast": f"{a} - {b}", "set": v, "diff": round(d, 2), "se_img": round(g, 2), "se_seed": round(math.sqrt(va + vb), 2), "lo": round(d - h, 2), "hi": round(d + h, 2),
            "pooled_diff": round(f1(y, qa) - f1(y, qb), 2), "planned_lo": round(lo, 2), "planned_hi": round(hi, 2)}
pairs = [("LFN", "Ab1"), ("Ab2", "Ab1"), ("LFN", "Ab2"), ("RRC", "Ab1"), ("LFN", "RRC"), ("Ab1z", "Ab1"), ("RRCz", "RRC"), ("Ab2", "RRCz"), ("CsF", "Ab1"), ("Cs", "Ab1"), ("CsF", "Cs"), ("CF", "C"),
         ("LFN", "C"), ("LFN", "CF"), ("LFN", "CsF"), ("Ab2", "CsF"), ("Ab2", "CF"), ("Ab1", "C"), ("Ab1", "CF"), ("LFN", "tea"), ("Ab1", "tea")]
c = pd.DataFrame([contrast(a, b, v) for a, b in pairs for v in V]); c.to_csv(f"{OUT}/external_contrasts.csv", index=False); print(c.to_string())
# 3. per-class recall/precision/prediction share, confidence, shared errors (definitions of notebook 18)
core = ["LFN", "Ab1", "CF", "C", "CsF", "Cs", "tea", "A", "Ab2", "RRC"]; rows = []
for m in core:
    y = np.tile(Y, len(seeds(m))); lg = np.concatenate([L[m, s] for s in seeds(m)]); q = lg.argmax(1); z = np.exp(lg - lg.max(1, keepdims=True)); cf = (z / z.sum(1, keepdims=True)).max(1); ok = q == y
    rows.append({"model": m, **{f"rec_{k}": round(100 * (q[y == i] == i).mean(), 1) for i, k in enumerate(SH)}, **{f"prec_{k}": round(100 * (y[q == i] == i).mean(), 1) for i, k in enumerate(SH)},
                 **{f"share_{k}": round(100 * (q == i).mean(), 1) for i, k in enumerate(SH)}, **{f"f1_{k}": round(100 * 2 * ((q == i) & (y == i)).sum() / ((q == i).sum() + (y == i).sum()), 1) for i, k in enumerate(SH)},
                 "acc": round(100 * ok.mean(), 1), "conf": round(100 * cf.mean(), 1), "conf_wrong": round(100 * cf[~ok].mean(), 1), "wrong_ge_0.9": round(100 * (~ok & (cf >= .9)).mean(), 1)})
t = pd.DataFrame(rows).set_index("model"); t.to_csv(f"{OUT}/external_per_class_corrected.csv"); print(t.T.to_string())
for nm, six in (("LabCrop corrected", ["LFN", "Ab1", "CF", "CsF", "tea", "A"]), ("LabCrop as planned", ["LFN", "Ab1", "C", "Cs", "tea", "A"])):
    W = np.stack([L[m, 42].argmax(1) != Y for m in six]); n = W.sum(0); j = [(W[a] & W[b]).sum() / (W[a] | W[b]).sum() for a, b in itertools.combinations(range(6), 2)]
    print(nm, "| all six wrong %.1f | none wrong %.1f | Jaccard %.2f-%.2f |" % (100 * (n == 6).mean(), 100 * (n == 0).mean(), min(j), max(j)), {k: round(100 * (n[Y == i] == 6).mean(), 1) for i, k in enumerate(SH)})
