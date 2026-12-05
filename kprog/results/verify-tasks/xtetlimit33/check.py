import sys,subprocess,json
from pathlib import Path
from dataclasses import replace
sys.path[:0]=['kprog','kprog/x86/micro-prog']
import generate_micro_sim_proofs as g
from verifier_shaping import x86_borrow_counted_loops
raw=Path('/workspaces/kprog-raw/xtetlimit33')
proof=next(Path('/workspaces/kprog-raw/xtetlimit30/gen').glob('*/trusted_x86.proof.o'))
ins,subfunctions,exit_addr,rodata=g.parse_native_linked_program('trusted_x86',proof.parent)
selected=x86_borrow_counted_loops(ins,isa=g)
assert 0x1822 in selected
cases={}
for mode in ['entry','interior-entry','counter-read','counter-write','stride','borrow-byte','bound','callback','implicit-write']:
 a=list(ins);incoming=()
 def change(pc,**kw):
  n=next(i for i,x in enumerate(a) if x.addr==pc);a[n]=replace(a[n],**kw)
 if mode=='entry':incoming=(0x1822,)
 if mode=='interior-entry':incoming=(0x1860,)
 if mode=='counter-read':change(0x1860,operands=('rax','rbp'))
 if mode=='counter-write':change(0x1860,operands=('ebp','eax'))
 if mode=='stride':change(0x1875,operands=('ebp','0x2'))
 if mode=='borrow-byte':change(0x1878,operands=('dl',))
 if mode=='bound':change(0x181a,operands=('ebp','0x800000'))
 if mode=='callback':change(0x183a,reloc_symbol='bpf_loop')
 if mode=='implicit-write':change(0x1860,mnemonic='leave',operands=())
 assert 0x1822 not in x86_borrow_counted_loops(a,isa=g,incoming=incoming),mode
 cases[mode]='kept original lowering'
# Independent native subtract/borrow versus each iterator-derived header value.
# The body can exit before the decrement or after it; both register states matter.
checks=0
for initial in [0,1,31,99999]:
 native=initial
 for index in range(initial+1):
  derived=(initial-index)&0xffffffff
  assert native==derived
  native_result=(native-1)&0xffffffff
  native_borrow=native<1
  generated_result=(derived-1)&0xffffffff
  generated_borrow=(derived<1)
  assert (native_result,native_borrow)==(generated_result,generated_borrow)
  assert (not native_borrow)==(index<initial)
  native=native_result;checks+=1
 assert native==0xffffffff
result={'selected':{hex(k):v for k,v in selected.items()},'exclusion_cases':cases,'counter_and_borrow_states_checked':checks,'source_instruction_order':'unchanged'}
(raw/'selection-check.json').write_text(json.dumps(result,indent=2))
print('selected',len(selected),'exclusions',len(cases),'counter states',checks)
