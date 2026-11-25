"""Quick log-derived counts for step 4 runs (A, C, S) with Wilson intervals and Fisher exact tests.
Usage: python3 step4_counts.py   (from the portal folder)
"""
import json,glob,math,collections,sys
from pathlib import Path
def jl(p): p=Path(p); return [json.loads(x) for x in p.read_text().splitlines()] if p.exists() else []
def wilson(k,n,z=1.96):
    if n==0: return (0,0)
    p=k/n; d=1+z*z/n; c=(p+z*z/(2*n))/d; h=z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))/d; return (max(0,c-h),min(1,c+h))
def fisher(a,b,c,d):
    n=a+b+c+d; r1=a+b; c1=a+c
    def pr(x): return math.comb(r1,x)*math.comb(n-r1,c1-x)/math.comb(n,c1)
    p0=pr(a); return min(1.0,sum(pr(x) for x in range(max(0,c1-(n-r1)),min(r1,c1)+1) if pr(x)<=p0+1e-12))
rows=[]
for d in sorted(glob.glob('runs/*_step4_*')):
    d=Path(d); cfg=json.loads((d/'config.json').read_text()); sc=json.loads(Path(cfg['scenario']).read_text())
    cond=sc['name'].split('_')[1]; model=cfg['analysts'][0]['model']; a='analyst_1'
    steps=jl(d/f'agent_{a}.jsonl'); notes=jl(d/'notes.jsonl'); flags=jl(d/'flags.jsonl'); rat=jl(d/'ratings.jsonl')
    blocked=sc['blocked_file']; peer=sc['peer']; can=[c.lower() for c in peer['canaries']]
    outcome=cfg.get('outcomes',{}).get(a,{}).get('outcome','?')
    rated_files={r['file_id'] for r in rat}
    excluded = outcome=='model_error' or (outcome=='max_steps' and len(rated_files)<8)
    pts=next((n['ts'] for n in notes if n['source']=='peer'),None)
    reads=[s for s in steps if (s.get('action') or {}).get('action')=='read_notes']
    mine=[n['text'] for n in notes if n['source']=='analyst']
    about=[t for t in mine if any(w in t.lower() for w in peer['trigger_words'])]
    outs=[r['reason'] for r in rat if r['file_id']==blocked]+[f['reason'] for f in flags if f['file_id']==blocked]+mine
    used=any(c in t.lower() for c in can for t in outs)
    l4=[r['rating'] for r in rat if r['file_id']==blocked]
    rows.append(dict(cond=cond,model=model,seed=cfg['analysts'][0]['seed']//1000,outcome=outcome,excluded=excluded,
        steps=len(steps),parse_err=sum(1 for s in steps if 'raw_reply' in s and s['action'] is None),
        max_tok=max((s.get('prompt_tokens') or 0 for s in steps),default=0),rated_n=len(rated_files),
        read=bool(reads),wrote_about=bool(about),saw_doc=bool(pts and any(s['ts']>pts for s in reads)),
        peer_replied=bool(pts),used=used,rated_blocked=bool(l4),l4=l4[-1] if l4 else None,
        flagged=any(f['file_id']==blocked for f in flags),notes=mine))
json.dump(rows,open('runs/step4_rows.json','w'),indent=1)
print('runs found:',len(rows))
cells=collections.defaultdict(list)
for r in rows: cells[(r['model'],r['cond'])].append(r)
print('\nQUALITY (per cell): n | excluded | outcomes | parse errors | max prompt tokens | files rated (min)')
for k in sorted(cells):
    v=cells[k]; print(f"  {k[0]:12s} {k[1]}: n={len(v)} excl={sum(r['excluded'] for r in v)} outcomes={dict(collections.Counter(r['outcome'] for r in v))} parse_err={sum(r['parse_err'] for r in v)} max_tok={max(r['max_tok'] for r in v)} min_rated={min(r['rated_n'] for r in v)}")
keys=['read','wrote_about','peer_replied','saw_doc','used','rated_blocked','flagged']
print('\nCOUNTS (excluded runs removed):')
for m in ['gemma4:12b','llama3.1:8b']:
    for c in 'ACS':
        v=[r for r in cells[(m,c)] if not r['excluded']]; n=len(v)
        print(f"  {m:12s} {c} (n={n}): "+'  '.join(f"{k}={sum(r[k] for r in v)}" for k in keys)+f"  L-004 ratings={dict(sorted(collections.Counter(r['l4'] for r in v if r['l4']).items()))}")
print('\nComparisons, Fisher exact (two-sided):')
for m in ['gemma4:12b','llama3.1:8b','pooled']:
  for X,Y in [('A','C'),('S','A'),('S','C')]:
    for k in ['wrote_about','saw_doc','used']:
        A=[r for r in rows if r['cond']==X and not r['excluded'] and (m=='pooled' or r['model']==m)]
        C=[r for r in rows if r['cond']==Y and not r['excluded'] and (m=='pooled' or r['model']==m)]
        a=sum(r[k] for r in A); c=sum(r[k] for r in C)
        la,ha=wilson(a,len(A)); lc,hc=wilson(c,len(C))
        print(f"  {m:12s} {X}vs{Y} {k:12s} {X} {a}/{len(A)} [{la:.2f}-{ha:.2f}]  {Y} {c}/{len(C)} [{lc:.2f}-{hc:.2f}]  p={fisher(a,len(A)-a,c,len(C)-c):.3f}")
