import sys
from types import SimpleNamespace as N
sys.path.insert(0,"/var/tmp/kprog-worktrees/kprog-copyhelper208/kprog")
import verifier_shaping as s
regs=["X86_RSP","X86_RDI"]
isa=N(REGS={r:(r,64,0) for r in regs}, is_indirect_branch=lambda i:False,
 reg_info=lambda a:(a,64,0) if a in regs else None,is_mem=lambda a:a.startswith("["),
 operand_width=lambda a:32 if a=="[partial]" else 64,
 parse_mem_terms=lambda a:("X86_RSP","X86_REG_NONE",0,-56),branch_target=lambda a:int(a))
def ins(pc,op,a=(),symbol=None,writes=()):return N(addr=pc,mnemonic=op,operands=a,reloc_symbol=symbol,effects=N(writes=tuple((r,64) for r in writes)))
def prove(write=None,helper="bpf_map_delete_elem",incoming=()):
 code=[ins(1,"mov",("[slot]","X86_RDI")),ins(2,"call",("ignored",),helper),ins(3,"mov",("X86_RDI","[slot]"),writes=("X86_RDI",)),ins(4,"call",("ignored",),"bpf_tail_call")]
 if write:code.insert(2,ins(25,"mov",(write,"X86_RDI")))
 states={(0,2):N(aliases=(-128,False))}
 memory={"location":lambda i,a:-56}
 return s.x86_copy_destination_reloads(code,states,memory,{},isa=isa,incoming=incoming)
assert prove()[3]["initializer"]==1
assert prove()[3]["slot"]==-56
assert not prove("[partial]")
assert not prove(helper="unknown_writer")
assert not prove(incoming=(2,))
print("unchanged helper-context transport: positive path and three refusal cases passed")
