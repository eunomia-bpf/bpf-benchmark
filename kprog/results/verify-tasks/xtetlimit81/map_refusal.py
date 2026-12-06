import sys,json,struct,bisect,re
from pathlib import Path
from elftools.elf.elffile import ELFFile
R=Path('/workspaces/kprog-raw/xtetlimit81');W=Path('/var/tmp/kprog-worktrees/kprog-xtetlimit80');G=Path('/workspaces/kprog-raw/xtetlimit80')/'gen/x86_kvm_corpus_20261201_164031_677736-post-13aOPX'
sys.path[:0]=[str(W/'kprog'),str(W/'kprog/x86/micro-prog')]
import generate_micro_sim_proofs as g
from trusted_service import normalize
I,functions,end,ro=g.parse_native_linked_program('trusted_x86',G)
row=(R/'requests.tsv').read_text().splitlines()[0].split('\t');m=normalize(json.loads(Path(row[5]).read_text()))
s=g.render_program('trusted_x86',I,functions,kind='raw',exit_addr=end,rodata16=ro,program_section=m['section'],trusted_map_bindings=[dict(native_symbol=a['name'],value_offset=a.get('value_offset')) for a in m['maps']])
label=None;lm={}
for n,line in enumerate(s.splitlines(),1):
 match=re.match(r'x86_l_([0-9a-f]+):',line)
 if match:label='0x'+match[1]
 if label:lm[n]=label
source_lines=s.splitlines()
with (G/'trusted_x86.bpf.o').open('rb') as f:
 e=ELFFile(f);b=e.get_section_by_name('.BTF').data();x=e.get_section_by_name('.BTF.ext').data();code=e.get_section_by_name('kprobe/trusted').data()
h=struct.unpack_from('<I',b,4)[0];so,sl=struct.unpack_from('<II',b,16);strings=b[h+so:h+so+sl]
def string(off):return strings[off:strings.index(0,off)].decode(errors='replace')
xh=struct.unpack_from('<I',x,4)[0];lo,ll=struct.unpack_from('<II',x,16);area=x[xh+lo:xh+lo+ll];size=struct.unpack_from('<I',area)[0];at=4;rows=[]
while at<len(area):
 name,count=struct.unpack_from('<II',area,at);at+=8
 for j in range(count):
  off,filename,line,num=struct.unpack_from('<IIII',area,at);at+=size
  if string(name)=='kprobe/trusted':
   rec=dict(B=off//8,file=string(filename),line=string(line),source_line=num>>10,column=num&1023)
   if rec['file'].endswith('trusted_x86.bpf.c'):
    n=rec['source_line']
    matches=[j for j in range(max(1,n-12), min(len(source_lines),n+12)+1) if source_lines[j-1]==rec['line']]
    j=min(matches,key=lambda j:abs(j-n)) if matches else None
    rec['P']=lm.get(j) if j else None
    rec['render_line']=j
    rec['mapping_method']='retained BTF text matched within 12 rendered source lines'
   rows.append(rec)


target=38159
rec=max((r for r in rows if r['B']<=target),key=lambda r:r['B'])
(R/'first-refusal-mapping.json').write_text(json.dumps(rec,indent=2)+'\n')
print(json.dumps({k:v for k,v in rec.items() if k in ('B','P','source_line')}))

(R/'all-source-mappings.json').write_text(json.dumps(rows)+'\n')
(R/'native-refusal-window.json').write_text(json.dumps([dict(P=hex(i.addr),mnemonic=i.mnemonic,operands=i.operands) for i in I if int(rec["P"],16)-64<=i.addr<=int(rec["P"],16)+80],indent=2)+'\n')
