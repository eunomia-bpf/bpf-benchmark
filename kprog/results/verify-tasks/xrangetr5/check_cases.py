import sys
from pathlib import Path
from dataclasses import replace
sys.path.insert(0,str(Path(__file__).resolve().parents[3]/'x86'))
import trusted_specializer as a
from verifier_shaping import x86_scalar_copy_loops,x86_stack_string_zero_tails
root=Path('/workspaces/kprog-raw/xrangetr5/current/x86_kvm_corpus_20261201_143829_608812-post-6ZvgvX')
ins,_,exit_,_=a.gen.parse_native_linked_program('trusted_x86',root)
def folds(program):
 states={};a.gen.check_definedness(program,{},exit_,a.gen,incoming_states=states,packet_abi=False)
 return x86_stack_string_zero_tails(program,x86_scalar_copy_loops(program,isa=a.gen),states,isa=a.gen)
assert folds(ins)[0xdf8][2]==92
without_zero=[replace(i,operands=(i.operands[0],'0x1010101')) if i.addr==0x19 else i for i in ins]
assert 0xdf8 not in folds(without_zero)
overwrite=[replace(i,operands=('QWORD PTR [rsp+0x9c]','rcx')) if i.addr==0xcb0 else i for i in ins]
assert 0xdf8 not in folds(overwrite)
unknown_call=[replace(i,reloc_symbol='unknown_writer') if i.addr==0xd1 else i for i in ins]
assert 0xdf8 not in folds(unknown_call)
print('four cases passed: retained exact zero, nonzero initializer, overlapping overwrite, unknown call')
