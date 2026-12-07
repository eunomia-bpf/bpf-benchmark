import sys,json,copy
from pathlib import Path
w=Path('/var/tmp/kprog-worktrees/kprog-copyhelper218');sys.path[:0]=[str(w/'kprog'),str(w/'kprog/x86/micro-prog')]
import generate_micro_sim_proofs as g
import verifier_shaping as s
r=Path('/workspaces/kprog-raw/copyhelper218')
ins,*_=g.parse_native_linked_program('trusted_x86',Path('/workspaces/kprog-raw/copyhelper216/gen-v2/x86_kvm_corpus_20261201_164031_677736-post-fg2gAp'))
facts={int(k):v for k,v in json.loads((Path('/workspaces/kprog-raw/copyhelper217')/'bounded-pair-facts.json').read_text()).items()}
copies=s.x86_strided_copy_loops(ins,{},isa=g,native_counter=True)
check=lambda body,**kw:s.x86_native_copy_source_intervals(body,copies,facts,isa=g,**kw)
proved=check(ins);assert 0x1135 in proved and 0x395 not in proved
results={}
for label,pc,field,value in [('count_add_instead_of_sub',0x10d6,'mnemonic','add'),('source_alias_changed',0x10e4,'operands',('r15','r14')),('count_mask_changed',0x110f,'operands',('r12d','0xff')),('count_copy_changed',0x1130,'operands',('edx','r13d'))]:
 changed=copy.deepcopy(ins);i=next(i for i in changed if i.addr==pc);object.__setattr__(i,field,value)
 results[label]=not check(changed);assert results[label],label
results['interior_entry_rejected']=not check(ins,incoming={0x1100});assert results['interior_entry_rejected']
lines=[];s.append_x86_native_counter_copy(lines,copies[0x1135],isa=g,source_interval=proved[0x1135])
(r/'emitted-loop.txt').write_text('\n'.join(lines)+'\n')
old=Path('/workspaces/kprog-raw/copyhelper216/semantic-check.c').read_text()
start=old.index('#if defined(__bpf__)');end=old.index('x86_l_114d:')
new=old[:start]+' void *__x86_pair_copy_base_10b0=src-(4096-n); __u64 __x86_pair_remaining_10b0=4096-n;\n'+'\n'.join(lines)+'\n'+old[end:]
new=new.replace('a[8400],b[8400]','a[16400],b[16400]').replace('char*as=(char*)a+32,*bs=(char*)b+32;','char*as=(char*)a+32+(4096-n),*bs=(char*)b+32+(4096-n);')
new=new.replace('typedef uint64_t __u64;', '''typedef uint64_t __u64;
typedef uint32_t __u32;
struct bpf_iter_num { int current, end, value; };
static int bpf_iter_num_new(struct bpf_iter_num *it,int start,int end){it->current=start;it->end=end;return 0;}
static int *bpf_iter_num_next(struct bpf_iter_num *it){if(it->current>=it->end)return NULL;it->value=it->current++;return &it->value;}
static void bpf_iter_num_destroy(struct bpf_iter_num *it){(void)it;}
''')
(r/'semantic-check.c').write_text(new)
(r/'recognizer-check.json').write_text(json.dumps(dict(proved=proved,negative_cases=results),indent=2)+'\n')
print(json.dumps(dict(proved=proved,negative_cases=results)))
