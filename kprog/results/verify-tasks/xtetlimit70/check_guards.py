"""Check the existing producer/use guards that authorize arithmetic SETcc."""
from pathlib import Path
from types import SimpleNamespace
import os,sys,json
W=Path(os.environ['KPROG_PROOF_ROOT']);sys.path[:0]=[str(W/'kprog'),str(W/'kprog/x86/micro-prog')]
import generate_micro_sim_proofs as g

def ins(addr,end,op,*args):
 return SimpleNamespace(addr=addr,end_addr=end,mnemonic=op,operands=args,reloc_target=None,reloc_symbol=None)
def check(rows,expected,*,incoming=()):
 got=g.x86_scalar_condition_values(rows,isa=g,incoming=incoming)
 assert (0 in got)==expected,(rows,expected,got)
checks=0
for reg in ['al','ax','eax']:
 for op in ['cmp','test','and','or','xor']:
  for use in ['sete','setz','setne','setnz']:
   rows=[ins(0,2,op,reg,'5'),ins(2,4,use,'ah'),ins(4,6,'xor','ecx','ecx')]
   check(rows,True);checks+=1
base=[ins(0,2,'cmp','eax','5'),ins(2,4,'setne','sil'),ins(4,6,'xor','ecx','ecx')]
for incoming in [{2},{4}]:check(base,False,incoming=incoming);checks+=1
bad=[
 [ins(0,2,'cmp','rax','5'),*base[1:]],
 [ins(0,2,'cmp','DWORD PTR [rax]','5'),*base[1:]],
 [base[0],ins(2,4,'setne','BYTE PTR [rax]'),base[2]],
 [base[0],ins(2,4,'seta','sil'),base[2]],
 [base[0],ins(3,4,'setne','sil'),base[2]],
 [*base[:2],ins(4,6,'adc','ecx','ecx')],
 [*base[:2],ins(4,6,'mov','ecx','DWORD PTR [rax]'),ins(6,8,'xor','ecx','ecx')],
 [*base[:2],ins(4,6,'call','100'),ins(6,8,'xor','ecx','ecx')],
 [*base,ins(6,8,'jmp','2')],
]
for rows in bad:check(rows,False);checks+=1
print(json.dumps(dict(guard_cases=checks,accepted_shapes=60,changed_premise_cases=checks-60)))
