import bisect,collections,gzip,hashlib,importlib.util,json,pathlib,re,struct,sys
from elftools.elf.elffile import ELFFile

W=pathlib.Path('/var/tmp/kprog-worktrees/kprog-xtetlimit123'); R=pathlib.Path('/workspaces/kprog-raw/xtetlimit123'); OUT=pathlib.Path('/workspaces/kprog-raw/xtetlimit123')
spec=importlib.util.spec_from_file_location('mapping_adapter',W/'kprog/x86/trusted_specializer.py');a=importlib.util.module_from_spec(spec);spec.loader.exec_module(a)
d=R/'attempt-0773aedbcf/gen/x86_kvm_corpus_20261201_164031_677736-post-13aOPX';art=json.loads((d/'artifacts.json').read_text())
ins,funcs,end,ro=a.gen.parse_native_linked_program('trusted_x86',d)
captured_states={}
original_fold=a.gen.boolean_result_fold
def capture_fold(insns, states, *args, **kwargs):
 captured_states.update(states)
 return original_fold(insns, states, *args, **kwargs)
a.gen.boolean_result_fold=capture_fold
text=a.gen.render_program('trusted_x86',ins,funcs,kind='raw',exit_addr=end,rodata16=ro,program_section='kprobe/trusted',trusted_map_bindings=[dict(native_symbol=m['name'],value_offset=m.get('value_offset')) for m in art['maps']],kernel_functions={})
text=a.x86_affine_ranges(text,[ins,*funcs.values()],isa=a.gen)
text=text.replace('#include "../x86_sim_local_bpf.h"','#include '+json.dumps(str(W/'kprog/x86/x86_sim_local_bpf.h')))
text=text.replace('\nx86_l_','\n'+'\n'.join(a.x86_range_identity_declarations())+'x86_l_',1)

ls=text.splitlines();labels=[(i+1,int(m.group(1),16)) for i,s in enumerate(ls) if (m:=re.match(r'x86_l_([0-9a-f]+):',s))]
with (d/'trusted_x86.bpf.o').open('rb') as f:
 e=ELFFile(f);b=e.get_section_by_name('.BTF').data();x=e.get_section_by_name('.BTF.ext').data();h=struct.unpack_from('<HBBIIIII',b);st=b[h[3]+h[6]:h[3]+h[6]+h[7]]
 def string(n):return st[n:st.index(0,n)].decode()
 hdr=struct.unpack_from('<HBBIIIIIII',x);start=hdr[3]+hdr[6];limit=start+hdr[7];size,=struct.unpack_from('<I',x,start);pos=start+4;records=[];verified=0;offsets=collections.Counter();unmatched=[]
 while pos<limit:
  sec,n=struct.unpack_from('<II',x,pos);pos+=8
  for i in range(n):
   off,fn,line,lc=struct.unpack_from('<IIII',x,pos);pos+=size;source=string(line);filename=string(fn);lineno=lc>>10
   if filename.endswith('trusted_x86.bpf.c') and lineno > 0:
    candidates=[j for j in range(max(1,lineno-8),min(len(ls),lineno+8)+1) if ls[j-1]==source]
    if candidates:
     mapped=min(candidates,key=lambda j:abs(j-lineno));offsets[mapped-lineno]+=1;verified+=1
    else: unmatched.append(dict(line=lineno,source=source));mapped=None
   if string(sec)=='kprobe/trusted':
    r=dict(B=off//8,file=filename,line=lineno,source=source)
    if filename.endswith('trusted_x86.bpf.c') and lineno > 0:
     
     if mapped is not None:
      r['rendered_line']=mapped;r['candidate_lines']=candidates;idx=bisect.bisect_right(labels,(mapped,sys.maxsize))-1;r['P']=hex(labels[idx][1])
     else:r['reconstruction_match']=False
    records.append(r)
 allnative={i.addr:i for i in [*ins,*(q for v in funcs.values() for q in v)]}
 pcs={int(r['P'],16) for r in records if 'P' in r}
 native=[{'P':hex(i.addr),'mnemonic':i.mnemonic,'operands':i.operands,'reloc_symbol':i.reloc_symbol} for i in allnative.values() if any(p-12<=i.addr<=p+16 for p in pcs)]

deep=json.loads((R/'attempt-0773aedbcf/deep-frame-references.json').read_text())
keys=[r['B'] for r in records]
for entry in deep:
 record=records[max(0,bisect.bisect_right(keys,entry['B'])-1)]
 if record.get('rendered_line',0)>=labels[0][0]:
  entry['P']=record.get('P')
evidence={'candidate':'0773aedbcf','kind':'frame_precheck','frame_bytes':528,'ordinary_loads':0,'deep_frame_references':deep,'btf_matched_records':verified,'bsame':'same as 054515b6e9'}
(R/'frame-native-evidence-0773aedbcf.json').write_text(json.dumps(evidence,indent=2)+'\n')
print('deep references',len(deep),'native sites',sorted(set(x['P'] for x in deep if x.get('P'))))
