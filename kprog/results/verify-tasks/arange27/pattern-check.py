from pathlib import Path
from types import SimpleNamespace as N
import sys
sys.path.insert(0,'/var/tmp/kprog-worktrees/kprog-arange27/kprog')
import verifier_shaping as v
class ISA:
 reg_const=staticmethod(lambda r:'ARM64_X'+r[1:])
 branch_target=staticmethod(lambda s:int(s,0))
 parse_imm=staticmethod(lambda s:int(s.lstrip('#'),0))
 split_operands=staticmethod(lambda s:tuple(x.strip() for x in s.split(',')))
 label=staticmethod(lambda a:f'arm64_l_{a:x}')
isa=ISA()
base=[('cmp',('x9','#4095')),('b.eq',('0x700',)),('ldrb',('w10','[x8, x9]')),('strb',('w10','[x0, x9]')),('add',('x9','x9','#1')),('tst',('w10','#255')),('b.ne',('TARGET',)),('b',('0x704',))]
zero=('mov',('x9','xzr'))
cases=[('contiguous',[zero],False,True),('independent',[zero,('mov',('x25','x28'))],False,True),('counter alias',[zero,('mov',('w9','w28'))],False,False),('external entry',[zero,('mov',('x25','x28'))],True,False),('prior zero',[('mov',('x25','xzr')),zero],False,True),('other instruction',[zero,('add',('x25','x28','#1'))],False,False)]
for name,prefix,external,want in cases:
 idx=len(prefix);pc=0x100+idx*4;raw=prefix+[(m,tuple(hex(pc) if x=='TARGET' else x for x in ops)) for m,ops in base];ins=[N(addr=0x100+i*4,mnemonic=m,operands=ops) for i,(m,ops) in enumerate(raw)];back=ins[idx+6].addr;incoming={pc,0x700,0x704}
 if external:incoming.add(ins[idx-1].addr)
 lines=[];fused=set();v.append_bounded_copy(lines,idx,fused,isa=isa,insns=ins,incoming=incoming,headlen_incoming={pc:{back}},all_addrs={i.addr for i in ins}|{0x700,0x704})
 got=any('arm64_sim_bpf_copy_scalar8(' in l for l in lines)
 assert got==want,(name,got,want)
 assert not fused
print('6 copy-entry recognition cases passed: original, independent move, alias, entry, prior zero, other instruction')
