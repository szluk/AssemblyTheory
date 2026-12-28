"""Reproduce the correlation table and data plotted in Figures 3 and 4."""

from pathlib import Path
import numpy as np
import pandas as pd

D = Path(__file__).resolve().parents[1] / "data"
cols = ["ASI", "LZ76", "LZ77", "LZW", "RePair", "Sequitur"]
a = pd.read_csv(D / "binary.csv")
b = pd.read_csv(D / "M2b.csv").sort_values("source", kind="stable")
a["n"] = a.word.str.len()
b["n"] = b.sequence.str.len()
assert len(a) == 8190 and sum(a.n == 12) == 4096 and b.sequence.nunique() == 28000
assert b.groupby("source").size().tolist() == [1000] * 28


def rho(d):
    return d[cols].corr("spearman")["ASI"].iloc[1:]


def summarise(d, key):
    return pd.DataFrame({u: rho(v) for u, v in d.groupby(key)}).T


by = summarise(b, "source")
assert by.notna().all().all()
by.to_csv(D / "rho_by_source.csv", index_label="source", lineterminator="\n")
summarise(a[a.n >= 7], "n").to_csv(
    D / "rho_binary_7_12.csv", index_label="length", lineterminator="\n"
)
# Midranks in each length stratum, centred before pooling.
length = b.groupby("n")[cols].rank(method="average")
length -= length.groupby(b.n).transform("mean")
tab = pd.DataFrame(
    dict(
        binary=rho(a),
        binary12=rho(a[a.n == 12]),
        pooled=rho(b),
        length=length.corr().ASI.iloc[1:],
        source_mean=by.mean(),
    )
)
# Permute the centred, unit-norm ASI midranks within each source.
# Keep the original row order within tied source IDs to reproduce the permutation draws.
x = pd.read_csv(D / "M2b.csv").sort_values("source", kind="quicksort")
x = x.groupby("source")[cols].rank(method="average").to_numpy().reshape(28, 1000, 6)
x -= x.mean(1, keepdims=True)
x /= np.linalg.norm(x, axis=1, keepdims=True)
y = x[:, :, 0]
w = x[:, :, 1:].reshape(-1, 5) / 28
obs = y.ravel() @ w
assert np.allclose(obs, tab.source_mean)
rng = np.random.default_rng(42)
counts = np.zeros(5, dtype=int)
for j in range(100):
    t = rng.permuted(np.broadcast_to(y, (100, 28, 1000)), axis=2).reshape(100, -1) @ w
    counts += (abs(t) >= abs(obs)).sum(0)
tab["extreme"] = counts
tab["p_two_sided"] = (counts + 1) / 10001
tab["p_bonferroni"] = np.minimum(1, 5 * tab.p_two_sided)
tab.to_csv(D / "rho_summary.csv", index_label="score", lineterminator="\n")
print(
    tab.to_string(),
    by.LZW.describe(),
    (by.LZW > 0).sum(),
    (by.LZW.abs() < 0.1).sum(),
    by.idxmax(axis=1).value_counts(),
)
print(pd.__version__, np.__version__)
