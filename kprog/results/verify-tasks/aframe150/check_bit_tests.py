from pathlib import Path
import importlib.util,json,sys
from types import SimpleNamespace
W=Path('/var/tmp/kprog-worktrees/kprog-aframe150')
spec=importlib.util.spec_from_file_location('ts',W/'kprog/arm64/trusted_specializer.py');ts=importlib.util.module_from_spec(spec);spec.loader.exec_module(ts)
from verifier_shaping import Arm64RangeProvenance
isa=ts.gen
cases=[]
for op in ('tbz','tbnz'):
 for reg in ('x8','w8'):
  for bit in (0,31) if reg.startswith('w') else (0,31,63):
   for alias,ghost,expected in [(False,False,True),(False,True,False),(None,False,False),(0,False,False),(32,False,False)]:
    insn=isa.NativeInsn(0x100,op,(reg,'#'+str(bit),'0x108'),f'{op} {reg}, #{bit}, 108')
    p=Arm64RangeProvenance.__new__(Arm64RangeProvenance)
    p.isa=isa;p.insns=[insn];p.zero_tails={};p.intervals={};p.branches={};p.loads={};p.nonstack_fills=set()
    aliases=[None]*64;aliases[8]=alias;ghosts=[False]*64;ghosts[8]=ghost
    p.nonstack_states={0x100:SimpleNamespace(aliases=aliases,ghost=ghosts)}
    p.all_addrs={0x100,0x104,0x108};p.next_by_addr={0x100:0x104};p.targets_by_addr={};p.rodata_idents={};p.reloc_idents={}
    lines=[];changed=p.append_access_range(lines,0,set())
    assert changed is expected,(op,reg,bit,alias,ghost,lines)
    if changed:
     text='\n'.join(lines)
     assert f'ARM64_SIM_A64_{op.upper()}(ARM64_X8, {bit},' in text,text
     assert text.count('#define ARM64_SIM_L_KNOWN_NONSTACK_BASE')==2,text
     assert lines[-1]=='#define ARM64_SIM_L_KNOWN_NONSTACK_BASE (-1)'
    cases.append(dict(op=op,reg=reg,bit=bit,alias=alias,ghost=ghost,selected=changed))
report={'cases':len(cases),'all_passed':True,'coverage':'TBZ/TBNZ, W/X registers, boundary bits, scalar, unknown, stack zero/nonzero offsets, return coordinate; original branch handler retained'}
Path('/workspaces/kprog-raw/aframe150/bit-test-check.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(report))
