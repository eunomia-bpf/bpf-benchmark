import bisect,collections,gzip,hashlib,importlib.util,json,pathlib,re,struct,sys
from elftools.elf.elffile import ELFFile
stop=int(sys.argv[1]);processed=int(sys.argv[2]);frame=int(sys.argv[3])
W=pathlib.Path('/var/tmp/kprog-worktrees/kprog-xtetlimit92'); R=pathlib.Path('/workspaces/kprog-raw/xtetlimit92'); OUT=pathlib.Path('/workspaces/kprog-raw/xtetlimit93')
spec=importlib.util.spec_from_file_location('mapping_adapter',W/'kprog/x86/trusted_specializer.py');a=importlib.util.module_from_spec(spec);spec.loader.exec_module(a)
d=R/'gen/x86_kvm_corpus_20261201_164031_677736-post-13aOPX';art=json.loads((d/'artifacts.json').read_text())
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
   if filename.endswith('trusted_x86.bpf.c'):
    candidates=[j for j in range(max(1,lineno-8),min(len(ls),lineno+8)+1) if ls[j-1]==source]
    if candidates:
     mapped=min(candidates,key=lambda j:abs(j-lineno));offsets[mapped-lineno]+=1;verified+=1
    else: unmatched.append(dict(line=lineno,source=source));mapped=None
   if string(sec)=='kprobe/trusted' and stop-80<=off//8<=stop+32:
    r=dict(B=off//8,file=filename,line=lineno,source=source)
    if filename.endswith('trusted_x86.bpf.c'):
     assert mapped is not None,(lineno,source);r['rendered_line']=mapped;r['candidate_lines']=candidates;idx=bisect.bisect_right(labels,(mapped,sys.maxsize))-1;r['P']=hex(labels[idx][1])
    records.append(r)
 allnative={i.addr:i for i in [*ins,*(q for v in funcs.values() for q in v)]}
 pcs={int(r['P'],16) for r in records if 'P' in r}
 native=[{'P':hex(i.addr),'mnemonic':i.mnemonic,'operands':i.operands,'reloc_symbol':i.reloc_symbol} for i in allnative.values() if any(p-12<=i.addr<=p+16 for p in pcs)]
log=next((R/'load-post-13aOPX').glob('*.log.gz'));lines=gzip.open(log,'rt').read().splitlines()
evidence=dict(source_commit=json.loads((d/'gen.json').read_text())['source_commit'],B_sha256=hashlib.sha256((d/'trusted_x86.bpf.o').read_bytes()).hexdigest(),log=str(log),verdict='refused',processed=processed,limit=16777216,first_stop_B=stop,frame=frame,btf_generated_lines_verified=verified,source_reconstruction='in-memory rendering from retained proof object; source text aligned locally to BTF line records',line_offsets=dict(offsets),unmatched_lines=unmatched,B_to_P=records,native=native,log_tail=lines[-4:])
regs=(*dict.fromkeys(r[0] for r in a.gen.REGS.values()),'X86_XMM0')
evidence['source_states_at_restore']=[dict(context=repr(k[0]),P=hex(k[1]),RSP_alias=repr(v.aliases[regs.index('X86_RSP')]),R8_tag=v.tags[regs.index('X86_R8')],RAX_tag=v.tags[regs.index('X86_RAX')],RDX_tag=v.tags[regs.index('X86_RDX')],stack_cell_tag_144=v.cell_tags.get(-144),stack_cell_alias_144=repr(v.pointers.get(-144)),stack_cell_tag_224=v.cell_tags.get(-224),stack_cell_alias_224=repr(v.pointers.get(-224))) for k,v in captured_states.items() if k[1] in (0x210e,0x1f31,0x1f53,0x1f5b)]
(OUT/'instruction-evidence.json').write_text(json.dumps(evidence,indent=2)+'\n')
print(json.dumps({'verified_BTF_lines':verified,'source_span':[{k:r[k] for k in ['B','P','line'] if k in r} for r in records if 'P' in r],'native_count':len(native)}))
