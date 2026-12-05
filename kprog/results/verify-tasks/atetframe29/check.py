from pathlib import Path
import sys,json,random,re
sys.path.insert(0,'/var/tmp/kprog-worktrees/kprog-atetframe29/kprog');import verifier_shaping as v
head='stack:\n'+''.join(f"  - {{ id: {i}, name: '', type: spill-slot, offset: 0, size: 8, alignment: 8,\n      stack-id: default }}\n" for i in range(4))+'body:             |\n'
cases={
 'upper-preserved':'STD $r1, %stack.0, 0\n$r2 = LDD %stack.0, 0\nSTD $r2, %stack.1, 0\nSTW_imm 7, %stack.0, 0\n$r3 = LDD %stack.1, 0\nSTD $r3, %stack.2, 0\n$r4 = LDD %stack.2, 0',
 'partial-constant':'STD $r1, %stack.0, 0\nSTW_imm 7, %stack.0, 0\n$r3 = LDD %stack.0, 0\nSTD $r3, %stack.1, 0\n$r4 = LDD %stack.1, 0',
 'partial-register':'STD $r1, %stack.0, 0\nSTW32 $w2, %stack.0, 0\n$r3 = LDD %stack.0, 0\nSTD $r3, %stack.1, 0\n$r4 = LDD %stack.1, 0',
 'repeated-partial':'STD $r1, %stack.0, 0\nSTD $r1, %stack.1, 0\nSTW_imm -1, %stack.0, 0\nSTW_imm 17, %stack.1, 0\n$r3 = LDD %stack.0, 0\n$r4 = LDD %stack.1, 0'}
def execute(doc,regs):
 mem=bytearray(32);regs=dict(regs)
 def read(reg): return regs[int(reg[1:])] & ((1<<(32 if reg[0]=='w' else 64))-1)
 for line in doc.split('  bb.0:\n')[1].splitlines():
  line=line.strip();m=re.fullmatch(r'(STD|STW32|STD_imm|STW_imm) (?:\$([rw]\d+)|(-?\d+)), %stack\.(\d+), (\d+)',line)
  if m:
   op,reg,imm,slot,offset=m.groups();width=8 if op.startswith('STD') else 4;val=read(reg) if reg else int(imm);pos=int(slot)*8+int(offset);mem[pos:pos+width]=(val&((1<<(8*width))-1)).to_bytes(width,'little');continue
  m=re.fullmatch(r'\$([rw]\d+) = (LDD|LDW32) %stack\.(\d+), (\d+)',line)
  if m:
   reg,op,slot,offset=m.groups();pos=int(slot)*8+int(offset);regs[int(reg[1:])]=int.from_bytes(mem[pos:pos+(8 if op=='LDD' else 4)],'little');continue
  m=re.fullmatch(r'\$([rw]\d+) = (MOV_ri(?:_32)?|LSH_ri|OR_rr) (?:killed )?(?:\$([rw]\d+)|(-?\d+))(?:, (?:killed )?(?:\$([rw]\d+)|(\d+)))?',line)
  if not m:raise AssertionError(line)
  reg,op,src,imm,rhs,amount=m.groups();value=read(src) if src else int(imm)
  if op=='LSH_ri':value <<= int(amount)
  if op=='OR_rr':value |= read(rhs)
  regs[int(reg[1:])]=value&((1<<(32 if reg[0]=='w' else 64))-1)
 return regs
rows=[];rng=random.Random(29)
for name,body in cases.items():
 doc=head+'  bb.0:\n'+''.join('    '+l+'\n' for l in body.splitlines());out,rec=v.recompute_frame_bytes(doc)
 for i in range(128):
  initial={r:rng.getrandbits(64) for r in range(11)};a=execute(doc,initial);b=execute(out,initial)
  assert a[4]==b[4],(name,i,a[4],b[4])
 rows.append(dict(case=name,inputs=128,passed=True,changes=rec))
Path('/workspaces/kprog-raw/atetframe29/checks.json').write_text(json.dumps(rows,indent=2)+'\n');print('byte-provenance cases',len(rows),'inputs',len(rows)*128,'passed')
