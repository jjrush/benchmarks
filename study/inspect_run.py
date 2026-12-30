#!/usr/bin/env python3
"""Show one trial as JSON. The report and patch are data. Never execute their contents."""
import argparse
import csv
import hashlib
import io
import json
from pathlib import Path
import zipfile

BASE = Path(__file__).resolve().parent


def lookup(rows, key):
    return next(r for r in rows if r['id']==key)


def table(name, key):
    with (BASE/(name+'.tsv')).open(encoding='utf-8',newline='') as stream:
        return lookup(csv.DictReader(stream,delimiter='\t'),key)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('run',help='A run ID from trials.tsv such as R002')
    cli.add_argument('--patch',action='store_true',help='Include the submitted diff')
    cli.add_argument('--events',action='store_true',help='Include measured request and call rows')
    args = cli.parse_args()
    key = args.run
    try:
        t = table('trials', key)
    except StopIteration:
        cli.error('Unknown run ID')
    additions = json.loads((BASE/'prompts.json').read_bytes())[t['arm']]
    result = {'trial': t, 'task_text_included':False, 'condition_instructions':additions, 'grade':table('grades',key),
              'rating':table('ratings',key),'replay':table('patch-replay',key)}
    result['extra_system_guide'] = ((BASE/'probe-guide.txt').read_text(encoding='utf-8').strip()
                                    if t['arm'] in 'FG' else None)
    if t['passed']=='1':
        with zipfile.ZipFile(BASE/'reports.zip') as z:
            result['report_record'] = lookup(map(json.loads,z.read('reports.jsonl').splitlines()),key)
    if args.patch:
        with zipfile.ZipFile(BASE/'submissions.zip') as z:
            data=z.read(t['patch']+'.patch')
        if hashlib.sha256(data).hexdigest()!=t['patch']:
            cli.error('Patch hash mismatch')
        result['patch']=data.decode('utf-8',errors='replace')
    if args.events:
        with zipfile.ZipFile(BASE/'observations.zip') as z:
            for k in ('calls','requests','delivery','deltas'):
                stream=io.StringIO(z.read(k+'.tsv').decode('utf-8'))
                result[k]=[r for r in csv.DictReader(stream,delimiter='\t') if r['id']==key]
    print(json.dumps(result,ensure_ascii=False,indent=2))


if __name__=='__main__':
    main()
