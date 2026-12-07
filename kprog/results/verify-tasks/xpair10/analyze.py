import sys,json,re,hashlib
from pathlib import Path
W=Path('/var/tmp/kprog-worktrees/kprog-xpair10');R=Path('/workspaces/kprog-raw/xpair10');G=Path('/workspaces/kprog-raw/xpair9/candidate-gen/x86_kvm_corpus_20261201_143829_608812-post-8wjan3')
sys.path.insert(0,str(W/'kprog/x86'));import trusted_specializer as t
m=json.loads((G/'artifacts.json').read_text())
insns,functions,exit_addr,rodata=t.gen.parse_native_linked_program('trusted_x86',G)
s=t.gen.render_program('trusted_x86',insns,functions,kind='raw',exit_addr=exit_addr,rodata16=rodata,program_section='raw_tracepoint/trusted',trusted_map_bindings=[dict(native_symbol=x['name'],value_offset=x.get('value_offset')) for x in m['maps']],kernel_functions={})
s=t.x86_affine_ranges(s,[insns,*functions.values()],isa=t.gen)
s=s.replace('#include "../x86_sim_local_bpf.h"','#include '+json.dumps(str(W/'kprog/x86/x86_sim_local_bpf.h')))
s=s.replace('\nx86_l_','\n'+'\n'.join(t.x86_range_identity_declarations())+'x86_l_',1)
Path('/var/tmp/kprog-tmp/xpair10').mkdir(exist_ok=True,parents=True);Path('/var/tmp/kprog-tmp/xpair10/reconstructed.c').write_text(s)
lines=s.splitlines(); site={};native=[];last=None
for i,line in enumerate(lines,1):
 match=re.search(r'/\* 0x([0-9a-f]+):',line)
 if match:last='0x'+match[1]
 if last:site[i]=last
for ins in [*insns,*[x for f in functions.values() for x in f]]:native.append(dict(P=hex(ins.addr),mnemonic=ins.mnemonic,operands=ins.operands,raw=ins.raw))
from elftools.elf.elffile import ELFFile
import struct,bisect,collections,csv,gzip
B=G/'trusted_x86.bpf.o'
with B.open('rb') as f:
 e=ELFFile(f); b=e.get_section_by_name('.BTF').data(); ext=e.get_section_by_name('.BTF.ext').data();code=e.get_section_by_name('raw_tracepoint/trusted').data();base=len(code)//8
h=struct.unpack_from('<I',b,4)[0];so,sl=struct.unpack_from('<II',b,16);strings=b[h+so:h+so+sl]
def string(off):return strings[off:strings.index(b'\0',off)].decode(errors='replace')
h=struct.unpack_from('<I',ext,4)[0];lo,ll=struct.unpack_from('<II',ext,16);buf=ext[h+lo:h+lo+ll];size=struct.unpack_from('<I',buf)[0];pos=4;records=[]
while pos<len(buf):
 sec,count=struct.unpack_from('<II',buf,pos);pos+=8
 for i in range(count):
  off,file,line,lc=struct.unpack_from('<IIII',buf,pos);pos+=size
  if string(sec) not in ('raw_tracepoint/trusted','.text'):continue
  n=lc>>10; text=string(line);exact=string(file).endswith('trusted_x86.bpf.c') and 0<n<=len(lines) and lines[n-1]==text
  r=dict(B=off//8+(base if string(sec)=='.text' else 0),line=n,text=text,exact=exact)
  if exact and n in site:r['P']=site[n]
  records.append(r)
records.sort(key=lambda r:r['B']);keys=[r['B'] for r in records]
rows={int(x['B']):int(x['visits']) for x in csv.DictReader((R/'diagnostic/visits.tsv').open(),delimiter='\t')};counts={b:c for b,c in rows.items() if b<524288};processed=rows[524290]
assert not rows.get(524288,0) and not rows.get(524289,0)
assert counts[0]==counts[1]==3
assert sum(counts.values())==processed+4
counts[0]=counts[1]=1
by=collections.Counter();details=[]
for b,c in counts.items():
 k=bisect.bisect_right(keys,b)-1;r=records[k] if k>=0 else {};p=r.get('P','unmapped');by[p]+=c;details.append(dict(B=b,P=p,visits=c,source=r))
terminal=[];last=None
with gzip.open(R/'diagnostic/full-state.log.gz','rt',errors='replace') as f:
 for l in f:
  z=re.match(r'^(\d+): \([0-9a-f]{2}\)',l)
  if z:last=int(z[1])
  if l.startswith(('processed ','stack depth ','BPF program is too large.','verification time ')):terminal.append(l.strip())
sites=[dict(P=p,visits=c,native=next((i for i in native if i['P']==p),None),top=sorted((d for d in details if d['P']==p),key=lambda d:-d['visits'])[:5]) for p,c in by.most_common()]
out=dict(request='post-8wjan3',source_commit='8ef78e704b',B_sha256=hashlib.sha256(B.read_bytes()).hexdigest(),processed=processed,terminal=terminal,last_B=last,matched_records=sum(r['exact'] for r in records),unmatched_records=sum(not r['exact'] for r in records),sites=sites,records=records)
(R/'diagnostic-summary.json').write_text(json.dumps(out,indent=2)+'\n')
print('processed',processed,'last B',last,'matched',out['matched_records'],'unmatched',out['unmatched_records'])
for x in sites[:8]:print(x['P'],x['visits'],x['native']['raw'] if x['native'] else '')
