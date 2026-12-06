from pathlib import Path
import sys,re,random,json
sys.path.insert(0,'/var/tmp/kprog-worktrees/kprog-xlsframe77/kprog')
# Reuse the original value-level interpreter, extending it for the new exact
# low32 readback and the branch-discriminator operations.
source=Path('/workspaces/kprog-raw/xlsframe74/check_layout.py').read_text()
source=source[:source.index("cases['live-temporary']")]
source=source.replace("'/var/tmp/kprog-worktrees/kprog-xlsframe72/kprog'", "'/var/tmp/kprog-worktrees/kprog-xlsframe77/kprog'")
source=source.replace("  m=re.fullmatch(r'JMP", """  m=re.fullmatch(r'\\$w(\\d+) = AND_ri_32 \\$w(\\d+), (-?\\d+)',l)
  if m:regs[int(m[1])]=regs[int(m[2])]&int(m[3])&0xffffffff;continue
  m=re.fullmatch(r'\\$w(\\d+) = COPY \\$w(\\d+)',l)
  if m:regs[int(m[1])]=regs[int(m[2])]&0xffffffff;continue
  m=re.fullmatch(r'JNE_ri_32 \\$w(\\d+), 4, %bb\\.(\\d+)',l)
  if m:
   if regs[int(m[1])]&0xffffffff!=4:pc=labels[int(m[2])]
   continue
  m=re.fullmatch(r'JMP""")
source=source.replace("  m=re.fullmatch(r'JMP","  m=re.fullmatch(r'\\$r(\\d+) = LD_imm64 (-?\\d+)',l)\n  if m:regs[int(m[1])]=int(m[2])&0xffffffffffffffff;continue\n  m=re.fullmatch(r'JMP")
ns={};exec(source,ns)
layout=ns['layout_scalar_payloads'];blocks=ns['machine_blocks'];effects=ns['register_effects']
def case(load='$w2 = LDW32 %stack.0, 0',middle='$w3 = COPY $w2\n    $w3 = AND_ri_32 $w3, 255'):
 return ns['document']('''  bb.0:
    successors: %bb.1, %bb.2
    STW32 $w1, %stack.0, 0
    '''+load+'\n    '+middle+'''
    JNE_ri_32 $w3, 4, %bb.2
    JMP %bb.1
  bb.1:
    $w0 = LDW32 %stack.0, 0
    RET
  bb.2:
    $w0 = LDW32 %stack.0, 0
    RET''')
cases={'masked-tag':(case(),1),'clobbered-mask':(case(middle='$w3 = COPY $w2\n    $w3 = AND_ri_32 $w3, 255\n    $w3 = COPY $w5'),0),'unmasked-value':(case(middle='$w3 = COPY $w2'),0),'unrelated-mask':(case(middle='$w3 = AND_ri_32 $w5, 255'),0)}
full=case(load='$r2 = LDD %stack.0, 0').replace('STW32 $w1, %stack.0, 0','STD $r1, %stack.0, 0').replace('$w0 = LDW32 %stack.0, 0','$r0 = LDD %stack.0, 0').replace('    STD $r1','    $r1 = LD_imm64 81985529216486884\n    STD $r1')
cases['full-width-discriminator']=(full,1)
rng=random.Random(76);rows=[]
for name,(original,expected) in cases.items():
 docs,report=layout(original.split('\n---\n'),blocks,effects);changed='\n---\n'.join(docs)
 actual=sum(x['discriminator_components'] for x in report)
 assert actual==expected,(name,report)
 for _ in range(2048):
  initial=[rng.getrandbits(64) for _ in range(11)]
  # Both branch paths, including nonzero upper 32 bits at the widened store.
  initial[1]=(initial[1]&~255)|(4 if _%2 else 7)
  assert ns['execute'](original,initial)==ns['execute'](changed,initial),name
 rows.append(dict(case=name,discriminator_components=actual,executions=2048))
print(json.dumps(dict(status='passed',cases=rows,total_executions=len(cases)*2048)))
