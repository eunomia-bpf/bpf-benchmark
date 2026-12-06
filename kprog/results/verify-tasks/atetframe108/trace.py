import sys,json,subprocess
from pathlib import Path
sys.path.insert(0,'/var/tmp/kprog-worktrees/kprog-atetframe108/kprog/arm64')
import trusted_specializer as s
from arm64_map_value_provenance import map_value_intervals
g=s.gen
p='/workspaces/kprog-raw/atetframe105/gen/arm64_qemu_corpus_19700101_000003_665543-post-JJoagQ/trusted_arm64.proof.o'
ins=g.parse_flat_instructions(subprocess.check_output(['aarch64-linux-gnu-objdump','-dr',p],text=True)); states={}
facts=map_value_intervals(g,ins,[dict(native_symbol='process_call_heap',map_type=6,value_size=25632)],context_states=states)
rows=[]
for (context,pc),st in states.items():
 if pc<=0x60 or pc==0x3f8 or (st.get('ARM64_X20') and pc in [i.addr for i in ins if i.mnemonic in {'bl','blr','ret'}]):
  rows.append(dict(context=context,pc=hex(pc),x20=st.get('ARM64_X20'),x0=st.get('ARM64_X0'),sp=st.get('ARM64_SP')))
Path('/workspaces/kprog-raw/atetframe108/source-provenance.json').write_text(json.dumps(dict(rows=rows,at_3f8=facts.get(0x3f8)),indent=2)+'\n')
print('native instructions:',len(ins),'contexts:',len(states),'x20 at 0x3f8:',facts.get(0x3f8,{}).get('ARM64_X20'))
print('calls before 0x3f8:',[(hex(i.addr),i.mnemonic,i.reloc_symbol,i.operands) for i in ins if i.addr<0x3f8 and i.mnemonic in {'bl','blr'}])
