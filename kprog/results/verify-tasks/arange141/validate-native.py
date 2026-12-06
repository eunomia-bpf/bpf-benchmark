import json
from pathlib import Path
r=Path('/workspaces/kprog-raw/arange141')
ins=json.loads((r/'native-tail.json').read_text());d={int(x['P'],16):x['instruction'] for x in ins}
assert d[0x381c]=='cmp\tx25, #0xffe'
assert d[0x3830]=='and\tx8, x8, #0x3fff'
assert d[0x389c]=='strb\tw9, [x0, w8, uxtw]'
maximum=-1
for length in range(4095):
 offset=0;accesses=[]
 if length>=8:
  while True:
   accesses.append((offset,8));compare=offset+16;offset+=8
   if compare>length:break
 if length&4:accesses.append((offset,4));offset|=4
 if length&2:accesses.append((offset,2));offset+=2
 if length&1:accesses.append((offset,1))
 assert sum(n for _,n in accesses)==length
 assert all(a+n<=length for a,n in accesses)
 if accesses:maximum=max(maximum,16383+144+max(a+n-1 for a,n in accesses))
assert maximum==20620 and maximum<25632
print('4095 native lengths preserve copy-access bounds; maximum byte 20620')
def flags(a,b,w):
 result=(a-b)&((1<<w)-1)
 return result>>(w-1),int(result==0),int(a>=b),int(bool(((a^b)&(a^result))&(1<<(w-1))))
for width in [32,64]:
 for length in range(4096):
  i=0
  while True:
   compare=i+16;i+=8;f=flags(compare,length,width)
   if not(not f[2] or f[1]):break
  n=max(1,length//8)
  assert (i,compare,f)==(8*n,8*n+8,flags(8*n+8,length,width))
print('8192 final-register and NZCV cases passed')
