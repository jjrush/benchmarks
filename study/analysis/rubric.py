"""Compare alternative scopes of claim review. Keep the frozen verdicts intact."""
from collections import Counter
from math import fsum

NARROW = {'search', 'cleanup', 'shell'}
BROAD = NARROW | {'exit', 'detail'}
TOPICS = sorted(BROAD | {'checks', 'diagnosis', 'suite', 'missing'})


def summarize(rows, votes, topics):
    T = [r for r in rows if int(r['timely'])]
    V = [r for r in T if int(r['verified'])]
    extra = [r for r in rows if int(r['normal']) and r['quality'] == 'defect']
    losses = Counter(topics.get(r['id'], r['claim']) for r in T if not int(r['verified']))
    assert set(losses) <= set(TOPICS) and sum(losses.values()) == len(T)-len(V)
    clear = [(votes[r['id']]['ca'] == 'clear', votes[r['id']]['cb'] == 'clear')
             for r in T if int(r['delivered'])]
    out = dict(n=len(rows), reached=sum(int(r['reached']) for r in rows),
               timely=len(T), verified=len(V), original_timely=len(T)+len(extra),
               original_verified=len(V)+sum(r['claim']=='clear' for r in extra),
               narrow=len(V)+sum(losses[k] for k in NARROW),
               broad=len(V)+sum(losses[k] for k in BROAD),
               either_clear=sum(any(pair) for pair in clear), both_clear=sum(all(pair) for pair in clear),
               complete=sum(r['cost_source'] != 'censored' for r in rows))
    for k in ('prefill', 'reused', 'decoded'):
        values = [int(r[k] or r[k+'_seen']) for r in rows if r[k] or r[k+'_seen']]
        out[k+'_min'] = sum(values) if values else ''
        out[k] = sum(values) if out['complete'] == len(values) == len(rows) else ''
    for k in ('seconds', 'elapsed_s'):
        out[k] = round(fsum(float(r[k]) for r in rows), 4)
    return dict(out, **{k: losses[k] for k in TOPICS})


def rubric(data, votes, topics):
    out = []
    for lane,n in [('Glimmer',38),('Qwen 4',37)]:
        for panel in ['unrepeated','amended']:
            population = [r for r in data if r['lane']==lane and (panel=='amended' or r['repeated']=='0')]
            assert len(population)==7*(n if panel=='unrepeated' else 40)
            for omit in ('','d34'):
                kept = [r for r in population if r['case']!=omit]
                cases = {r['case'] for r in kept}
                for arm in 'ABCDEFG':
                    rows = [r for r in kept if r['arm']==arm]
                    assert len(rows)==len(cases) and {r['case'] for r in rows}==cases
                    row = dict(lane=lane, panel=panel, omit=omit, arm=arm, **summarize(rows,votes,topics))
                    out.append(row)
    return out
