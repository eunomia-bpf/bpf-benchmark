import bisect,collections,json
from pathlib import Path
R=Path('/workspaces/kprog-raw/copyhelper182')
j=json.loads((R/'instruction-evidence.json').read_text());records=json.loads((R/'btf.json').read_text())
source=Path('/var/tmp/kprog-tmp/copyhelper182/attribution.bpf.c').read_text().splitlines()
labels=json.loads((R/'native-labels.json').read_text());lk=[x[0] for x in labels]
counts=json.loads(__import__('gzip').open(R/'instruction-counts.json.gz','rt').read())
bytext=collections.defaultdict(list)
for i,t in enumerate(source,1):bytext[t].append(i)
last=None;attribution=[];mismatches=[]
for r in records:
 direct=r['file'].endswith('trusted_x86.bpf.c') and r['line']>0
 if direct:
  line=r['line']-4
  if not(1<=line<=len(source) and source[line-1]==r['text']):
   cand=bytext[r['text']]
   if cand:line=min(cand,key=lambda n:abs(n-line))
   else:mismatches.append(dict(B=r['B'],line=r['line'],text=r['text']));line=None
  if line:
   k=bisect.bisect_right(lk,line)-1
   last=labels[k][1] if k>=0 else None
 attribution.append(dict(B=r['B'],P=last,direct=direct,text=r['text'],line=r['line']))
keys=[x['B'] for x in attribution];groups=collections.defaultdict(lambda:dict(visits=0,top_B=[]))
for b,n in counts.items():
 b=int(b);k=bisect.bisect_right(keys,b)-1;r=attribution[k] if k>=0 else dict(P=None,direct=False,text='',line=0)
 key=hex(r['P']) if r['P'] is not None else 'unattributed';g=groups[key];g['visits']+=n;g['top_B'].append(dict(B=b,visits=n,line=r['line'],text=r['text']))
report=[]
for p,g in groups.items():report.append(dict(P=p,visits=g['visits'],share_percent=100*g['visits']/j['total_counter_visits'],top_B=sorted(g['top_B'],key=lambda x:-x['visits'])[:12]))
report.sort(key=lambda x:-x['visits'])
(R/'P-region-evidence.json').write_text(json.dumps(dict(generating_commit=j['generating_commit'],total_visits=j['total_counter_visits'],attribution='Native label preceding the closest generated-source BTF record; inline header records carry the preceding generated-source context in B order.',source_line_delta=-4,unmatched_generated_records=mismatches,regions=report),indent=2)+'\n')
print('unmatched generated records',len(mismatches))
for x in report[:6]:print(x['P'],x['visits'],round(x['share_percent'],3))
