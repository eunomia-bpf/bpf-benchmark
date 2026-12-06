from pathlib import Path
import json,subprocess,tempfile,struct
from elftools.elf.elffile import ELFFile
W=Path('/var/tmp/kprog-worktrees/kprog-xframe129')
reports=[]
for rev in ['working','bitset']:
 h=(W/'kprog/x86/x86_sim_local_bpf.h').read_text() if rev=='working' else subprocess.check_output(['git','show','d61770bca3:kprog/x86/x86_sim_local_bpf.h'],text=True)
 start=h.index('#define X86_SIM_L_RELEASE_STACK_BYTES(MEMORY');macro=h[start:h.index('#if defined(__bpf__) && !defined(X86_SIM_USE_STATE_STRUCT)',start)]
 start=h.index('static __attribute__((noinline)) void\nx86_sim_bpf_release_stack_bytes(');func=h[start:h.index('#define X86_SIM_L_RELEASE_STACK_BYTES_CALL',start)]
 source='''typedef unsigned int __u32; typedef unsigned long long __u64; typedef signed long long __s64; typedef unsigned char __u8;
#define X86_SIM_STACK_BYTES 248
union x86_sim_stack_mem { __u8 b[X86_SIM_STACK_BYTES]; __u64 q[31]; };
static union x86_sim_stack_mem __x86_sim_stack_arena;
volatile __u64 unspecified;
#define X86_SIM_L_UNSPECIFIED() unspecified
'''+macro+func+'''\n__u64 entry(__s64 from, __s64 to, unsigned index) { x86_sim_bpf_release_stack_bytes(from,to); return __x86_sim_stack_arena.q[index%31]; }\n'''
 with tempfile.TemporaryDirectory(prefix='release-shape-',dir='/var/tmp') as t:
  p=Path(t);(p/'input.c').write_text(source)
  subprocess.run(['clang-18','-target','bpf','-O2','-Wno-pass-failed','-c',str(p/'input.c'),'-o',str(p/'output.o')],stdin=subprocess.DEVNULL,check=True,capture_output=True)
  with (p/'output.o').open('rb') as f:
   e=ELFFile(f);sym=next(s for s in e.get_section_by_name('.symtab').iter_symbols() if s.name=='x86_sim_bpf_release_stack_bytes');sec=e.get_section(sym['st_shndx']);code=sec.data()[sym['st_value']:sym['st_value']+sym['st_size']]
   inst=list(struct.iter_unpack('<BBhi',code));branches=sum(op&7 in (5,6) and op&0xf0 not in (0,0x80,0x90) for op,reg,off,imm in inst)
   reports.append(dict(commit=rev,stack_bytes=248,helper_slots=len(inst),conditional_jumps=branches))
Path('/workspaces/kprog-raw/xframe129/helper-shape.json').write_text(json.dumps(reports,indent=2)+'\n')
print(json.dumps(reports))
