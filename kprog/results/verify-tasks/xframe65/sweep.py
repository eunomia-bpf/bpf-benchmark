from pathlib import Path
from collections import deque,Counter
import json,re,gzip,subprocess,sys,shutil,hashlib,traceback
R=Path('/workspaces/kprog-raw/xframe65');W=Path('/var/tmp/kprog-worktrees/kprog-xframe65');S=Path('/var/tmp/kprog-tmp/xframe65/sweep')
sys.path.insert(0,str(W/'kprog'));import verifier_shaping as v
from frames import frames
S.mkdir(parents=True,exist_ok=True)
def write(name,data):
 p=R/name;p.write_text(json.dumps(data,indent=2)+'\n')
def inventory(text,key):
 report=[]
 token=re.compile(r'%stack\.(\d+)')
 direct=re.compile(r'\s*(?:(?:(?:STD|STW32) (?:killed )?\$[rw]\d+|(?:STD_imm|STW_imm) -?\d+), %stack\.(\d+), 0|(?:dead )?\$[rw]\d+ = (?:LDD|LDW32) %stack\.(\d+), 0)(?:, debug-location !\d+)?(?: :: .*)?')
 for d in text.split('\n---\n'):
  if 'body:             |' not in d:continue
  h,b=d.split('body:             |',1)
  cells={int(m[1]):dict(slot=int(m[1]),kind=m[2],size=int(m[3]),alignment=int(m[4]),references=0,first_line=None,last_line=None,address_or_partial=False) for m in re.finditer(r'^  - \{ id: (\d+),[^\n]*type: ([\w-]+), offset: -?\d+, size: (\d+), alignment: (\d+),',h,re.M)}
  eligible=set(cells)
  for i,line in enumerate(b.splitlines(),1):
   ids=set(map(int,token.findall(line)))
   for slot in ids:
    if slot not in cells:continue
    c=cells[slot];c['references']+=1;c['last_line']=i
    if c['first_line'] is None:c['first_line']=i
   m=direct.fullmatch(line)
   if ids and not m:
    eligible-=ids
    for slot in ids:
     if slot in cells:cells[slot]['address_or_partial']=True
  bits={slot:1<<i for i,slot in enumerate(sorted(eligible))};blocks=v.machine_blocks(b);effects={};parents={n:set() for n in blocks};uses={};kills={}
  for n,block in blocks.items():
   read=written=0
   for line in block['lines']:
    m=direct.fullmatch(line)
    if not m:continue
    slot=int(m[1] or m[2]);bit=bits.get(slot,0)
    if not bit:continue
    if m[1] and (cells[slot]['size']==4 or line.lstrip().startswith(('STD ','STD_imm '))):written|=bit
    elif m[2]:read|=bit&~written
   uses[n]=read;kills[n]=written
   for target in block['successors']:parents[target].add(n)
  before=dict.fromkeys(blocks,0);q=deque(blocks);queued=set(q)
  while q:
   n=q.popleft();queued.remove(n);out=0
   for target in blocks[n]['successors']:out|=before[target]
   incoming=uses[n]|(out&~kills[n])
   if incoming!=before[n]:
    before[n]=incoming
    for parent in parents[n]-queued:q.append(parent);queued.add(parent)
  for slot,c in cells.items():
   if slot not in bits:c['live_in_block_ranges']=None;continue
   bit=bits[slot];ranges=[]
   for n in sorted(n for n,mask in before.items() if mask&bit):
    if ranges and n==ranges[-1][1]+1:ranges[-1][1]=n
    else:ranges.append([n,n])
   c['live_in_block_ranges']=ranges
  report.append(dict(function=re.search(r'^name: *(.*)',h,re.M)[1],blocks=len(blocks),cells=list(cells.values()),method='CFG block-entry liveness for direct complete cells; lexical references recorded separately; address/partial cells have no inferred range'))
 with gzip.open(R/(key+'.cells.json.gz'),'wt') as f:json.dump(report,f)
 rows=['function\tslot\tkind\tsize\talignment\tfirst_reference_line\tlast_reference_line\treferences\tCFG_direct']
 for fn in report:
  for c in fn['cells']:rows.append('\t'.join(map(str,[fn['function'],c['slot'],c['kind'],c['size'],c['alignment'],c['first_line'],c['last_line'],c['references'],not c['address_or_partial']])))
 (R/(key+'.cells.tsv')).write_text('\n'.join(rows)+'\n')
 return [dict(function=x['function'],cells=len(x['cells']),kinds=dict(Counter(c['kind'] for c in x['cells']))) for x in report]
results=[]
for row in (R/'requests.tsv').read_text().splitlines():
 fields=row.split('\t');key=fields[0]+'-'+fields[2];root=R/'gen'/key;obj=root/'trusted_x86.bpf.o';src=R/'mir'/key/'trusted_x86.bpf.packed.mir.gz';result=dict(request=fields[2],source=json.load(open(R/'source.json')),passes=[]);results.append(result)
 if not obj.exists() or not src.exists():result['status']='generation or MIR capture unavailable';write('sweep-results.json',results);continue
 try:
  functions,chains,chain=frames(obj);result['baseline']=dict(B=str(obj),functions=functions,chains=chains,rounded_chain=chain)
  with gzip.open(src,'rt') as f:current=f.read()
  result['inventory']=inventory(current,key);result['status']='measuring';write('sweep-results.json',results)
  for name in ['fold_zero_frame_storage','rematerialize_frame_values','reuse_frame_storage','pack_byte_frame_storage']:
   docs=current.split('\n---\n');changes=[]
   for i,d in enumerate(docs):
    if 'body:             |' not in d:continue
    docs[i],c=getattr(v,name)(d)
    if c:changes.append(dict(document=i,changes=c))
   record=dict(name=name,changes=changes,retained=False);result['passes'].append(record)
   if not changes:record['status']='no changes';write('sweep-results.json',results);continue
   trial='\n---\n'.join(docs);mir=S/(key+'.'+name+'.mir');mir.write_text(v.compact_mir_debug(trial));new=R/(key+'.'+name+'.bpf.o')
   with (R/(key+'.'+name+'.llc.log')).open('w') as log:
    p=subprocess.run(['llc-18','-O1','-march=bpf','-mcpu=v4','-bpf-stack-size=4096','-start-before=prologepilog','-filetype=obj',mir,'-o',new],stdin=subprocess.DEVNULL,stdout=log,stderr=log)
   record['compiler_exit']=p.returncode
   if p.returncode:write('sweep-results.json',results);mir.unlink(missing_ok=True);continue
   functions,chains,n=frames(new);record.update(B=str(new),functions=functions,chains=chains,rounded_chain=n)
   p=subprocess.run(['python3','/workspaces/.agent-state/kprog-lanes/coordinator/tools/bsame.py',obj,new],stdin=subprocess.DEVNULL,capture_output=True,text=True);record['comparison']=p.stdout.strip();record['comparison_exit']=p.returncode
   if p.returncode not in (0,1):raise RuntimeError('comparison error: '+p.stderr[:200])
   if n<chain:
    current=trial;chain=n;record['retained']=True
    with gzip.open(R/(key+'.selected.mir.gz'),'wt') as f:f.write(current)
   mir.unlink(missing_ok=True);write('sweep-results.json',results)
  result.update(status='frame sweep complete; integration and first load pending',selected_chain=chain)
 except Exception as e:result.update(status='diagnostic error',error=str(e));(R/(key+'.error.log')).write_text(traceback.format_exc())
 write('sweep-results.json',results)
 print(result['request'],result['status'],result.get('selected_chain'),flush=True)
