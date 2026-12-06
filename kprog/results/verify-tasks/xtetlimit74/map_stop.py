import sys,json,struct,bisect,re
from pathlib import Path
from elftools.elf.elffile import ELFFile
R=Path('/workspaces/kprog-raw/xtetlimit74');W=Path('/var/tmp/kprog-worktrees/kprog-xtetlimit74');G=R/'gen/x86_kvm_corpus_20261201_164031_677736-post-13aOPX'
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
   if rec['file'].endswith('trusted_x86.bpf.c'):rec['P']=lm.get(rec['source_line'])
   rows.append(rec)
endrow=bisect.bisect_right([r['B'] for r in rows],35105)
context=rows[max(0,endrow-12):endrow+2]
recent_native=next((r for r in reversed(rows[:endrow]) if r.get('P')),None)
inst=[]
for n in range(35099,35109):
 op,regs,off,imm=struct.unpack_from('<BBhi',code,n*8);inst.append(dict(B=n,opcode=hex(op),dst=regs&15,src=regs>>4,offset=off,immediate=imm))
out={'source_commit':'e9d4d65fb2','status':'refused','processed':16777217,'B':35105,'frame_bytes':504,'nearest_native':recent_native,'source_context':context,'instructions':inst}
(R/'new-stop-evidence.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps({'B':35105,'processed':16777217,'frame_bytes':504,'P':None if recent_native is None else recent_native['P'],'source_line':rows[endrow-1]['line'][:200]}))
