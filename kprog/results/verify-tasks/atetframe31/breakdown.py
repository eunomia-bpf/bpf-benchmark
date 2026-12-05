from pathlib import Path
import sys,json,gzip,re,struct,collections,time
from elftools.elf.elffile import ELFFile
sys.path.insert(0,'/var/tmp/kprog-worktrees/kprog-atetframe31/kprog')
import verifier_shaping as v
R=Path('/workspaces/kprog-raw/atetframe31'); rows=[]
maps=json.loads(Path('/workspaces/kprog-raw/atetframe26/frame-map.json').read_text())
for mapping in maps:
 req=mapping['request'];p=next(Path('/workspaces/kprog-raw/atetframe26/baseline/gen').glob('*post-'+req+'/trusted_arm64.bpf.o'))
 with p.open('rb') as f:ins=list(struct.iter_unpack('<BBhi',ELFFile(f).get_section_by_name('kprobe/trusted').data()))
 n=len(ins);uses=[0]*n;defs=[0]*n;succ=[None]*n;pred=[[] for _ in ins];access=[]
 for i,(c,r,o,m) in enumerate(ins):
  cl=c&7;dst=r&15;src=r>>4
  if cl==1 and src==10 or cl in (2,3) and dst==10:
   size={0:4,8:2,16:1,24:8}[c&24];mask=((1<<size)-1)<<(-o-size)
   (uses if cl==1 else defs)[i]=mask;access.append((i,o,size,'read' if cl==1 else 'write'))
  if cl in (5,6):
   op=c&240;s=[] if op==0x90 else [i+1] if op==0x80 else [i+1+(m if cl==6 else o)] if op==0 else [i+1,i+1+o]
  else:s=[i+(2 if c==0x18 else 1)]
  succ[i]=[j for j in s if 0<=j<n]
  for j in succ[i]:pred[j].append(i)
 live=[0]*n;todo=collections.deque(range(n-1,-1,-1));queued=bytearray([1])*n
 while todo:
  i=todo.popleft();queued[i]=0;out=0
  for j in succ[i]:out|=live[j]
  new=uses[i]|(out&~defs[i])
  if new!=live[i]:
   live[i]=new
   for j in pred[i]:
    if not queued[j]:todo.append(j);queued[j]=1
 peak=max(range(n),key=lambda i:live[i].bit_count());pm=live[peak]
 text=gzip.decompress((Path('/workspaces/kprog-raw/atetframe26/mir')/(req+'.mir.gz')).read_bytes()).decode()
 doc=next(d for d in text.split('\n---\n') if 'body:             |' in d);head,body=doc.split('body:             |',1)
 refs=collections.defaultdict(list)
 for line in body.splitlines():
  for k in re.findall(r'%stack\.(\d+)',line):refs[int(k)].append(line.strip())
 u32=v.local_u32_stores(body);slots=[];totals=collections.Counter()
 for slot in mapping['slots']:
  off,size=slot['offset'],slot['size'];mask=((1<<size)-1)<<(-off-size)
  if not pm&mask:continue
  orig=slot['original_slot'];lines=refs[orig];decl=slot['eligibility_evidence'].get('declaration') or next((m[0] for m in re.finditer(r'^  - \{ id: '+str(orig)+r',.*?(?=^  - \{|^entry_values:)',head,re.M|re.S)), '')
  widths=collections.Counter()
  for line in lines:
   op=re.search(r'\b(STD_imm|STW_imm|STD|STW32|LDD|LDW32|LDH|LDB)\b',line)
   widths[op[1] if op else 'address']+=1
  if "'sroa" in decl or 'sroa' in decl:kind='tag word'
  elif 'type: spill-slot' in decl:
   kind='scalar spill' if orig in u32 or not (widths['STD'] or widths['LDD'] or widths['address']) else 'typed register spill (scalar/pointer unresolved)'
  elif widths['address']:kind='helper argument area'
  else:kind='typed pointer representative'
  active=[];start=None
  for i,x in enumerate(live):
   if x&mask and start is None:start=i
   elif not x&mask and start is not None:active.append([start,i-1]);start=None
  if start is not None:active.append([start,n-1])
  a=[x for x in access if x[1]<off+size and x[1]+x[2]>off]
  row=dict(offset=off,size=size,live_bytes=(pm&mask).bit_count(),slot=orig,kind=kind,proven_u32=orig in u32,accesses=dict(widths),live_ranges=active,first_access=a[0][0],last_access=a[-1][0],examples=lines[:2])
  slots.append(row);totals[kind]+=size
 row=dict(request='post-'+req,B=str(p),peak_B=peak,live_bytes=pm.bit_count(),allocated_peak_bytes=sum(s['size'] for s in slots),by_kind=dict(totals),slots=slots)
 rows.append(row);(R/'frame-breakdown.json').write_text(json.dumps(rows,indent=2)+'\n')
 print(req,'peak',peak,'live',pm.bit_count(),'kinds',dict(totals),flush=True)
(R/'breakdown.rc').write_text('0\n')
