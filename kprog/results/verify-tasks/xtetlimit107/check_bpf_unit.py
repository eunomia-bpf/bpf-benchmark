import json,re,subprocess
from pathlib import Path
from elftools.elf.elffile import ELFFile
R=Path('/workspaces/kprog-raw/xtetlimit107');scratch=Path('/var/tmp/kprog-tmp/xtetlimit107/unit');scratch.mkdir(parents=True,exist_ok=True)
h=Path('/var/tmp/kprog-worktrees/kprog-xtetlimit107/kprog/x86/x86_sim_local_bpf.h').read_text();start=h.index('static __attribute__((always_inline)) inline __u8 x86_sim_bpf_zero_flag32(');end=h.index('\n}',start)+2;helper=h[start:end]
results=[]
for variant,body in [('before','return a==b;'),('after','return x86_sim_bpf_zero_flag32((__u32)((__u64)a-(__u64)b));')]:
 code='typedef unsigned char __u8; typedef unsigned int __u32; typedef unsigned long long __u64;\n'+helper+'\n__u8 word_cmp(__u32 a,__u32 b) {'+body+'}\n'
 (R/('unit-'+variant+'.c')).write_text(code);subprocess.run(['/usr/bin/clang-18','-O2','-target','bpf','-c',str(R/('unit-'+variant+'.c')),'-o',str(scratch/'word_cmp.o')],stdin=subprocess.DEVNULL,check=True)
 with (scratch/'word_cmp.o').open('rb') as f:d=ELFFile(f).get_section_by_name('.text').data()
 conditional=sum(d[i]&7 in (5,6) and d[i]&0xf0 not in (0,0x80,0x90) for i in range(0,len(d),8));results.append(dict(variant=variant,instructions=len(d)//8,conditional_branches=conditional))
assert results[0]['conditional_branches']>=1 and results[1]['conditional_branches']==0,results
(R/'bpf-unit.json').write_text(json.dumps(results,indent=2)+'\n');(scratch/'word_cmp.o').unlink();scratch.rmdir();print(json.dumps(results))
