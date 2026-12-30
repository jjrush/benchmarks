"""Descriptive cost and preliminary numerical checks for the study protocol."""

from decimal import Decimal
from math import fsum, isfinite

from effects import _ARMS, _CONTRASTS, _LANES, _OUTCOMES, _blocks

_CONTROLS = dict(B="A", C="AB", D="ABC", E="ADBC", F="AB", G="ADF")
_TOKENS = ("reused", "prefill", "decoded")


def _count(value):
    return type(value) is int and value >= 0


def _counter(r):
    n = r.get("requests")
    return (r.get("interval") in ("matched", "recovered")
            and _count(n) and r.get("counter_requests") == n
            and _count(r.get("counter_steps")) and r["counter_steps"] + n == r.get("decoded"))


def _complete(r):
    """A response account is independent of whether an idle interval was available."""
    n = r.get("requests")
    if (not _count(n) or not n or r.get("issues") != ""
            or not all(_count(r.get(k)) for k in (*_TOKENS, "input_tokens", "peak_input"))
            or r["input_tokens"] != r["reused"] + r["prefill"]
            or r["peak_input"] > r["input_tokens"]):
        return False
    if r.get("cost_source") == "interval":
        return (r["lane"] == "Glimmer" and r.get("interval") == "recovered"
                and _counter(r) and r.get("observed") == r.get("pi_receipts") == n-1)
    return (r.get("cost_source") == "response" and r.get("observed") == n
            and r.get("pi_receipts") in (n, n-1) and r.get("interval") != "counter mismatch"
            and (r.get("interval") != "matched" or _counter(r))
            and all(r.get(k+"_seen") == r[k] for k in _TOKENS))


def _data(rows):
    blocks, groups = _blocks(rows)
    for r in rows:
        for k in ("seconds", "stage_ms"):
            if type(r[k]) not in (int, float) or not isfinite(r[k]) or r[k] < 0:
                raise ValueError(f"invalid {k}")
    cases = [case for group in groups for case in group]
    return blocks, cases, groups


def _total(values, *, partial=False):
    numbers = [v for v in values if v is not None]
    if not numbers or (not partial and len(numbers) != len(values)):
        return None
    return sum(numbers) if all(type(v) is int for v in numbers) else fsum(numbers)


def _summary(lane, arm, rows):
    complete = [r for r in rows if _complete(r)]
    durations = [r for r in complete if r["cost_source"] == "response"
                 and r["duration_receipts"] == r["requests"]
                 and r["prompt_ms"] is not None and r["decode_ms"] is not None]
    counters = [r for r in complete if _counter(r)]
    result = dict(lane=lane, arm=arm, assigned=len(rows), complete=len(complete),
                  censored=len(rows)-len(complete), duration_complete=len(durations),
                  interval_recoveries=sum(r["cost_source"] == "interval" for r in complete),
                  checked_intervals=len(counters),
                  checked_decoded=_total([r["decoded"] for r in counters]),
                  counter_steps=_total([r["counter_steps"] for r in counters]),
                  first_token_adjustment=_total([r["counter_requests"] for r in counters]))
    for k in ("observed", "pi_receipts", "duration_receipts", *_OUTCOMES):
        result[k] = _total([r.get(k) for r in rows]) if rows else 0

    totals = {k: _total([r[k] for r in rows]) for k in ("seconds", "stage_ms")}
    totals["elapsed_s"] = _total([r["seconds"] + r["stage_ms"]/1000 for r in rows])
    totals["requests"] = _total([r.get("requests") for r in rows])
    for k in (*_TOKENS, "prompt_ms", "decode_ms"):
        source = complete if k in _TOKENS else durations
        totals[k] = _total([r[k] for r in source]) if len(source) == len(rows) else None
        covered = {r["case"] for r in source}
        totals[k+"_seen"] = _total(
            [r[k] if r["case"] in covered else r.get(k+"_seen") for r in rows], partial=True)
    for suffix in ("", "_seen"):
        for name, first, second in (("input_tokens", "reused", "prefill"),
                                    ("processing_ms", "prompt_ms", "decode_ms")):
            totals[name+suffix] = _total([totals[first+suffix], totals[second+suffix]])
    result["peak_input"] = (max((r["peak_input"] for r in complete), default=None)
                            if len(complete) == len(rows) else None)
    result["peak_input_seen"] = max((r["observed_peak"] for r in rows
                                     if r.get("observed_peak") is not None), default=None)
    result.update(totals)
    for k, total in totals.items():
        for outcome in _OUTCOMES:
            result[f"{k}_per_{outcome}"] = (total / result[outcome]
                                            if result[outcome] and total is not None else None)
    return result


def cost(rows):
    """All assigned costs, with success denominators including unmetered assignments."""
    blocks, cases, _ = _data(rows)
    return [_summary(lane, arm, [blocks[lane, case, arm] for case in cases])
            for lane in _LANES for arm in _ARMS]


def complete_pairs(rows):
    """Two rows per binary contrast, on a common token-complete subset only."""
    blocks, cases, _ = _data(rows)
    records = []
    for lane in _LANES:
        for contrast in _CONTRASTS:
            if len(contrast) != 3:
                continue
            arms = contrast[0], contrast[2]
            kept = [c for c in cases if all(_complete(blocks[lane, c, a]) for a in arms)]
            for arm in arms:
                stats = _summary(lane, arm, [blocks[lane, c, arm] for c in kept])
                records.append(dict(contrast=contrast, excluded=len(cases)-len(kept), **stats))
    return records


def _all(checks):
    if False in checks:
        return False
    return None if None in checks else True


def _clock(rows, stage):
    # Compare both proxies before rounding and without float summation drift.
    total = sum(Decimal(str(r["seconds"])) for r in rows)
    if stage:
        total += sum(Decimal(str(r["stage_ms"])) for r in rows) / 1000
    return total


def _comparison(candidate, control, groups):
    x, y = list(candidate.values()), list(control.values())
    both = x + y
    lane = x[0]["lane"]
    measured = all(map(_complete, both))
    strict = measured and (lane != "Glimmer" or all(map(_counter, both)))
    result = dict(complete_accounts=measured, strict_accounts=strict)
    for outcome in _OUTCOMES:
        diffs = {c: candidate[c][outcome] - control[c][outcome] for c in candidate}
        net = sum(diffs.values())
        result[outcome] = sum(r[outcome] for r in x)
        result["control_"+outcome] = sum(r[outcome] for r in y)
        result["net_"+outcome] = net
        result["loo_min_"+outcome] = net - max(sum(diffs[c] for c in g) for g in groups)
    stable = all(result["net_"+k] >= 0 and result["loo_min_"+k] >= 0 for k in _OUTCOMES)
    efficacy = stable and all(result["net_"+k] >= 2 for k in _OUTCOMES)
    a, b = result["verified"], result["control_verified"]
    result.update(stable_counts=stable, efficacy=efficacy, savings=None, saved_20pct=None,
                  loo_min_savings=None, loo_undefined=None, decode_ok=None,
                  seconds_ok=None, elapsed_ok=None, clock_disagreement=None,
                  economy=None, economy_with_stage=None, economy_strict=None)
    if not a or not b:
        return result
    for stage, key in ((False, "seconds_ok"), (True, "elapsed_ok")):
        result[key] = _clock(x, stage)*b <= _clock(y, stage)*a
    result["clock_disagreement"] = result["seconds_ok"] != result["elapsed_ok"]
    if not measured:
        return result
    result["decode_ok"] = sum(r["decoded"] for r in x)*b <= sum(r["decoded"] for r in y)*a
    u, v = (sum(r["prefill"] for r in arm) for arm in (x, y))
    if not v:
        return result
    # Cross-multiply token counts. Exactly 20% qualifies, exactly flat under omission does not.
    result["savings"] = (v*a - u*b) / (v*a)
    result["saved_20pct"] = 5*u*b <= 4*v*a
    savings = []
    for group in groups:
        ca, cb, cu, cv = a, b, u, v
        for case in group:
            ca -= candidate[case]["verified"]
            cb -= control[case]["verified"]
            cu -= candidate[case]["prefill"]
            cv -= control[case]["prefill"]
        if ca and cb and cv:
            savings.append((cv*ca - cu*cb) / (cv*ca))
    result["loo_min_savings"] = min(savings, default=None)
    result["loo_undefined"] = len(groups)-len(savings)
    if result["loo_undefined"]:
        return result
    common = stable and result["saved_20pct"] and result["decode_ok"] and min(savings) > 0
    result["economy"] = common and result["seconds_ok"]
    result["economy_with_stage"] = common and result["elapsed_ok"]
    result["economy_strict"] = result["economy"] if strict else None
    return result


def _reached(row):
    reached = row["reached"]
    if reached not in (True, False):
        raise ValueError("missing or nonbinary delivery")
    if row["arm"] in ("E", "G"):
        other = "readback" if row["arm"] == "E" else "probe_early"
        if reached != (row["page_early"] and row[other]):
            raise ValueError("joint delivery mismatch")
    return reached


def gates(rows, *, omit=()):
    """Preliminary checks only. Systematic harm and true guest time require review."""
    blocks, cases, groups = _data(rows)
    if omit:
        if not set(omit) < set(cases):
            raise ValueError("unknown or empty omission panel")
        cases = [c for c in cases if c not in omit]
        groups = [[c for c in group if c not in omit] for group in groups]
        groups = [group for group in groups if group]
    records = []
    for lane in _LANES:
        arms = {a: {c: blocks[lane, c, a] for c in cases} for a in _ARMS}
        for arm, controls in _CONTROLS.items():
            reached = sum(_reached(r) for r in arms[arm].values())
            comparisons = []
            for control in controls:
                stats = _comparison(arms[arm], arms[control], groups)
                record = dict(lane=lane, arm=arm, control=control, contrast=f"{arm}-{control}",
                              assigned=len(cases), reached=reached, delivery_ok=reached >= 32,
                              systematic_veto="manual review required", **stats)
                for suffix in ("", "_with_stage", "_strict"):
                    record["comparison_numeric"+suffix] = _all(
                        [record["delivery_ok"], stats["stable_counts"],
                         stats["efficacy"] or stats["economy"+suffix]])
                comparisons.append(record)
            for suffix in ("", "_with_stage", "_strict"):
                preliminary = _all([r["comparison_numeric"+suffix] for r in comparisons])
                for record in comparisons:
                    record["arm_numeric"+suffix] = preliminary
            records.extend(comparisons)
    return records
