"""Compute byte-level read-before-overwrite paths for private machine spills."""
import collections,importlib.util,json,re,sys
from pathlib import Path
R=Path('/workspaces/kprog-raw/xframe160');W=Path('/var/tmp/kprog-worktrees/kprog-xframe160')
sys.path.insert(0,str(W/'kprog'))
spec=importlib.util.spec_from_file_location('shape',W/'kprog/verifier_shaping.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
p=next(Path('/var/tmp/kprog-tmp/xframe160/generation').glob('*/generated/trusted_x86.bpf.packed.mir'));text=p.read_text();head,body=text.split('body:             |',1);blocks=m.machine_blocks(body)
mapping=json.loads((R/'final-spill-mapping.json').read_text());nodes=dict(re.findall(r'^  !(\d+) = (.*)$',head,re.M));sites={}
for number,b in blocks.items():
 for i,line in enumerate(b['lines']):
  d=re.search(r'debug-location !(\d+)',line)
  if d:
   n=nodes.get(d[1],'');l=re.search(r'!DILocation\(line: (5809|5811),',n)
   if l:sites.setdefault(int(l[1]),(number,i))
report=[]
for source_line,start in sites.items():
 for offset,slotinfo in mapping.items():
  slot=slotinfo['slot'];access={};unknown=[]
  for number,b in blocks.items():
   for i,line in enumerate(b['lines']):
    if not re.search(r'%stack\.'+str(slot)+r'(?!\d)',line):continue
    a=re.search(r'(LDD|LDW32|LDH32|LDB32|STD_imm|STD|STW32|STH32|STB32) (?:.*?, )?%stack\.'+str(slot)+r', (-?\d+)',line)
    if not a:unknown.append(dict(block=number,line=i,instruction=line));continue
    op,displ=a[1],int(a[2]);width=8 if op.startswith(('LDD','STD')) else 4 if 'W32' in op else 2 if 'H32' in op else 1
    if displ<0 or displ+width>8:unknown.append(dict(block=number,line=i,instruction=line));continue
    access[number,i]=(op.startswith('ST'),((1<<width)-1)<<displ,line)
  q=collections.deque([(start[0],start[1],255)]);seen=set();reads={};writes={}
  while q:
   number,i,mask=q.popleft()
   if (number,i,mask) in seen:continue
   seen.add((number,i,mask));b=blocks[number]
   for j in range(i,len(b['lines'])):
    a=access.get((number,j))
    if not a:continue
    store,touched,line=a
    if store:
     if touched&mask:writes[number,j,line]=touched&mask
     mask &= ~touched
     if not mask:break
    elif touched&mask:reads[number,j,line]=touched&mask
   if mask:
    for target in b['successors']:q.append((target,0,mask))
  row=dict(source_line=source_line,start_block=start[0],start_line=start[1],offset=int(offset),slot=slot,spill_slot='type: spill-slot' in slotinfo['original_declaration'],unknown_accesses=unknown,visited_states=len(seen),reads_before_overwrite=[dict(block=b,line=i,instruction=l,byte_mask=mask) for (b,i,l),mask in reads.items()],first_writes=[dict(block=b,line=i,instruction=l,byte_mask=mask) for (b,i,l),mask in writes.items()]);report.append(row)
  print('source',source_line,'fp'+offset,'unknown',len(unknown),'read sites',len(reads),'visited',len(seen))
(R/'spill-lifetime-evidence.json').write_text(json.dumps(report,indent=2)+'\n')
