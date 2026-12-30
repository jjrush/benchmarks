"""Descriptive tables after dropping the interrupted module. Uses the same ledger checks as the registered tables."""

from collections import Counter, defaultdict
from math import fsum
from statistics import quantiles

import costs as cost
from effects import _ARMS, _CONTRASTS, _LANES, _OUTCOMES, _blocks, _draws, spearman

_DROP = {"Glimmer": 32, "Qwen 4": 12}
_EXTRA = {"Glimmer": [(18,)], "Qwen 4": [(4,), (6,), (4, 6)]}
_FEATURES = ("go_sources", "packages", "first_page_bytes")
_COUNTS = """passed normal sound late_sound timely verified timely_upper verified_upper timeout
    provider_error delivered reached registered_delivery no_call no_return dotted doubled unknown_name
    opening_error recovered same_batch_success missing_command missing_purpose unknown_status unconfirmed
    map_attempted generated page_confirmed page_early readback read_mod_first launched launches queries
    ambiguous probe_confirmed probe_early probe_target probe_seeded in_sequence read_target""".split()


def _panel(rows):
    cells, clusters = _blocks(rows)
    schedule, projects = {}, {}
    for r in rows:
        lane, i, case = r["lane"], r["index"], r["case"]
        if type(i) is not int or not 1 <= i <= 280 or (lane, i) in schedule:
            raise ValueError("invalid or repeated index")
        schedule[lane, i] = case
        meta = tuple(r[k] for k in _FEATURES)
        if projects.setdefault(case, meta) != meta:
            raise ValueError("project metadata drift")
    blocks = {}
    for lane in _LANES:
        for b in range(1, 41):
            cases = {schedule[lane, 7*(b-1)+i] for i in range(1, 8)}
            if len(cases) != 1:
                raise ValueError("split module block")
            blocks[lane, b] = cases.pop()
    if len({blocks[lane, b] for lane, b in _DROP.items()}) != 1:
        raise ValueError("interrupted blocks identify different modules")
    return cells, blocks, clusters


def _counts(lane, arm, rows):
    totals = {k: sum(r[k] for r in rows) for k in _COUNTS}
    for key in ("missing_keys", "empty_keys"):
        totals[key] = sum(bool(r[key]) for r in rows)
    claims = Counter(r["claim_loss"] for r in rows)
    losses = {"claim_loss_"+k: claims[k] for k in "missing overclaim unbacked contradicted unresolved".split()}
    if sum(losses.values()) != totals["timely"] - totals["verified"]:
        raise ValueError("claim loss count mismatch")
    return dict(lane=lane, arm=arm, assigned=len(rows), **totals, **losses)


def _effect(lane, arms, groups, draws, outcome, contrast):
    binary = len(contrast) == 3
    a, b = (contrast[0], contrast[2]) if binary else ("G", "D")
    diff = {c: r[outcome] - arms[b][c][outcome] for c, r in arms[a].items()}
    if not binary:
        for c in diff:
            diff[c] -= arms["F"][c][outcome] - arms["B"][c][outcome]
    n, net, freq = len(diff), sum(diff.values()), Counter(diff.values())
    sums = [sum(diff[c] for c in g) for g in groups]
    loo = [(net-s)/(n-len(g)) for g, s in zip(groups, sums)]
    boot = [sum(map(sums.__getitem__, indices))/size for indices, size in draws]
    cuts = quantiles(boot, n=40, method="inclusive")
    both = sum(arms[a][c][outcome] and arms[b][c][outcome] for c in diff) if binary else None
    return dict(lane=lane, outcome=outcome, contrast=contrast, n=n, clusters=len(groups),
                net=net, delta=net/n, loo_low=min(loo), loo_high=max(loo), boot_low=cuts[0],
                boot_high=cuts[-1], minus2=freq[-2], minus1=freq[-1], ties=freq[0],
                plus1=freq[1], plus2=freq[2], wins=freq[1] if binary else None,
                losses=freq[-1] if binary else None, both_pass=both, both_fail=freq[0]-both if binary else None)


def _correlations(lane, contrast, pairs):
    for metric in (*_OUTCOMES, "seconds", "elapsed_s", "input_tokens"):
        kept = [(a, b) for a, b in pairs if metric != "input_tokens" or (cost._complete(a) and cost._complete(b))]
        y = [a[metric]-b[metric] for a, b in kept]
        for feature in _FEATURES:
            x = [a[feature] for a, b in kept]
            rho = spearman(x, y)
            yield dict(lane=lane, contrast=contrast, feature=feature, metric=metric,
                       n=len(x), excluded=len(pairs)-len(x), rho=rho,
                       tied_items_x=sum(v for v in Counter(x).values() if v > 1),
                       tied_items_y=sum(v for v in Counter(y).values() if v > 1),
                       undefined="few pairs" if len(x)<2 else "constant ranks" if rho is None else "")


def _thresholds(rows, lane, arms, groups, omitted, dropped):
    times = {a: fsum(r["seconds"] for r in data.values()) for a, data in arms.items()}
    for r in cost.gates(rows, omit=dropped):
        if r["lane"] == lane:
            yield dict(omitted_blocks=",".join(map(str, omitted)), omitted_cases=",".join(sorted(dropped)),
                       clusters=len(groups), time_difference=times[r["arm"]]-times[r["control"]], **r)


def summarize(rows):
    """Accept the 560 in-memory join records in original schedule coordinates."""
    cells, blocks, clusters = _panel(rows)
    tables = defaultdict(list)
    for lane in _LANES:
        for extra in [(), *_EXTRA[lane]]:
            omitted = (_DROP[lane], *extra)
            dropped = {blocks[lane, b] for b in omitted}
            groups = [[c for c in g if c not in dropped] for g in clusters if set(g)-dropped]
            cases = [c for g in groups for c in g]
            arms = {a: {c: cells[lane, c, a] for c in cases} for a in _ARMS}
            table = "interruptions" if extra else "thresholds"
            tables[table].extend(_thresholds(rows, lane, arms, groups, omitted, dropped))
            if extra:
                continue
            draws = list(_draws(list(map(len, groups))))
            for arm, data in arms.items():
                group = list(data.values())
                tables["counts"].append(_counts(lane, arm, group))
                tables["cost"].append(cost._summary(lane, arm, group))
            for contrast in _CONTRASTS:
                for outcome in _OUTCOMES:
                    tables["effects"].append(_effect(lane, arms, groups, draws, outcome, contrast))
                if len(contrast) == 3:
                    a, b = contrast[0], contrast[2]
                    pairs = [(arms[a][c], arms[b][c]) for c in cases]
                    kept = [pair for pair in pairs if all(map(cost._complete, pair))]
                    for i, arm in enumerate((a, b)):
                        summary = cost._summary(lane, arm, [pair[i] for pair in kept])
                        tables["complete_pairs"].append(dict(contrast=contrast, excluded=len(cases)-len(kept), **summary))
                    if contrast in ("D-C", "G-F"):
                        tables["correlations"].extend(_correlations(lane, contrast, pairs))
    return {"untouched_"+name: data for name, data in tables.items()}
