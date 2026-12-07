import sys, unittest
from pathlib import Path
from types import SimpleNamespace as N
sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from verifier_shaping import x86_dead_rdi_joins as query
def x86_dead_rdi_joins(bodies, *, isa):
    return query(bodies, isa=isa, register="X86_RSI")
class ISA:
    has_direct_branch_target = staticmethod(lambda s: s.startswith('0x'))
    branch_target = staticmethod(lambda s: int(s, 16))
def ins(a, op='nop', target=None, read=False, mask=0, symbol=None):
    return N(addr=a, end_addr=a+1, mnemonic=op,
             operands=[] if target is None else [hex(target)],
             reloc_target=None, reloc_symbol=symbol,
             effects=N(reads=(('X86_RSI', 1),) if read else (),
                       writes=(('X86_RSI', mask),) if mask else ()))
def body(tail):
    return [ins(0,'je',2),ins(1,'jmp',2),ins(2),*tail]
class DeadRdi(unittest.TestCase):
    def test_zero_argument_helper_ends_incoming_lifetime(self):
        self.assertIn(2,x86_dead_rdi_joins([body([ins(3,'call',symbol='bpf_get_current_pid_tgid'),ins(4,'ret')])],isa=ISA))
    def test_unknown_call_keeps_argument(self):
        self.assertNotIn(2,x86_dead_rdi_joins([body([ins(3,'call',symbol='other'),ins(4,'ret')])],isa=ISA))
    def test_partial_write_keeps_upper_bytes(self):
        self.assertNotIn(2,x86_dead_rdi_joins([body([ins(3,mask=0xff),ins(4,read=True),ins(5,'ret')])],isa=ISA))
    def test_full_write_ends_lifetime(self):
        self.assertIn(2,x86_dead_rdi_joins([body([ins(3,mask=(1<<64)-1),ins(4,'ret')])],isa=ISA))
    def test_internal_callee_read_is_live(self):
        self.assertNotIn(2,x86_dead_rdi_joins([body([ins(3,'call',10),ins(4,'ret')]),[ins(10,read=True),ins(11,'ret')]],isa=ISA))
    def test_unknown_transfer_retains_state(self):
        self.assertEqual([],x86_dead_rdi_joins([body([ins(3,'jmp')])],isa=ISA))
    def test_outer_return_observes_register(self):
        self.assertNotIn(2,x86_dead_rdi_joins([body([ins(3,'ret')])],isa=ISA))
    def test_external_displacement_is_not_a_local_entry(self):
        caller=body([ins(3,'call',10,symbol='other'),ins(4,'ret')])
        callee=[ins(10,mask=(1<<64)-1),ins(11,'ret')]
        self.assertNotIn(2,x86_dead_rdi_joins([caller,callee],isa=ISA))
if __name__=='__main__': unittest.main()
