import sys,subprocess,json
from pathlib import Path
sys.path.insert(0,'kprog/arm64/micro-prog')
import generate_micro_sim_proofs as isa
from verifier_shaping import color_stack_words
obj='/workspaces/kprog-raw/aframe82/gen-bound/arm64_qemu_corpus_19700101_000002_713901-post-TNNfTY/trusted_arm64.proof.o'
t=subprocess.check_output(['llvm-objdump-18','-dr',obj],text=True)
insns=isa.parse_flat_instructions(t.split('Disassembly of section .text:')[1].split('Disassembly of section')[0])
targets=isa.calls.indirect_targets(insns);reads=set();accesses={};states={}
lo,hi,payload=isa.collect_layout(insns,targets,isa,stack_reads=reads,stack_accesses=accesses,source_states=states)
bias=((-min(0,lo)+7)//8)*8;size=max(8,((bias+max(0,hi)+7)//8)*8)
read_offsets={i*8-bias for i in range((size+7)//8) if None in reads or i*8-bias in reads}
live={};cells=color_stack_words(accesses,read_offsets,live)
out={'stack_min':lo,'stack_max':hi,'bias':bias,'size':size,'slot232':cells.get(232-bias)}
print('layout',out)
for pc in [0x2c8c,0x2e0c,0x2e5c,0x2e6c,0x2f10]:
 print(hex(pc), 'access',accesses.get(pc),'live',sorted(x for x in live.get(pc,set()) if x is not None),'state',str(states.get(pc))[:300])
Path('/workspaces/kprog-raw/aframe82/layout-evidence.txt').write_text(str(out)+'\n'+ '\n'.join(f'{hex(pc)} {accesses.get(pc)} live={live.get(pc)}' for pc in [0x2c8c,0x2e0c,0x2e5c,0x2e6c,0x2f10])+'\n')
from collections import OrderedDict
try:
 text=isa.render_program('inspect','vfs_writev_magic_return',OrderedDict([('vfs_writev_magic_return',insns)]),'raw',prelude='\n'.join(f'int {x.reloc_symbol} SEC(".maps");' for x in insns if x.reloc_symbol),program_section='kprobe/inspect',original_source=Path('/dev/null'),original_symbols={x.reloc_symbol for x in insns if x.reloc_symbol})
 Path('/var/tmp/kprog-tmp/aframe82/inspect.c').parent.mkdir(parents=True,exist_ok=True)
 Path('/var/tmp/kprog-tmp/aframe82/inspect.c').write_text(text)
 lines=text.splitlines()
 for label in ['arm64_l_2c8c:','arm64_l_2e0c:','arm64_l_2e5c:']:
  n=lines.index(label);print(label,' | '.join(lines[max(0,n-5):n+6]))
except Exception as e:print('render',str(e)[:250])
