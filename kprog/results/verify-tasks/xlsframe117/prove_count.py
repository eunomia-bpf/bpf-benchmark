import sys,json,subprocess
from pathlib import Path
W=Path('/var/tmp/kprog-worktrees/kprog-xlsframe117');R=Path('/workspaces/kprog-raw/xlsframe117');S=Path('/var/tmp/kprog-tmp/xlsframe117')
sys.path.insert(0,str(W/'kprog/x86'))
import trusted_specializer as t
G=t.gen;O=Path('/workspaces/kprog-raw/xlsframe115/gen/x86_kvm_corpus_20261201_143829_608812-post-LSEu4v')
ins,funcs,end,ro=G.parse_native_linked_program('trusted_x86',O)
from verifier_shaping import x86_countdown_branches
# This linked program has no subfunctions or indirect code targets.
# Direct backedges are derived by the matcher from the instructions.
branches=x86_countdown_branches(ins,isa=G)
s=branches[0x25f7];assert '__x86_count_bytes[2]' in s
r=dict(request='post-LSEu4v',candidate='8804541b478af26490c7869176f2e69ffc2d9f33',native_copy_start='0x25f7',counter='R11',next_register='R14',bound_register='R10',byte_register='R13',destination='RDI',source='R9',zero_bound_exit='0x2674',first_zero_exit='0x2614',nonzero_guard='0x25db',native_request_mask='0xfff',proof=['P0x25c3 masks R8D to 12 bits; P0x25db skips zero requests; P0x25f3 writes R10D = R8D - 1, hence 0..4094.', 'Native loop initializes R11=0; each copy writes R14=R11+1 and R11=R14 before testing byte R13B.', 'Equality exit at P0x25fd reaches P0x2674 with R10=R11; zero-count exit preserves old R14 and R13.', 'First-zero exit P0x2614 sets R8D=R14D and bypasses terminator at P0x2674.', 'Count is serialized before native alias writes, with identical two-byte integer reconstruction and existing 12-bit mask.'],emitted_fragment=s)
(R/'instruction-evidence.json').write_text(json.dumps(r,indent=2)+'\n')
a=s.index('volatile __u8 __x86_count_bytes[2];');b=s.index('__u64 __x86_copy_byte');fragment=s[a:b]
code='#include <stdint.h>\n#include <stdio.h>\ntypedef uint8_t __u8; typedef uint32_t __u32; typedef uint64_t __u64;\nint main(void) { for (__u32 n=0;n<=4094;n++){ __u64 __x86_copy_count=n;\n'+fragment+'\nif (__x86_copy_count!=n) return 1; } puts("4095 native copied-count values preserved, including zero and 4094"); return 0; }\n'
(S/'count.c').write_text(code)
subprocess.run(['cc','-O2','-Wall','-Wextra','-Werror',S/'count.c','-o',S/'count'],stdin=subprocess.DEVNULL,check=True)
subprocess.run([S/'count'],stdin=subprocess.DEVNULL,check=True)
