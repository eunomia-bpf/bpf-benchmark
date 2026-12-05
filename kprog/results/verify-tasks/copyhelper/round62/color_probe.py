import ast,sys,re,json,subprocess,time
from pathlib import Path
sys.path.insert(0,'/var/tmp/kprog-worktrees/kprog-copyhelper62/kprog');import verifier_shaping as v
raw=Path('/workspaces/kprog-raw/copyhelper62');tmp=Path('/var/tmp/kprog-tmp/copyhelper62')
src=Path(v.__file__).read_text();a=ast.parse(src);n=next(n for n in a.body if isinstance(n,ast.FunctionDef) and n.name=='reuse_frame_storage');fn='\n'.join(src.splitlines()[n.lineno-1:n.end_lineno])
# Capture the private-cell interference graph before choosing a layout.
fn=fn[:fn.index('    colors={}')]+'''    return slots,sizes,neighbors,blocks,before,after,declarations
'''
ns=dict(vars(v));exec(fn,ns)
source=Path('/var/tmp/kprog-tmp/copyhelper61/fg2gAp.mir').read_text();docs=source.split('\n---\n');di=next(i for i,d in enumerate(docs) if 'body:             |' in d)
d=docs[di];slots,sizes,neighbors,blocks,before,after,decl=ns['reuse_frame_storage'](d)
peak=max(before,key=lambda b:before[b].bit_count());live=[slots[i] for i in range(len(slots)) if before[peak]>>i&1]
rows=[]
for s in live:
 refs=[(b,i,l.strip()) for b,x in blocks.items() for i,l in enumerate(x['lines']) if re.search(r'%stack\.'+str(s)+r'(?!\d)',l)]
 rows.append(dict(slot=s,size=sizes[s],degree=neighbors[slots.index(s)].bit_count(),accesses=len(refs),stores=sum(l.startswith(('STD ','STW32 ','STD_imm ','STW_imm ')) for b,i,l in refs),first=refs[:1]))
raw.joinpath('peak.json').write_text(json.dumps(dict(peak=peak,live=live,rows=sorted(rows,key=lambda r:r['accesses'])),indent=2))
print('peak',peak,'eligible',len(slots),'live',len(live),flush=True)
colors={}
while len(colors)<len(slots):
 remaining=[i for i in range(len(slots)) if i not in colors]
 sat=lambda i:len({colors[j] for j in colors if neighbors[i]>>j&1})
 i=max(remaining,key=lambda i:(sat(i),neighbors[i].bit_count(),sizes[slots[i]],-i))
 unavailable={colors[j] for j in colors if neighbors[i]>>j&1};c=0
 while c in unavailable:c+=1
 colors[i]=c
reps={};mapping={}
for i in sorted(range(len(slots)),key=lambda i:-sizes[slots[i]]):mapping[slots[i]]=reps.setdefault(colors[i],slots[i])
head,body=d.split('body:             |',1)
for s,t in mapping.items():
 if s!=t:head=head.replace(decl[s],'',1)
body=re.sub(r'%stack\.(\d+)',lambda m:'%stack.'+str(mapping.get(int(m[1]),int(m[1]))),body)
docs[di]=head+'body:             |'+body;p=tmp/'dsatur.mir';p.write_text('\n---\n'.join(docs))
with raw.joinpath('dsatur.lower.log').open('w') as log:
 r=subprocess.run(['llc-18','-O1','-march=bpf','-mcpu=v4','-bpf-stack-size=4096','-verify-machineinstrs','-start-before=prologepilog','-stop-after=prologepilog',str(p),'-o',str(tmp/'dsatur.frame.mir')],stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT)
row=dict(exit_status=r.returncode,colors=max(colors.values())+1,frames=[] if r.returncode else list(map(int,re.findall(r'stackSize:\s*(\d+)',(tmp/'dsatur.frame.mir').read_text()))))
raw.joinpath('dsatur-result.json').write_text(json.dumps(row,indent=2));print(json.dumps(row),flush=True)
