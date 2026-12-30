"""Compute assignment, paired, cost, sensitivity and reviewer agreement tables."""
from collections import Counter
from statistics import median
from effects import _blocks, effects, spearman, _LANES as MODELS, _ARMS as ARMS
from costs import cost, complete_pairs, gates
from subset import summarize as unaffected
from unrepeated import summarize as unrepeated


def require(condition, message):
    if not condition:
        raise ValueError(message)


def first_repeat(lane):
    start = {'Glimmer': 218, 'Qwen 4': 78}[lane]
    return range(start, start+7)


SUM_FIELDS='passed normal sound late_sound timely verified timely_upper verified_upper timeout provider_error delivered empty ruled reached registered_delivery no_call no_return dotted doubled unknown_name opening_error recovered same_batch_success missing_command missing_purpose unknown_status unconfirmed map_attempted generated page_confirmed page_early readback read_mod_first launched launches queries ambiguous probe_confirmed probe_early probe_target probe_seeded in_sequence read_target guest_clock_gap allocation_error'.split()
def counts(rows):
    out=[]
    for lane in MODELS:
        for arm in ARMS:
            group=[r for r in rows if (r['lane'],r['arm'])==(lane,arm)]
            require(len(group)==40,'wrong cell')
            tally={k:sum(r[k] for r in group) for k in SUM_FIELDS}
            for k in ('missing_keys','empty_keys','reconcile','issues','invalid'):
                tally[k]=sum(bool(r[k]) for r in group)
            for field,values in [('claim_loss','missing overclaim unbacked contradicted unresolved'),
                                 ('quality','defect special unresolved')]:
                for val in values.split():
                    tally[field+'_'+val]=sum(r[field]==val for r in group)
            require(sum(n for k,n in tally.items() if k.startswith('claim_loss_'))==tally['timely']-tally['verified'],'claim losses')
            observed=[r for r in group if r['samples'] is not None]
            marks=[r['guest_last_token_ms'] for r in group if not r['guest_clock_gap']]
            out.append(dict(lane=lane,arm=arm,assigned=len(group),**tally,
                            client_coverage=len(observed),client_samples=sum(r['samples'] for r in observed) if observed else None,
                            multiple=sum(r['simultaneous'] for r in observed) if observed else None,
                            guest_mark_count=len(marks),guest_last_token_s=sum(marks)/1000 if marks else None,
                            median_seconds=median(r['seconds'] for r in group)))
    return out

def ties(xs):
    freq=Counter(xs)
    return sum(k>1 for k in freq.values()),sum(k for k in freq.values() if k>1)
def correlations(rows):
    blocks,groups=_blocks(rows)
    out=[]
    for lane in MODELS:
        for contrast in ('D-C','G-F'):
            for x in ('go_sources','packages','first_page_bytes'):
                for y in ('timely','verified','seconds','input_tokens','elapsed_s'):
                    xx=[];yy=[]
                    for g in groups:
                        for tag in g:
                            a,b=(blocks[lane,tag,c] for c in (contrast[0],contrast[2]))
                            require(a[x]==b[x],'project data drift')
                            if a[y] is not None and b[y] is not None:
                                xx.append(a[x]);yy.append(a[y]-b[y])
                    rho=spearman(xx,yy)
                    gx,nx=ties(xx);gy,ny=ties(yy)
                    out.append(dict(lane=lane,contrast=contrast,feature=x,metric=y,n=len(xx),excluded=40-len(xx),
                        tied_groups_x=gx,tied_items_x=nx,tied_groups_y=gy,tied_items_y=ny,
                        rho=rho,undefined='few pairs' if len(xx)<2 else 'constant ranks' if rho is None else '',
                        scope='extra stage sensitivity' if y=='elapsed_s' else 'registered'))
    return out

def sensitivity(rows,results,keep=None):
    blocks,groups=_blocks(rows)
    for r in results:
        s=r['contrast']
        signs=[(s[0],1),(s[2],-1)] if len(s)==3 else [('G',1),('D',-1),('F',-1),('B',1)]
        miss={1:0,-1:0}
        for g in groups:
            for tag in g:
                for arm,sign in signs:
                    q=blocks[r['lane'],tag,arm];y=r['outcome']
                    if keep is None or keep(q):
                        miss[sign]+=q[y+'_upper']-q[y]
        r.update(min_net_if_resolved=r['net']-miss[-1],max_net_if_resolved=r['net']+miss[1])
    return results

def reliability(votes):
    eligible=[r for r in votes if r['quality']!='na']
    out=[]
    for kind,keys,pos in [('code',('qa','qb'),'sound'),('report',('ca','cb'),'clear')]:
        for binary in (False,True):
            pairs=[tuple(int(r[k]==pos) if binary else r[k] for k in keys) for r in eligible]
            n=len(pairs)
            a,b=[Counter(p[i] for p in pairs) for i in (0,1)]
            same=sum(x==y for x,y in pairs)
            expected=sum(a[x]*b[x] for x in a)
            kappa=(same*n-expected)/(n*n-expected) if n*n!=expected else None
            out.append(dict(kind=kind,comparison=pos if binary else 'all',paired=n,same=same,
                            agreement=same/n if n else None,kappa=kappa))
    return out

def interruptions(rows):
    """Supplement only. Keep all seven conditions together and the absolute 32-delivery floor."""
    _blocks(rows)
    output=[]
    for lane,omit in [('Glimmer',(18,)),('Qwen 4',(4,)),('Qwen 4',(6,)),('Qwen 4',(4,6))]:
        selected=[r for r in rows if r['lane']==lane]
        cut=[r for r in selected if (r['index']-1)//7+1 in omit]
        dropped={r['case'] for r in cut}
        require(len(cut)==7*len(omit) and len(dropped)==len(omit),'incomplete incident block')
        kept=[r for r in selected if r['case'] not in dropped]
        for r in gates(rows,omit=dropped):
            if r['lane']!=lane:continue
            times={tag:sum(q['seconds'] for q in kept if q['arm']==tag) for tag in (r['arm'],r['control'])}
            output.append(dict(omitted_blocks=','.join(map(str,omit)),omitted_cases=','.join(sorted(dropped)),
                time_difference=times[r['arm']]-times[r['control']],**r))
    return output

def summarize(rows,ratings):
    return dict(trials=rows,counts=counts(rows),effects=sensitivity(rows,effects(rows)),
                cost=cost(rows),complete_pairs=complete_pairs(rows),thresholds=gates(rows),
                correlations=correlations(rows),agreement=reliability(ratings),interruptions=interruptions(rows))
def supplements(rows):
    tables={**unaffected(rows),**unrepeated(rows)}
    sensitivity(rows,tables['untouched_effects'],lambda r:r['index'] not in first_repeat(r['lane']))
    sensitivity(rows,tables['unrepeated_effects'],lambda r:not r['repeated'])
    # Exclude modules overlapping maintenance from the timing sensitivity check.
    for cell in tables['unrepeated_cost']:
        omit=(39,40) if cell['lane']=='Glimmer' else (15,)
        selected=[r for r in rows if (r['lane'],r['arm'])==(cell['lane'],cell['arm'])
                  and not r['repeated'] and (r['index']-1)//7+1 not in omit]
        require(len(selected)==36,'timing sensitivity denominator')
        cell.update(timing_omitted=','.join(map(str,omit)),timing_n=len(selected),
                    timing_seconds=sum(r['seconds'] for r in selected),
                    timing_elapsed_s=sum(r['elapsed_s'] for r in selected))
    for name in ['untouched_counts','unrepeated_counts','unrepeated_periods']:
        for cell in tables[name]:
            period=cell.get('period')
            subset=[r for r in rows if (r['lane'],r['arm'])==(cell['lane'],cell['arm'])
                    and (r['index'] not in first_repeat(r['lane']) if name=='untouched_counts'
                         else not r['repeated'])
                    and (not period or r['bounded']==(period=='bounded'))]
            require(len(subset)==cell['assigned'],'resource summary count')
            cell['allocation_error']=sum(r['allocation_error'] for r in subset)
    return tables
