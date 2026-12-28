"""Further checks for Section 6: backward reading, identical templates, spread of the scores and short words.
Takes a few minutes. Needs NumPy and pandas, as correlations.py does."""

from pathlib import Path
import numpy as np
import pandas as pd
from scores import vector

D = Path(__file__).resolve().parents[1] / "data"
cols = ["LZ76", "LZ77", "LZW", "RePair", "Sequitur"]
order = ["RePair", "Sequitur", "LZ77", "LZ76", "LZW"]

# Re-Pair and Sequitur equal ASI for every binary word up to length six (Figure 3 starts at seven).
a = pd.read_csv(D / "binary.csv")
short = a[a.word.str.len() <= 6]
assert (
    len(short) == 126
    and (short.RePair == short.ASI).all()
    and (short.Sequitur == short.ASI).all()
)

b = pd.read_csv(D / "M2b.csv")
b["template"] = b.source.map(
    pd.read_csv(D / "templates.csv").set_index("source").sequence
)
forward = b[cols]
backward = pd.DataFrame(
    [vector(s[::-1]) for s in b.sequence], columns=cols, index=b.index
)


def single(scores, key):
    """Spearman correlation of ASI with each score inside every group."""
    return pd.DataFrame(
        {
            k: scores.loc[g.index].corrwith(g.ASI, method="spearman")
            for k, g in b.groupby(key)
        }
    ).T


def within(x):
    """Root mean square of the standard deviations inside the 28 sources."""
    return np.sqrt(x.groupby(b.source).var().mean())


f, r, t = (
    single(forward, "source"),
    single(backward, "source"),
    single(forward, "template"),
)
assert len(f) == 28 and len(t) == 25
for x in (f, r):
    assert (x.idxmax(axis=1) == "RePair").all() and (x.idxmin(axis=1) == "LZW").all()
    assert list(x.mean().sort_values(ascending=False).index) == order

tab = pd.DataFrame(
    dict(
        forward_28=f.mean(),
        backward_28=r.mean(),
        forward_25_templates=t.mean(),
        pooled_backward=backward.corrwith(b.ASI, method="spearman"),
        sd_panel=forward.std(),
        sd_within=within(forward),
    )
)
tab.loc["ASI", ["sd_panel", "sd_within"]] = b.ASI.std(), within(b.ASI)
tab.to_csv(D / "correlation_checks.csv", index_label="score", lineterminator="\n")
print(tab.round(4).to_string())
assert (tab.forward_25_templates - tab.forward_28).abs().max() < 0.007

# Two-sided permutation test for the backward LZW mean, as in correlations.py but with 200,000 draws.
rng = np.random.default_rng(1)
null = np.zeros(200000)
for _, g in b.groupby("source"):
    x, y = [
        (v - v.mean()).to_numpy() for v in (backward.LZW[g.index].rank(), g.ASI.rank())
    ]
    x, y = x / np.linalg.norm(x), y / np.linalg.norm(y)
    for j in range(0, len(null), 1000):
        null[j : j + 1000] += rng.permuted(np.broadcast_to(y, (1000, 1000)), axis=1) @ x
hits = int((abs(null / 28) >= abs(r.LZW.mean()) - 1e-12).sum())
print(
    "Backward LZW mean",
    round(r.LZW.mean(), 4),
    "draws at least as large",
    hits,
    "of 200000, unadjusted p",
    round((hits + 1) / 200001, 4),
)
