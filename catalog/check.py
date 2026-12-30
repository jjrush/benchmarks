"""Check catalog integrity and the offline viewer. Requires the full release folder."""
from collections import Counter, defaultdict
import csv
import io
import json
from pathlib import Path
from statistics import median
import sys

ROOT = Path(__file__).resolve().parents[1]


def require(ok, message):
    if not ok:
        raise ValueError(message)


def load(name):
    with (ROOT/name).open(encoding='utf8',newline='') as f:
        values = list(csv.DictReader(f, delimiter='\t' if name.endswith('.tsv') else ','))
    require(all(None not in r and None not in r.values() for r in values),'Invalid width '+name)
    return values


def compact(rows):
    keys = list(rows[0])
    return [keys] + [[r[k] for k in keys] for r in rows]


def payload():
    data = {'configs':compact(load('catalog/configurations.csv')),
            'rows':compact(load('catalog/observations.csv'))}
    for key in ['counts','cost','effects','unrepeated_counts','unrepeated_cost','unrepeated_effects','review']:
        data[key] = compact(load('study/tables/'+key+'.tsv'))
    data['prompts'] = json.loads((ROOT/'study/prompts.json').read_bytes())
    data['guide'] = (ROOT/'study/probe-guide.txt').read_text(encoding='utf8').strip()
    # Keep data inert even if a field contains an HTML fragment.
    return json.dumps(data, ensure_ascii=False, separators=(',',':')).replace('<',r'\u003c').replace('&',r'\u0026')


def validate():
    configs = load('catalog/configurations.csv')
    rows = load('catalog/observations.csv')
    studies = load('catalog/studies.csv')
    index = json.loads((ROOT/'index.json').read_text(encoding='utf-8'))
    for table in index['tables']:
        data = load(table['file'])
        keys = {tuple(r[k] for k in table['primary_key']) for r in data}
        require(len(data)==len(keys)==table['records'], 'Index mismatch '+table['file'])
    require({r['study'] for r in configs}=={r['study'] for r in studies}, 'Missing study groups')
    for s in studies:
        cells = [r for r in configs if r['study']==s['study']]
        for k in ('suite','family','title','origin','metric','unit'):
            require({r[k] for r in cells}=={s[k]}, 'Study label '+s['study']+' '+k)
        for k in ('model','mode','tools','status'):
            values = {v for r in cells for v in r[k].split(' | ') if v}
            require(' | '.join(sorted(values))==s[k], 'Tags '+s['study']+' '+k)
        require(len(cells)==int(s['configurations']) and
                sum(r['basis']=='Summary' for r in cells)==int(s['summaries']) and
                sum(r['study']==s['study'] for r in rows)==int(s['individual_rows']), 'Group counts '+s['study'])
    for tag, ids in index['study_ids_by_tool'].items():
        expected = {r['study'] for r in configs if tag in r['tools'].split(' | ')}
        require(expected and sorted(expected)==ids,'Tool discovery mismatch '+tag)
    require(set(index['citation_fields'])<=configs[0].keys(),'Invalid citation fields')
    settings = {r['config_id']:r for r in configs}
    require(len(settings)==len(configs), 'Duplicate configuration')
    require(len({(r['config_id'],r['case'],r['repeat']) for r in rows})==len(rows),'Duplicate observation')
    grouped = defaultdict(list)
    for r in rows:
        cfg = settings[r['config_id']]
        require(all(cfg[k]==r[k] for k in ('study','origin','family','model','gpu','engine','arm','mode','tools','unit','metric','status')),
                'Identifier mismatch '+r['config_id'])
        require(r['ok'] in ('0','1'), 'Unscored assignment in the individual table')
        for k in ('disk','timely','verified','timeout','called','delivered','opening_error','repeated','page_received','source_hit'):
            require(r[k] in ('','0','1'), 'Expected a binary measure or blank')
        grouped[r['config_id']].append(r)
    for cfg in configs:
        key = cfg['config_id']
        subset = grouped[key]
        require(bool(subset)==(cfg['basis']=='Individual'), 'Record basis '+key)
        require(cfg['status']!='Invalid' or not cfg['ok'], 'Invalid score '+key)
        if subset:
            require(len(subset)==int(cfg['n']), 'Wrong count '+key)
            times = [float(r['seconds']) for r in subset if r['seconds']]
            require(len(times)==int(cfg['seconds_n'] or 0),'Time coverage '+key)
            if times:
                require(round(median(times),6)==float(cfg['median_seconds']),'Median '+key)
        for k in ('ok','timeout','called','delivered','timely','verified','disk','opening_error'):
            denominator = int(cfg[k+'_n'] or 0)
            require(denominator<=int(cfg['n']) and bool(denominator)==bool(cfg[k]), 'Denominator '+key)
            if denominator:
                require(0<=int(cfg[k])<=denominator,'Impossible result '+key)
            if subset:
                seen = [int(r[k]) for r in subset if r[k]]
                require(len(seen)==denominator and sum(seen)==int(cfg[k] or 0), 'Sum '+key+' '+k)
    by_trial = {r['id']:r for r in load('study/trials.tsv')}
    sources = load('study/sources.csv')
    cases = {r['id']:r['module'] for r in sources}
    require(len(cases)==len(sources)==40, 'Source record count')
    require(all(cases[t['case']]==t['module'] for t in by_trial.values()), 'Source record mismatch')
    notices = (ROOT/'study/NOTICES.txt').read_text(encoding='utf8')
    for src in sources:
        credit = src['notice_key']+' '+src['module']+' '+src['version']+'\n'
        require(notices.count(credit)==1, 'Notice key '+src['id'])
    latest = [r for r in rows if r['study']=='internal-go']
    require(len(latest)==len(by_trial)==len({r['run'] for r in latest})==560,'Private Go run identifiers')
    for r in latest:
        t = by_trial[r['run']]
        for k,v in dict(case='case',model='lane',timely='timely',verified='verified',seconds='seconds',
                        ok='timely',disk='passed',timeout='timeout',opening_error='opening_error',repeated='repeated',
                        input='input_tokens',output='decoded',cache_reused='reused',uncached_input='prefill',
                        quality='quality',claim='claim',requests='requests',peak_input='peak_input',
                        first_tool='first',scheduled_position='index').items():
            require(r[k]==t[v], 'Private Go trial mismatch '+r['run']+' '+k)
        require(r['arm'][0]==t['arm'],'Arm mismatch')
        expected = t['page_early'] if t['arm'] in 'DEG' else ''
        require(r['page_received']==expected,'Map delivery mismatch')
        expected = t['probe_early'] if t['arm'] in 'FG' else ''
        require(r['source_hit']==expected,'Source delivery mismatch')
        expected = t['reached'] if t['arm'] in 'CDEFG' else ''
        require(r['delivered']==expected,'Combined delivery mismatch')
    for c in configs:
        if c['study'] in ('early-editors','early-extra-edits'):
            affected = [r for r in grouped[c['config_id']] if r['changed']=='1']
            stale = sum(int(r['stale_write']) for r in affected)
            require(f'{stale}/{len(affected)} affected cases' in c['note'],'Editor denominator '+c['config_id'])
    for r in rows:
        if r['uncached_input'] and r['cache_reused']:
            require(int(r['input'])==int(r['uncached_input'])+int(r['cache_reused']), 'Client usage '+r['config_id'])
        if r['study']=='nav-map-search' and r['called']:
            require(int(r['early_target_hit'])<=int(r['source_hit'])<=int(r['called'])<=int(r['invocations']),
                    'Source delivery '+r['config_id'])
    first = [r for r in rows if r['study']=='first-response']
    require(sorted(int(r['scheduled_position']) for r in first)==list(range(1,28)), 'Opening sample')
    for r in first:
        require((r['first_tool']=='bash')==int(r['ok']) and
                int(r['uncached_input'])+int(r['cache_reused'])==int(r['input']),'Opening result')
    for prefix in ('','unrepeated_'):
        for cell in load('study/tables/'+prefix+'counts.tsv'):
            records = [r for r in latest if r['model']==cell['lane'] and r['arm'][0]==cell['arm']
                       and (not prefix or r['repeated']=='0')]
            require(len(records)==int(cell['assigned']), 'Private Go cohort mismatch')
            for k in ('timely','verified','timeout','opening_error'):
                require(sum(int(r[k]) for r in records)==int(cell[k]), 'Private Go outcome mismatch')
    summary = sum(r['basis']=='Summary' for r in configs)
    require(summary==index['format']['summary_only'],'Summary count')
    counts = Counter(r['origin'] for r in rows)
    for k,v in sorted(counts.items()):
        print(k,v,'individual records')
    print(len({r['study'] for r in configs}),'groups,',len(configs),'configurations,',summary,'summary only,',len(rows),'individual records')


if __name__=='__main__':
    validate()
    html = (ROOT/'index.html').read_text(encoding='utf-8')
    tag = '<script id="data" type="application/json">'
    require(html.count(tag)==1 and html.split(tag,1)[1].split('</script>',1)[0]==payload(), 'Stale viewer data')
    print('All figures and catalog rows in index.html match the release data.')
