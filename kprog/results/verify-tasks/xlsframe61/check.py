from pathlib import Path
import sys,json,re,random
sys.path.insert(0,'kprog/x86')
from packed_tag_cells import retain_tag_discriminator
head="stack:\n  - { id: 5, name: '', type: spill-slot, offset: 0, size: 8, alignment: 8,\n      stack-id: default }\n"
reports=[]
for byte in range(8):
 shift=f'    $r3 = SRL_ri $r3, {byte*8}\n' if byte else ''
 src=head+f'body:             |\n  bb.0:\n    STD_imm 0, %stack.5, 0\n    STB32 $w2, %stack.5, {byte}\n    $r3 = LDD %stack.5, 0\n'+shift+'    $w3 = AND_ri_32 $w3, 255\n'
 dst,report=retain_tag_discriminator(src,5,byte)
 for value in [0,4,6,255,256,0xffffffff,0xffffffffffffffff]+[random.Random(byte*100+i).getrandbits(64) for i in range(100)]:
  regs={2:value};mem={5:0};actual=None
  for op in dst.split('body:             |')[1].splitlines():
   m=re.fullmatch(r'    STD_imm 0, %stack\.(\d+), 0',op)
   if m:mem[int(m[1])]=0;continue
   m=re.fullmatch(r'    STD \$r(\d+), %stack\.(\d+), 0',op)
   if m:mem[int(m[2])]=regs[int(m[1])];continue
   m=re.fullmatch(r'    STB32 \$w(\d+), %stack\.(\d+), (\d+)',op)
   if m:
    slot=int(m[2]);sh=int(m[3])*8;mem[slot]=(mem[slot]&~(255<<sh))|((regs[int(m[1])]&255)<<sh);continue
   m=re.fullmatch(r'    \$r(\d+) = LDD %stack\.(\d+), 0',op)
   if m:regs[int(m[1])]=mem[int(m[2])];continue
   m=re.fullmatch(r'    \$w(\d+) = AND_ri_32 \$w(\d+), 255',op)
   if m:regs[int(m[1])]=regs[int(m[2])]&255;continue
   assert not op.strip() or op.strip()=='bb.0:',op
  assert regs[3]==value&255
  assert mem[5]==(value&255)<<(8*byte)
 reports.append(dict(byte=byte,values=107,report=report))
Path('/workspaces/kprog-raw/xlsframe61/word-tag-check.json').write_text(json.dumps(reports,indent=2)+'\n')
print('8 byte offsets, 856 full-width values: masked read and packed bytes preserved')
