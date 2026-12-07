import bisect,collections,gzip,hashlib,json,re,struct
from pathlib import Path
from elftools.elf.elffile import ELFFile
R=Path('/workspaces/kprog-raw/atetframe260');O=Path('/workspaces/kprog-raw/atetframe257')
m=json.loads((O/'source-map.json').read_text());rows=m['sections'][m['main']];starts=[x['B'] for x in rows]
def loc(n):return rows[bisect.bisect_right(starts,n)-1]
rec=json.loads((O/'load-results.json').read_text())[0]
with open(rec['B'],'rb') as f:data=ELFFile(f).get_section_by_name(m['main']).data()
ops={n:struct.unpack_from('<BBhi',data,n*8) for n in range(len(data)//8)}
uses=[]; sizes={0:4,8:2,16:1,24:8}
for n,(op,regs,off,imm) in ops.items():
 cl=op&7;d=regs&15;s=regs>>4
 if ((cl==1 and s==10) or (cl in (2,3) and d==10)) and off<=-192<off+sizes[op&24]:
  uses.append(dict(B=n,event='read' if cl==1 else 'write',instruction=[op,d,s,off,imm],source=loc(n)))
fields={p:collections.Counter() for p in ('0x1910','0x1918')};tail=[];processed=None;stack=None
with gzip.open(O/'results/atetframe257-001/full-state.log.gz','rt',errors='replace') as f:
 for line in f:
  q=re.match(r'^from (\d+) to (\d+)(?: \(speculative execution\))?: (R\d.*)',line)
  if q:
   p=loc(int(q[2])).get('P')
   if p in fields:
    v=re.search(r'\bfp-192=(.*?)(?=\s(?:fp-\d+|R\d+(?:_[wl])?)=|$)',q[3])
    if v:fields[p][v[1].strip()]+=1
  if line.startswith('processed '):processed=int(line.split()[1])
  if line.startswith('stack depth '):stack=int(line.split()[2])
  tail=(tail+[line.rstrip()])[-15:]
source=Path('/var/tmp/kprog-tmp/atetframe257/retained.c').read_text().splitlines(); checked=0;mismatch=[]
for section,rs in m['sections'].items():
 for row in rs:
  if row['file'].endswith('.c') and row['text'] and 0<row['line']<=len(source):
   checked+=1
   if row['text']!=source[row['line']-1]:mismatch.append(dict(section=section,B=row['B'],line=row['line']))
ret=47011;region=[]
for n in range(ret-15,ret+2):
 op,reg,off,imm=ops[n];region.append(dict(B=n,opcode=op,dst=reg&15,src=reg>>4,offset=off,immediate=imm,P=loc(n).get('P')))
out=dict(source_commit=rec['source_commit'],verify_commit=rec['verify_commit'],B=rec['B'],B_sha256=m['B_sha256'],verdict=rec['status'],processed=processed,stack=stack,terminal_B=ret,terminal_source=loc(ret),terminal_instructions=region,terminal_log_lines=tail,source_line_check=dict(checked=checked,mismatches=mismatch),fp192_checkpoint_forms={p:dict(c) for p,c in fields.items()},fp192_accesses=uses)
(R/'instruction-evidence.json').write_text(json.dumps(out,indent=2)+'\n')
print('source line checks',checked,'mismatches',len(mismatch));print('verdict',rec['status'],'processed',processed,'stack',stack,'terminal',ret,loc(ret).get('P'))
print('fp192 forms', {p:dict(c) for p,c in fields.items()});print('fp192 direct accesses',dict(collections.Counter(u['event'] for u in uses)))
print('terminal instructions',region[-13:])
