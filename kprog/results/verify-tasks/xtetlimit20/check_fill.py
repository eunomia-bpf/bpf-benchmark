from pathlib import Path
import subprocess,json
W=Path('/var/tmp/kprog-worktrees/kprog-xtetlimit20'); R=Path('/workspaces/kprog-raw/xtetlimit20'); S=Path('/var/tmp/kprog-tmp/xtetlimit20')
h=subprocess.check_output(['git','-C','/workspaces/repository','show','ca7f19a68c:kprog/formal/c/VerifierLoopShaping.h'],text=True);macro=h.split('#define X86_SIM_L_CALLMEM_FOR(INDEX, COUNT)',1)[1].split('#else',1)[0]
source='typedef unsigned long long __u64; typedef unsigned __u32;\n#define X86_SIM_L_CALLMEM_FOR(INDEX, COUNT)'+macro+'\n__attribute__((noinline)) void fill(unsigned char *p, __u64 n) { __u64 i; X86_SIM_L_CALLMEM_FOR(i,n) { p[i] = 0x5a; }}\n'
(S/'fill-unit.c').write_text(source+'int main(void) { unsigned char b[514]; for(unsigned n=0;n<=512;n++) {for(unsigned j=0;j<514;j++)b[j]=0xa5;fill(b+1,n);for(unsigned j=0;j<514;j++)if(b[j] != ((j>=1 && j<=n)?0x5a:0xa5))return 1;} return 0;}\n')
subprocess.run(['clang-18','-O2',str(S/'fill-unit.c'),'-o',str(S/'fill-unit')],check=True,capture_output=True)
subprocess.run([str(S/'fill-unit')],check=True)
(S/'fill-bpf.c').write_text(source)
subprocess.run(['clang-18','-O2','-target','bpf','-S',str(S/'fill-bpf.c'),'-o',str(S/'fill-bpf.s')],check=True,capture_output=True)
a=(S/'fill-bpf.s').read_text(); branches=[l.strip() for l in a.splitlines() if 'if ' in l]
assert any(' >= ' in l or ' > ' in l or ' < ' in l or ' <= ' in l for l in branches),branches
(R/'fill-check.json').write_text(json.dumps(dict(counts_checked=513,untouched_sentinels=True,exact_byte_values=True,comparisons=branches),indent=2)+'\n')
print('513 count cases: exact filled bytes and untouched sentinels; BPF unsigned range comparisons retained')
