#!/usr/bin/env python3
"""Read the local CSVs as filtered JSON Lines without aggregating or hiding failures."""
import argparse
import csv
import json
from pathlib import Path
import sys

BASE = Path(__file__).resolve().parent
MATCH = ('study','suite','metric','model_variant','model','engine','gpu','context_tokens','effort','status','unit')


def read(name):
    with (BASE/name).open(encoding='utf-8',newline='') as stream:
        return list(csv.DictReader(stream))


def query(configs, terms, controls=False):
    def matches(row):
        return all(row[k].casefold()==v.casefold() for k,v in terms.items() if k!='tool')

    def key(row):
        return tuple(row[k] for k in MATCH)

    tool = terms.get('tool','').casefold()
    eligible = [r for r in configs if matches(r)]
    direct = [r for r in eligible if not tool or tool in r['tools'].casefold().split(' | ')]
    ids = {r['config_id'] for r in direct}
    keys = set(map(key,direct))
    return [r for r in eligible if r['config_id'] in ids or
            controls and tool and r['mode']=='Baseline' and key(r) in keys]


def main():
    args = argparse.ArgumentParser(description=__doc__)
    args.add_argument('filters',nargs='*',metavar='FIELD=VALUE',help='Exact configuration match. Use tool=Probe for one tag.')
    args.add_argument('--list',metavar='FIELD',help='List distinct field values on matching configurations')
    args.add_argument('--controls',action='store_true',help='Include baseline rows for the matching tool setups')
    args.add_argument('--rows',action='store_true',help='Individual records only. Summary-only conditions have no such records.')
    args.add_argument('--fields',help='Comma-separated output columns')
    opt = args.parse_args()
    configs = read('configurations.csv')
    keys = set(configs[0]) | {'tool'}
    terms = {}
    for term in opt.filters:
        k,sep,v = term.partition('=')
        if not sep or not v or k not in keys or k in terms:
            args.error('Expected a distinct configuration field and nonempty value, got '+term)
        terms[k]=v
    if opt.controls and 'tool' not in terms:
        args.error('--controls needs a tool=VALUE filter')
    matched = query(configs,terms,opt.controls)
    if not matched:
        args.error('No matching configurations')
    if opt.list:
        if opt.list not in keys or opt.rows or opt.fields:
            args.error('Use --list with a configuration field or tool, without --fields or --rows')
        values = (v for r in matched for v in
                  (r['tools'].split(' | ') if opt.list=='tool' else [r[opt.list]]))
        for value in sorted(set(values)-{''},key=str.casefold):
            print(value)
        return
    if opt.rows:
        ids = {c['config_id'] for c in matched}
        omitted = sum(c['basis']=='Summary' for c in matched)
        if omitted:
            print('Summary-only configurations omitted from individual rows:',omitted,file=sys.stderr)
        matched = [r for r in read('observations.csv') if r['config_id'] in ids]
        if not matched:
            args.error('No individual records. Query the configurations without --rows.')
    fields = opt.fields.split(',') if opt.fields else list(matched[0])
    unknown = set(fields)-matched[0].keys()
    if unknown:
        args.error('Unknown output field(s) '+', '.join(sorted(unknown)))
    for row in matched:
        print(json.dumps({k:row[k] or None for k in fields},ensure_ascii=False,separators=(',',':')))


if __name__=='__main__':
    main()
