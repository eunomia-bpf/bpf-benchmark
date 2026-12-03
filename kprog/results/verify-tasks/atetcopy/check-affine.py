import random
r=random.Random(6); values=[0,1,7,8,15,16,39,40,0x7fffffff,0x80000000,0xfffffff0,0xfffffff7,0xfffffff8,0xffffffff]
mask=(1<<32)-1;checked=0
for d1,d2 in [(8,16),(0,1),(1,0),(0xffffffff,1),(1,0xffffffff)]:
 for x in values+[r.getrandbits(32) for _ in range(10000)]:
  source=(x+d1)&mask;compared=(x+d2)&mask;delta=(d2-d1)&mask
  assert source==((compared-delta)&mask);checked+=1
print('Modulo-32 affine equivalence cases passed:',checked)
