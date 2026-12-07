from pathlib import Path
import json, shutil, subprocess
R=Path('/workspaces/kprog-raw/atetframe316');C=Path('/workspaces/.agent-state/kprog-lanes/coordinator');D=Path('/workspaces/repository/kprog/results/verify-tasks/atetframe316');D.mkdir(parents=True,exist_ok=True)
state=json.loads((R/'completion-state.json').read_text()) if (R/'completion-state.json').exists() else dict(state='generation and dependent first-load pipeline running',tetragon='0/1',details='No new verdict yet.',next='Read completion-state.json, generation and preparation outputs; collect the first incomplete step without repeating a claim or load. On acceptance land the candidates; on refusal inspect the mapped instruction and change the next measured native value.')
text='''atetframe316: preserve the saved link-register tag independently of sibling tags.

Production candidates:
07ea518fc0 Carry native byte-comparison lowering into the next return-tag step.
853c26a543 Keep the saved link-register tag independent of sibling frame tags.
Design: a faithful ISA interpreter specialized to the target program.

Retained B at 4007a95e09/a769af6147: refused at B123173 / P0x1b7c after 3416031 processed, frame 472 B.
B at 6391bd5e8d: refused at B222136 / P0x1d48 after 2797109 processed, frame 472 B, rounded chain 480 B.
The retained log maps B155998-B156075 to the saved LR tag at slot 10: native offset -112 plus bias 192 gives byte 80. The packed word at fp-448 has var_off (0;0xbbb6090000000000); its selected nibble is (0;9). At B156408 the return dispatch retains a tag in 0..8 and reaches the existing rejection branch. Both earlier verdicts stay attached to their bytecode.
The candidate gives slot 10 an independent logical tag word. Every tag value, native byte value, flag and return-dispatch branch is preserved. Packed read/write checks cover six capacities; 32 focused tests pass.

State: '''+state['state']+'\n'+state.get('details','')+'\n'
text+='\nNamed counts (accepted/total): BCC 0/0 -> 0/0; Cilium 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/1 -> '+state['tetragon']+'; Tracee 0/0 -> 0/0. Application-wide counts come from the coordinator census.\n'
text+='Source and verification-tool commit: '+(R/'source-commit.txt').read_text().strip()+'\n'
text+='Exact next step: '+state['next']+'\n'
if state.get('landed_commits'):text+='Landed commits: '+state['landed_commits']+'\n'
for name in ['generate','prepare','completion']:
 p=R/(name+'.pid')
 if p.exists():text+=name+'.pid: '+p.read_text().strip()+'\n'
text+='Expected generation finish about 2026-12-07T12:01Z; completion deadline 2026-12-07T12:18Z. Raw output: /workspaces/kprog-raw/atetframe316/.\n'
for p in [D/'README.md',D/'result.md',C/'cx/atetframe316/result.md']:p.write_text(text)
for pattern in ['*.py','*.sh','*.tsv','*.pid','*.rc','*.txt','*.json','*-tests.log','*-commit.log','land.log','drop.log']:
 for p in R.glob(pattern):
  if p.name.endswith('context.json') or p.name in ['source-pc-map.json','candidate-loop-evidence.json']:continue
  if p.stat().st_size<200000:shutil.copyfile(p,D/p.name)
for p in (R/'results').glob('*/*'):
 if p.is_file() and p.stat().st_size<50000000:shutil.copyfile(p,D/p.name)
print(state['state'])
