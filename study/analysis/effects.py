"""Paired co-primary analyses for the 40-module development study in the study protocol."""

import csv
import random
import statistics
from collections import Counter, defaultdict
from functools import cache
from math import comb, fsum, isfinite
from pathlib import Path

_LANES = ("Glimmer", "Qwen 4")
_ARMS = "ABCDEFG"
_OUTCOMES = ("timely", "verified")
_CONTRASTS = "B-A C-A D-A E-A F-A G-A C-B D-B D-C E-D F-B G-D G-F (G-D)-(F-B)".split()


def spearman(x, y):
    """Rank correlation using average ranks for ties. Pass complete pairs only."""
    if len(x) != len(y):
        raise ValueError("unequal lengths")
    if len(x) < 2 or not all(map(isfinite, x)) or not all(map(isfinite, y)):
        return None
    try:
        return statistics.correlation(x, y, method="ranked")
    except statistics.StatisticsError:  # constant ranks
        return None


def _blocks(rows):
    with (Path(__file__).resolve().parents[1] / "selection.tsv").open(
            encoding="utf8", newline="") as source:
        ledger = list(csv.DictReader(source, delimiter="\t"))
    modules = {r["id"]: r["module"] for r in ledger}
    if not len(ledger) == len(modules) == len(set(modules.values())) == 40:
        raise ValueError("expected 40 distinct cases and modules")
    groups = defaultdict(list)
    for case, module in sorted(modules.items()):
        if module.startswith("github.com/BurntSushi/"):
            group = "BurntSushi"
        elif module.startswith("golang.org/x/") or module == "github.com/golang/geo":
            group = "golang"
        else:
            group = module
        groups[group].append(case)
    if sorted(map(len, groups.values())) != [1] * 35 + [2, 3]:
        raise ValueError("unexpected cluster structure")
    blocks = {}
    for row in rows:
        lane, case, arm = row["lane"], row["case"], row["arm"]
        key = lane, case, arm
        if lane not in _LANES or arm not in tuple(_ARMS) or key in blocks:
            raise ValueError(f"unknown or duplicate assignment {key}")
        if case not in modules or row["module"] != modules[case]:
            raise ValueError(f"case/module mismatch {key}")
        if any(type(row[k]) not in (bool, int) or row[k] not in (0, 1) for k in _OUTCOMES):
            raise ValueError(f"nonbinary outcome {key}")
        if row["verified"] > row["timely"]:
            raise ValueError(f"verified without timely code {key}")
        blocks[key] = row
    if len(blocks) != len(_LANES) * len(modules) * len(_ARMS):
        raise ValueError("incomplete assignments")
    return blocks, list(groups.values())


def _sign_flip(sums):
    counts = Counter({0: 1})
    for d in sums:
        shifted = Counter()
        for total, count in counts.items():
            shifted[total + d] += count
            shifted[total - d] += count
        counts = shifted
    observed = abs(sum(sums))
    return sum(c for t, c in counts.items() if abs(t) >= observed) / 2 ** len(sums)


def _mcnemar(w, l):
    n = w + l
    return min(1.0, 2 * sum(comb(n, k) for k in range(min(w, l) + 1)) / 2**n)


@cache
def _lower(k, n):
    """Lower endpoint of a two-sided 97.5% Clopper-Pearson interval."""
    if k == 0:
        return 0.0
    lo, hi = 0.0, 1.0
    for _ in range(60):
        p = (lo + hi) / 2
        tail = fsum(comb(n, i) * p**i * (1 - p)**(n-i) for i in range(k, n + 1))
        if tail < 0.0125:
            lo = p
        else:
            hi = p
    return lo


def _draws(sizes):
    rng = random.Random(202612302)
    for _ in range(20_000):
        indices = rng.choices(range(len(sizes)), k=len(sizes))
        yield indices, sum(map(sizes.__getitem__, indices))


def _summarize(values, contrast, groups, draws):
    binary = len(contrast) == 3
    if binary:
        a, _, b = contrast
        diffs = {k: v[a] - v[b] for k, v in values.items()}
    else:
        diffs = {k: (v["G"] - v["D"]) - (v["F"] - v["B"]) for k, v in values.items()}
    n, net = len(diffs), sum(diffs.values())
    freq = Counter(diffs.values())
    sums = [sum(diffs[k] for k in group) for group in groups]
    loo = [(net - s) / (n - len(group)) for s, group in zip(sums, groups)]
    boot = [sum(map(sums.__getitem__, indices)) / size for indices, size in draws]
    cuts = statistics.quantiles(boot, n=40, method="inclusive")
    result = dict(contrast=contrast, n=n, clusters=len(groups), net=net, delta=net/n,
                  minus2=freq[-2], minus1=freq[-1], ties=freq[0], plus1=freq[1], plus2=freq[2],
                  p=_sign_flip(sums), loo_low=min(loo), loo_high=max(loo),
                  boot_low=cuts[0], boot_high=cuts[-1], wins=None, losses=None,
                  both_pass=None, both_fail=None, mcnemar=None, cp_low=None, cp_high=None)
    if binary:
        w, l = freq[1], freq[-1]
        both = sum(v[a] and v[b] for v in values.values())
        # Upper(k,n) = 1 - lower(n-k,n). Combine opposite endpoints.
        result.update(wins=w, losses=l, both_pass=both, both_fail=freq[0] - both,
                      mcnemar=_mcnemar(w, l),
                      cp_low=_lower(w, n) - (1 - _lower(n-l, n)),
                      cp_high=(1 - _lower(n-w, n)) - _lower(l, n))
    return result


def effects(rows):
    """Return all 56 records. Signed differences and bounds are in proportion units."""
    blocks, groups = _blocks(rows)
    draws = list(_draws(list(map(len, groups))))
    records = []
    for lane in _LANES:
        for outcome in _OUTCOMES:
            values = {case: {a: blocks[lane, case, a][outcome] for a in _ARMS}
                      for group in groups for case in group}
            for contrast in _CONTRASTS:
                stats = _summarize(values, contrast, groups, draws)
                records.append(dict(lane=lane, outcome=outcome, **stats))
    running = 0.0
    for i, record in enumerate(sorted(records, key=lambda r: r["p"])):
        running = min(1.0, max(running, (len(records) - i) * record["p"]))
        record["holm"] = running
    return records
