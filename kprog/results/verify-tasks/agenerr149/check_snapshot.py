from pathlib import Path
import subprocess,json
W=Path('/var/tmp/kprog-worktrees/kprog-agenerr149');R=Path('/workspaces/kprog-raw/agenerr149');S=Path('/var/tmp/kprog-tmp/agenerr149');S.mkdir(parents=True,exist_ok=True)
def macro(path,name):
 lines=(W/path).read_text().splitlines();i=next(i for i,s in enumerate(lines) if s.startswith('#define '+name+'('));out=[lines[i]]
 while out[-1].endswith('\\'):i+=1;out.append(lines[i])
 return '\n'.join(out)+'\n'
common='typedef unsigned long long __u64; typedef unsigned int __u32;\n#define __always_inline inline __attribute__((always_inline))\n'
header=(W/'kprog/verifier_range_shaping.h').read_text();common+=header[header.index('struct arm64_sim_numeric_sp_words'):header.index('#define ARM64_SIM_L_DECLARE_NUMERIC_SP()')]
for name in ('ARM64_SIM_L_DECLARE_NUMERIC_SP','ARM64_SIM_L_SAVE_NUMERIC_SP','ARM64_SIM_L_READ_NUMERIC_SP'):common+=macro('kprog/verifier_range_shaping.h',name)
common+=macro('kprog/arm64/arm64_sim_local_bpf.h','ARM64_SIM_L_STACK_BASE_INTO')
host=common+'''\n#include <stdint.h>
#include <assert.h>
static __u64 source; static int reads;
#define NATIVE_LAB_INPUT_SP 1
#define NATIVE_LAB_ENTRY_INPUT(KIND) (++reads, source)
int main(void) {
 __u64 seed=0x713901, a, b;
 for (int i=0;i<100000;i++) {
  seed=seed*6364136223846793005ULL+1442695040888963407ULL;
  ARM64_SIM_L_DECLARE_NUMERIC_SP(); int __a64_numeric_sp_valid=0;
  source=seed; reads=0; ARM64_SIM_L_STACK_BASE_INTO(a);
  source=~seed; ARM64_SIM_L_STACK_BASE_INTO(b);
  assert(a==seed && b==seed && reads==1);
  assert((__u64)(a-288+152)==(__u64)(seed-136));
 }
 return 0;
}
'''
(S/'snapshot.c').write_text(host)
subprocess.run(['cc','-O2',str(S/'snapshot.c'),'-o',str(S/'snapshot')],check=True,stdin=subprocess.DEVNULL)
subprocess.run([str(S/'snapshot')],check=True,stdin=subprocess.DEVNULL)
bpf=common.split('#define ARM64_SIM_L_STACK_BASE_INTO')[0]+'''\n__u64 snapshot(__u64 value) { ARM64_SIM_L_DECLARE_NUMERIC_SP(); ARM64_SIM_L_SAVE_NUMERIC_SP(value); return ARM64_SIM_L_READ_NUMERIC_SP(); }\n'''
(S/'snapshot-bpf.c').write_text(bpf)
subprocess.run(['clang-18','-target','bpf','-O2','-c',str(S/'snapshot-bpf.c'),'-o',str(S/'snapshot-bpf.o')],check=True,stdin=subprocess.DEVNULL)
d=subprocess.check_output(['llvm-objdump-18','-d',str(S/'snapshot-bpf.o')],stdin=subprocess.DEVNULL).decode();(R/'snapshot-bpf-disassembly.txt').write_text(d)
body=d.split('<arm64_sim_numeric_sp_access>:',1)[1]
assert body.count('*(u32 *)')==4 and '*(u64 *)' not in body
assert d.count('call ')==2
j=dict(status='passed',cases=100000,checks=['exact numeric SP roundtrip','single input evaluation per invocation','changed environment retains initial snapshot','modular native stack coordinates','32-bit BPF stores and loads'])
(R/'focused-checks.json').write_text(json.dumps(j,indent=2)+'\n');print(json.dumps(j))
