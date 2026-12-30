"""Unrepeated modules after all interruptions."""

from collections import defaultdict

import costs as cost
from effects import _ARMS, _CONTRASTS, _LANES, _OUTCOMES, _draws
import subset as prior

_DROP = {"Glimmer": (32, 38), "Qwen 4": (12, 14, 16)}
_FIRST_BOUNDED = {"Glimmer": 39, "Qwen 4": 15}


def _periods(lane, arms, blocks):
    for period, span in (("original", range(1, _FIRST_BOUNDED[lane])),
                         ("bounded", range(_FIRST_BOUNDED[lane], 41))):
        cases = [blocks[lane, i] for i in span if i not in _DROP[lane]]
        for arm, data in arms.items():
            rows = [data[c] for c in cases]
            account = cost._summary(lane, arm, rows)
            stats = {k: account[k] for k in ("assigned", "complete", "censored", "duration_complete",
                                            "seconds", "elapsed_s", "prefill", "prefill_seen")}
            for k in ("timeout", "provider_error", "opening_error", "no_call", "reached", "delivered"):
                stats[k] = sum(r[k] for r in rows)
            for k in _OUTCOMES:
                diffs = [data[c][k] - arms["A"][c][k] for c in cases]
                stats[k] = account[k]
                stats["wins_"+k] = diffs.count(1)
                stats["losses_"+k] = diffs.count(-1)
                stats["net_"+k] = sum(diffs)
                stats["delta_"+k] = sum(diffs)/len(cases)
            yield dict(lane=lane, period=period, arm=arm, control="A", **stats)


def summarize(rows):
    """Pass all 560 joined assignments with their original one-based indices."""
    cells, blocks, clusters = prior._panel(rows)
    # The first repeat is the same module. Each later repeat has an unrepeated peer.
    if (blocks["Glimmer", 38] != blocks["Qwen 4", 18] or
            blocks["Qwen 4", 14] != blocks["Glimmer", 34] or
            blocks["Qwen 4", 16] != blocks["Glimmer", 36]):
        raise ValueError("unexpected peer for an interrupted module")
    tables = defaultdict(list)
    for lane in _LANES:
        for extra in [(), *prior._EXTRA[lane]]:
            omitted = (*_DROP[lane], *extra)
            dropped = {blocks[lane, b] for b in omitted}
            groups = [[c for c in g if c not in dropped] for g in clusters if set(g)-dropped]
            cases = [c for g in groups for c in g]
            arms = {a: {c: cells[lane, c, a] for c in cases} for a in _ARMS}
            table = "interruptions" if extra else "thresholds"
            tables[table].extend(prior._thresholds(rows, lane, arms, groups, omitted, dropped))
            if extra:
                continue
            tables["periods"].extend(_periods(lane, arms, blocks))
            draws = list(_draws(list(map(len, groups))))
            for arm, data in arms.items():
                group = list(data.values())
                tables["counts"].append(prior._counts(lane, arm, group))
                tables["cost"].append(cost._summary(lane, arm, group))
            for contrast in _CONTRASTS:
                for outcome in _OUTCOMES:
                    tables["effects"].append(prior._effect(lane, arms, groups, draws, outcome, contrast))
                if len(contrast) != 3:
                    continue
                a, b = contrast[0], contrast[2]
                pairs = [(arms[a][c], arms[b][c]) for c in cases]
                kept = [pair for pair in pairs if all(map(cost._complete, pair))]
                for i, arm in enumerate((a, b)):
                    summary = cost._summary(lane, arm, [pair[i] for pair in kept])
                    tables["complete_pairs"].append(dict(contrast=contrast, excluded=len(cases)-len(kept), **summary))
                if contrast in ("D-C", "G-F"):
                    tables["correlations"].extend(prior._correlations(lane, contrast, pairs))
    return {"unrepeated_"+name: data for name, data in tables.items()}
