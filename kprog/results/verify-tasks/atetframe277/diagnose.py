import sys,subprocess,json
from pathlib import Path
W=Path('/var/tmp/kprog-worktrees/kprog-atetframe277');sys.path[:0]=[str(W/'kprog'),str(W/'kprog/arm64/micro-prog')]
import generate_micro_sim_proofs as isa
from arm64_abi import collect_layout
row=Path('/workspaces/kprog-raw/atetframe273/requests.tsv').read_text().splitlines()[0].split('\t')
obj='/workspaces/kprog-raw/atetframe273/gen/'+row[0]+'-'+row[2]+'/trusted_arm64.proof.o'
s=isa.parse_flat_instructions(subprocess.check_output(['aarch64-linux-gnu-objdump','-dr',obj],text=True,stdin=subprocess.DEVNULL))
states={};collect_layout(s,isa.calls.indirect_targets(s),isa,source_states=states)
report={'instructions':[vars(x) for x in s if 0x1950<=x.addr<=0x19a4], 'entry_states':[{'context':list(c),'pc':pc,'max1':st.maxima[1],'SP':repr(st.aliases[31])} for (c,pc),st in states.items() if pc in [0x1980,0x1984]],'stack_stop_states':[{'context':list(c),'pc':pc,'SP':repr(st.aliases[31])} for (c,pc),st in states.items() if pc==0x5a4]}
Path('/workspaces/kprog-raw/atetframe277/source-evidence.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(report))
