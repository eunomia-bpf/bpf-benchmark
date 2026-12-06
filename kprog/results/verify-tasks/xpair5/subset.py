import importlib.util,sys,subprocess,json,random
from pathlib import Path
p=Path('kprog/x86/micro-prog/generate_micro_sim_proofs.py').resolve();sys.path.insert(0,str(p.parent));s=importlib.util.spec_from_file_location('xpair5_isa',p);isa=importlib.util.module_from_spec(s);sys.modules[s.name]=isa;s.loader.exec_module(isa)
obj='/workspaces/kprog-raw/xpair3/candidate-gen/x86_kvm_corpus_20261201_143829_608812-post-8wjan3/trusted_x86.proof.o'
i=isa.parse_asm_text(subprocess.run(['objdump','-dr','-z','--insn-width=16','-Mintel',obj],capture_output=True,text=True,check=True,stdin=subprocess.DEVNULL).stdout)
f=isa.x86_guarded_sum_cursors(i,isa=isa);assert f[0x216a]==('X86_RAX','X86_RBP','X86_R15'),f
assert 0x216a not in isa.x86_guarded_sum_cursors(i,isa=isa,incoming={0x215f})
from dataclasses import replace
bad=[replace(v,operands=('rax','[rcx+0x2]')) if v.addr==0x2150 else v for v in i];assert 0x216a not in isa.x86_guarded_sum_cursors(bad,isa=isa)
r=random.Random(5);pairs=[(a,b) for a in (0,1,31999,32000,65535,2**32-1,2**32,2**64-1) for b in (0,1,8,392,4096,2**32-1)]+[(r.getrandbits(64),r.getrandbits(64)) for _ in range(10000)]
for a,b in pairs:
 total=(a+b)&0xffffffff;restored=(a&~0xffffffff)|((total-(b&0xffffffff))&0xffffffff);assert restored==a
result={'matcher':{hex(k):v for k,v in f.items()},'negative_matcher_cases':2,'identity_cases':len(pairs),'native_object':obj,'wrap_preserved':True,'high_word_preserved':True}
Path('/workspaces/kprog-raw/xpair5/subset-checks.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))
