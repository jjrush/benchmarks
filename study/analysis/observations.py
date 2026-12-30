"""Cross-check randomized order, measured token splits and pre-edit delivery."""
from collections import defaultdict
import csv
import io
import re
from pathlib import Path
import random
import zipfile

BASE = Path(__file__).resolve().parents[1]
MODELS = {'Glimmer':'muse-glimmer-1.5-iq4r','Qwen 4':'qwen4-35b-a3b-compact'}


def order(names):
    rng = random.Random(202612301)
    tasks, labels = sorted(names), list('ABCDEFG')
    rng.shuffle(tasks)
    rng.shuffle(labels)
    square = [[labels[(k+i)%7] for k in [0,1,6,2,5,3,4]] for i in range(7)]
    start = rng.randrange(7)
    last = [square[(start+k)%7][::-1] for k in range(5)]
    rows = (square + [r[::-1] for r in square])*2 + square + last
    rng.shuffle(rows)
    orders = dict(zip(tasks,rows,strict=True))
    return {lane:[(key,arm) for key in (tasks if i==0 else tasks[20:]+tasks[:20])
                  for arm in orders[key][::1 if i==0 else -1]]
            for i,lane in enumerate(MODELS)}


def equal(result, field, value):
    if result[field]!=value:
        raise ValueError(f"{result['id']} {field} recorded {result[field]!r}, recomputed {value!r}")


def observations(z, name):
    groups = defaultdict(list)
    for r in csv.DictReader(io.StringIO(z.read(name+'.tsv').decode()),delimiter='\t'):
        groups[r['id']].append(r)
    return groups


def usage(row, records, delta):
    lane = row['lane']
    model = MODELS[lane]
    measured = []
    gaps = []
    for i,r in enumerate(records,1):
        if int(r['request'])!=i or (r['effort'],r['context'],r['output_cap'])!=('low','262144','32768'):
            raise ValueError('Request configuration changed')
        if r['model'] not in ('',model):
            raise ValueError('Deployment mismatch')
        if any(not r[k] for k in ('cache_n','prompt_n','predicted_n')):
            gaps.append(r)
            continue
        c,p,d = (int(r[k]) for k in ('cache_n','prompt_n','predicted_n'))
        if min(c,p,d)<0 or p+c==0 or d==0 or r['model']!=model or r['client_model']!=model:
            raise ValueError('Unconfirmed usage')
        expected = (c,p+c,d,p,c,0,d,p+c+d)
        fields = 'cache prompt_tokens output_tokens client_input client_cache_read client_cache_write client_output client_total'
        if tuple(int(r[k]) for k in fields.split())!=expected:
            raise ValueError('Inconsistent token split '+row['id'])
        measured.append(r)
    equal(row,'requests',len(records))
    for k in ('observed','pi_receipts','duration_receipts'):
        equal(row,k,len(measured))
    equal(row,'cost_source','censored' if gaps else 'response')
    for field,column,cast in [('reused','cache_n',int),('prefill','prompt_n',int),('decoded','predicted_n',int),
                              ('prompt_ms','prompt_ms',float),('decode_ms','predicted_ms',float)]:
        # Match the original request-by-request addition order, including for milliseconds.
        total = 0 if measured else None
        for request in measured:
            total += cast(request[column])
        equal(row,field+'_seen',total)
        equal(row,field,None if gaps else total)
    equal(row,'input_tokens',None if gaps else row['reused']+row['prefill'])
    peak = max((int(r['prompt_tokens']) for r in measured),default=None)
    equal(row,'observed_peak',peak)
    equal(row,'peak_input',None if gaps else peak)
    if lane=='Glimmer':
        if delta['version']!='2.11.0':
            raise ValueError('Unexpected engine version')
        if int(delta['requests'])!=len(records) or int(delta['refused']):
            equal(row,'interval','traffic')
        else:
            equal(row,'interval','matched')
            n = int(delta['requests'])
            for field,src in [('counter_steps','decoded'),('counter_requests','requests'),
                              ('reused','reused'),('prefill','prefilled'),('input_tokens','prompt')]:
                equal(row,field,int(delta[src]))
            equal(row,'decoded',int(delta['decoded'])+n)
    else:
        equal(row,'interval','unavailable')


def exposure(r, requests, calls, markers):
    equal(r,'calls',len(calls))
    equal(r,'map_attempted',bool(int(requests[-1]['maps'])))
    equal(r,'generated',bool(markers['generated_at']))
    equal(r,'launched',bool(int(requests[-1]['launches'])))
    equal(r,'launches',int(requests[-1]['launches']))
    equal(r,'no_call',not calls)
    equal(r,'emitted',markers['first'])
    equal(r,'first',calls[0]['tool'] if calls else '')
    equal(r,'opening_error',bool(calls and calls[0]['error']=='1'))
    equal(r,'doubled',markers['first']=='bash.bash')
    equal(r,'missing_keys',calls[0]['missing'] if calls else '')
    equal(r,'unconfirmed',sum(c['seen']=='0' for c in calls))
    boundary = int(markers['first_change'])
    def seen(index):
        if index>len(requests):
            return False
        q = requests[index-1]
        return bool(q['model'] and q['prompt_tokens'] and q['output_tokens'])
    for i,c in enumerate(calls,1):
        n = int(c['next_request'])
        if (i!=int(c['position']) or (c['before_change']=='1')!=(n<boundary)
            or c['seen']=='1' and (not seen(n) or c['returned']!='1')):
            raise ValueError('Bad delivery record '+r['id'])
        if any(c[k]=='1' for k in ('page','explicit_page','module_read','source','read_target')):
            if c['seen']!='1' or c['error']!='0':
                raise ValueError('Credited unsuccessful tool')
    def turns(key):
        return [int(c['next_request']) for c in calls if c[key]=='1']
    pages, search = turns('page'), turns('source')
    mod = bool(calls and calls[0]['module_read']=='1' and calls[0]['before_change']=='1')
    equal(r,'read_mod_first',mod)
    equal(r,'page_confirmed',bool(pages))
    equal(r,'probe_confirmed',bool(search))
    for key,field in [('page','page_early'),('explicit_page','readback'),('source','probe_early'),
                      ('target','probe_target'),('seeded','probe_seeded'),('read_target','read_target')]:
        equal(r,field,any(n<boundary for n in turns(key)))
    equal(r,'queries',sum(int(c['queries'] or 0) for c in calls))
    equal(r,'ambiguous',sum(c['queries']=='0' for c in calls))
    equal(r,'in_sequence',any(a<b<boundary for a in pages for b in search))
    delivered = dict(A=seen(1),B=seen(1),C=mod,D=r['page_early'],E=r['page_early'] and r['readback'],
                     F=r['probe_early'],G=r['page_early'] and r['probe_early'])
    equal(r,'reached',delivered[r['arm']])


def verify(rows):
    with zipfile.ZipFile(BASE/'observations.zip') as z:
        requests, calls, deltas, markers = [observations(z, name) for name in ['requests','calls','deltas','delivery']]
    keys = {r['id'] for r in rows}
    if (set(requests)!=keys or not set(calls)<=keys or set(markers)!=keys or
        set(deltas)!={r['id'] for r in rows if r['lane']=='Glimmer'}):
        raise ValueError('Run keys differ')
    plan = order({r['case'] for r in rows})
    # The messages are private. Compare recorded digests for the same assignment.
    messages = {}
    for row in rows:
        rid = row['id']
        task, arm = plan[row['lane']][row['index']-1]
        equal(row,'case',task)
        equal(row,'arm',arm)
        marker, = markers[rid]
        digest = marker['task_hash']
        if not re.fullmatch(r'[0-9a-f]{64}',digest):
            raise ValueError('Invalid task digest '+rid)
        if messages.setdefault((task,arm),digest)!=digest:
            raise ValueError('Mismatched task digests '+rid)
        usage(row,requests[rid],deltas[rid][0] if rid in deltas else None)
        exposure(row,requests[rid],calls[rid],marker)
    if len(messages)!=280 or len(set(messages.values()))!=280:
        raise ValueError('Unexpected number of assignment digests')
    print('Verified arm order, 280 paired request digests,',sum(map(len,requests.values())),
          'requests and',sum(map(len,calls.values())),'tool calls')
