#!/bin/bash
set -eu
D=/workspaces/kprog-raw/xregress3
while [ ! -f "$D/master-tags/done" ]; do sleep 10; done
cd /var/tmp/kprog-worktrees/kprog-xregress3
git show HEAD:kprog/x86/x86_sim_inline.h > kprog/x86/x86_sim_inline.h
python3 - <<'PY'
from pathlib import Path
p=Path('kprog/x86/x86_sim_inline.h');s=p.read_text()
needle='#define X86_SIM_L_SV_TAGWORD(K) (__x86_bind->tagw[(K)])'
s=s.replace(needle,needle+"""
#if defined(__bpf__) || defined(__BPF__)
/* Fold known tags; keep unresolved tag reads in their private cells. */
#pragma push_macro("X86_SIM_L_SV_TAG_GET")
#undef X86_SIM_L_SV_TAG_GET
#define X86_SIM_L_SV_TAG_GET(I) \\
    (__builtin_constant_p(X86_SIM_L_NIBBLE_GET(X86_SIM_L_SV_TAGWORD((I) >> 4), (I))) ? \\
     X86_SIM_L_NIBBLE_GET(X86_SIM_L_SV_TAGWORD((I) >> 4), (I)) : \\
     X86_SIM_L_NIBBLE_GET(*(volatile __u64 *)&X86_SIM_L_SV_TAGWORD((I) >> 4), (I)))
#endif""")
s=s.replace('#pragma pop_macro("X86_SIM_L_SV_TAGWORD")','''#if defined(__bpf__) || defined(__BPF__)
#pragma pop_macro("X86_SIM_L_SV_TAG_GET")
#endif
#pragma pop_macro("X86_SIM_L_SV_TAGWORD")''')
p.write_text(s)
PY
bash "$D/point.sh" folded-tags
