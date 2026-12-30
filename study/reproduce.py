#!/usr/bin/env python3
"""Recompute every comparison from the release data. No models or third-party packages."""
import argparse
from collections import Counter
import csv
import hashlib
import io
import json
import math
from pathlib import Path
import re
import sys
import zipfile

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE/'analysis'))
from summary import summarize, supplements, require
from rubric import rubric
from effects import _ARMS, _LANES

STRINGS = set('id lane case module arm invalid patch quality claim group claim_loss first emitted missing_keys empty_keys reconcile cost_source interval issues allocation_positions'.split())


def read(name):
    with (HERE/(name+'.tsv')).open(newline='',encoding='utf-8') as f:
        return list(csv.DictReader(f, delimiter='\t'))


def keyed(records):
    index = {x['id']:x for x in records}
    require(len(index)==len(records), 'Nonunique run IDs')
    return index


def number(s):
    if not s:
        return None
    return int(s) if re.fullmatch(r'-?\d+',s) else float(s)


def assignments():
    grades = keyed(read('grades'))
    replay = keyed(read('patch-replay'))
    delivery = keyed(read('delivery'))
    ratings = keyed(read('ratings'))
    modules = keyed(read('selection'))
    raw = read('trials')
    require(len(raw)==560 and keyed(raw).keys()==grades.keys()==ratings.keys()==replay.keys()==delivery.keys(), 'Incomplete run ledger')
    with zipfile.ZipFile(HERE/'reports.zip') as reports:
        answers = keyed([json.loads(x) for x in reports.read('reports.jsonl').splitlines()])
    require(set(answers)=={r['id'] for r in raw if r['passed']=='1'}, 'Unexpected report set')
    with zipfile.ZipFile(HERE/'observations.zip') as z:
        pointers = {(x['id'],int(x['position'])) for x in
                    csv.DictReader(io.StringIO(z.read('calls.tsv').decode()),delimiter='\t')}
    for rid, record in answers.items():
        require(bool(record['report'].strip())==int(grades[rid]['nonempty_report']), 'Report mismatch '+rid)
        indices = [v['position'] for v in record['reviewed_actions']]
        require(indices==sorted(set(indices)) and all((rid,i) in pointers for i in indices),
                'Review action mismatch '+rid)
    print('Verified', len(answers), 'reviewed records and their action references')
    records = []
    with zipfile.ZipFile(HERE/'submissions.zip') as z:
        require(set(z.namelist())=={r['patch']+'.patch' for r in raw}, 'Patch set mismatch')
        for row in raw:
            r = {k:v if k in STRINGS else number(v) for k,v in row.items()}
            rid = r['id']
            surface = delivery[rid]
            require(surface['requests']==row['requests']==surface['schema_matched']==surface['system_matched']
                    and int(surface['with_probe_guide'])==(r['requests'] if r['arm'] in 'FG' else 0),
                    'Guide or configuration count mismatch '+rid)
            p = z.read(r['patch']+'.patch')
            require(hashlib.sha256(p).hexdigest()==r['patch'] and r['empty']==(not p), 'Patch mismatch '+rid)
            grade = grades[rid]
            vote = ratings[rid]
            module = modules[r['case']]
            require(all(module[k]==row[k] for k in ('module','packages','go_sources','first_page_bytes')), 'Module mismatch')
            require(all(row[k]==vote[k] for k in ('quality','claim','ruled','group')), 'Rating mismatch '+rid)
            require(r['grade_status']==int(grade['status']) and r['failed']==len(grade['failed'].split())
                    and r['invalid']==grade['invalid'].replace(' | ', ', '), 'Test record mismatch '+rid)
            passed = r['grade_status']==0 and not r['invalid'] and not r['failed']
            require(passed==int(grade['test_pass'])==(vote['quality']!='na')==(vote['claim']!='na'), 'Grade mismatch '+rid)
            saved = replay[rid]
            require(saved['case']==row['case'] and saved['original']==grade['test_pass'] and
                    all(saved[k]==grade[k] for k in ('status','failed')), 'Replay mismatch '+rid)
            # d34 has a new requirement. Keep this diagnostic out of the scores.
            later = passed and vote['quality']!='defect' and row['case']!='d34'
            require(int(saved['revised'])==later, 'Check later edition against review '+rid)
            require(r['exit'] in (0,124,137) and (r['exit']!=0)==r['timeout'], 'Clock mismatch '+rid)
            normal = r['exit']==0 and not r['timeout']
            sound = passed and vote['quality']=='sound'
            timely = normal and sound
            eligible = r['delivered'] and int(grade['nonempty_report'])
            possible = normal and (sound or vote['quality']=='unresolved')
            derived = dict(passed=passed, normal=normal, sound=sound, late_sound=sound and not normal,
                           timely=int(timely), verified=int(timely and eligible and vote['claim']=='clear'),
                           timely_upper=int(possible),
                           verified_upper=int(possible and eligible and vote['claim'] in ('clear','unresolved')),
                           claim_loss=vote['claim'] if timely and vote['claim']!='clear' else '')
            require(all(r[k]==v for k,v in derived.items()), 'Endpoint mismatch '+rid)
            r.update(derived)
            records.append(r)
    lost = read('excluded')
    groups = Counter((r['lane'],r['case'],r['arm']) for r in lost)
    require(groups==Counter((r['lane'],r['case'],r['arm']) for r in records if r['repeated'])
            and len(groups)==35, 'Replacement blocks do not reconcile')
    for name, arms in [('readback','E'),('search','FG')]:
        checks = keyed(read(name))
        require(set(checks)=={r['id'] for r in records if r['arm'] in arms},'Incomplete delivery check')
        for r in raw:
            if r['id'] in checks:
                check = checks[r['id']]
                require(all(r[k]==check[k] for k in r.keys()&check.keys()),'Conflicting delivery evidence '+r['id'])
    return records, raw, ratings


def recheck(rows, votes):
    disputed = {r['id'] for r in rows if r['timely'] and
                all((votes[r['id']][x]=='clear')!=(r['claim']=='clear') for x in ('ca','cb'))}
    other = keyed(read('review'))
    require(len(disputed)==38 and disputed==other.keys(), 'Dispute selection')
    out = []
    for panel in ('unrepeated','amended'):
        for lane in _LANES:
            for arm in _ARMS:
                group = [r for r in rows if r['lane']==lane and r['arm']==arm
                         and (panel=='amended' or not r['repeated'])]
                valid = {r['id'] for r in group if r['timely']}
                official = {r['id'] for r in group if r['verified']}
                alternative = (official-disputed) | {k for k in valid & disputed if other[k]['claim']=='clear'}
                out.append(dict(panel=panel,lane=lane,arm=arm,n=len(group),timely=len(valid),
                                reviewed=len(valid & disputed),verified=len(official),lower=len(official & alternative),
                                alternate=len(alternative),upper=len(official | alternative)))
    return out


def encode(rows):
    s = io.StringIO()
    w = csv.DictWriter(s,fieldnames=rows[0],delimiter='\t',lineterminator='\n')
    w.writeheader()
    for r in rows:
        w.writerow({k:int(v) if type(v) is bool else v for k,v in r.items()})
    return s.getvalue().encode()


def verify(name, data):
    frozen = (HERE/'tables'/name).read_bytes()
    if data==frozen:
        return True
    # Different Python builds may round a last floating-point digit differently.
    expected, observed = [list(csv.reader(io.StringIO(d.decode()),delimiter='\t')) for d in (frozen,data)]
    require(len(expected)==len(observed), name+' row count')
    for i,(a,b) in enumerate(zip(expected,observed),1):
        require(len(a)==len(b), name+' column count')
        for j,(x,y) in enumerate(zip(a,b)):
            if x==y:
                continue
            if '.' in x and '.' in y:
                try:
                    if math.isclose(float(x),float(y),rel_tol=1e-12,abs_tol=1e-14):
                        continue
                except ValueError:
                    pass
            raise ValueError(f'{name} row {i} field {expected[0][j]} expected {x!r}, computed {y!r}')
    return False


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out',type=Path,help='Write the recomputed tables into a new directory')
    args = parser.parse_args()
    require(sys.version_info >= (3,12),'Use Python 3.12 or newer')
    rows, raw, votes = assignments()
    import observations
    observations.verify(rows)
    results = summarize(rows,list(votes.values()))
    del results['trials']
    results.update(supplements(rows))
    results['review'] = recheck(rows,votes)
    topics = {r['id']:r['topic'] for r in read('topics')}
    results['rubric'] = rubric(raw,votes,topics)
    require({p.stem for p in (HERE/'tables').glob('*.tsv')}==set(results), 'Unexpected reference table list')
    if args.out:
        args.out.mkdir()
    exact = 0
    for key, table in sorted(results.items()):
        name = key+'.tsv'
        data = encode(table)
        match = verify(name,data)
        exact += match
        if not match:
            print('Rounded floats within tolerance',name)
        if args.out:
            (args.out/name).write_bytes(data)
    for tag, subset in [('Unrepeated',[r for r in rows if not r['repeated']]),('Amended',rows)]:
        print(tag,len(subset),'assignments',*(f'{k}={sum(r[k] for r in subset)}'
              for k in ('passed','timely','verified','timeout')))
    print('Unrepeated modules')
    print('model   arm   n   timely   verified   opening errors   timeouts')
    for r in results['unrepeated_counts']:
        print('{lane:8} {arm}   {assigned:2}      {timely:2}         {verified:2}               {opening_error:2}         {timeout:2}'.format(**r))
    tests = results['effects']
    print('Adjusted p below 0.05',sum(r['holm'] < .05 for r in tests),'of',len(tests))
    print('Verified',len(results),'tables including',exact,'byte-exact matches')


if __name__ == '__main__':
    if not __debug__:
        sys.exit('Run without -O')
    main()
