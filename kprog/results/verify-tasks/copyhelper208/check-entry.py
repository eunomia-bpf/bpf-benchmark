import sys
from types import SimpleNamespace as N
from dataclasses import dataclass
sys.path.insert(0,"/var/tmp/kprog-worktrees/kprog-copyhelper208/kprog")
import verifier_shaping as s
@dataclass(frozen=True)
class EntryPointer:
 offset:int
isa=N(EntryPointer=EntryPointer,reg_info=lambda a:(a,32 if a=="eax" else 64,0) if a in ("rdi","eax") else None,is_mem=lambda a:a.startswith("["),operand_width=lambda a:32 if a=="[narrow]" else 64)
def prove(origins,dst="rdi",src="[slot]",location=-56):
 i=N(addr=0x846,mnemonic="mov",operands=(dst,src),reloc_symbol=None)
 states={(n,0x846):N(pointers={-56:value}) for n,value in enumerate(origins)}
 return s.x86_entry_pointer_reloads([i],states,{"location":lambda i,a:location},isa=isa)
assert prove([EntryPointer(0),EntryPointer(0)])=={0x846:0}
assert prove([EntryPointer(24),EntryPointer(24)])=={0x846:24}
assert not prove([EntryPointer(0),EntryPointer(8)])
assert not prove([EntryPointer(0),None])
assert not prove([False])
assert not prove([])
assert not prove([EntryPointer(0)],dst="eax")
assert not prove([EntryPointer(0)],src="[narrow]")
assert not prove([EntryPointer(0)],location=None)
print("entry-pointer identity: two exact identities and seven refusal cases passed")
