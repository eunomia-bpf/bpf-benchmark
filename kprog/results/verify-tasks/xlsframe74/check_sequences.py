from pathlib import Path
import random,json
ns={};code=Path('/workspaces/kprog-raw/xlsframe74/check_layout.py').read_text();exec(code.split("rng=random.Random(74);result=[]")[0],ns)
from scalar_payload_layout import layout_scalar_payloads
from verifier_shaping import machine_blocks,register_effects
rng=random.Random(7401);programs=0;executions=0
ops=['STW32 $w1, %stack.0, 0','STW32 $w2, %stack.0, 0','STD $r8, %stack.0, 0','STD $r9, %stack.0, 0','$w3 = LDW32 %stack.0, 0','$r3 = LDD %stack.0, 0']
for i in range(1000):
 body='  bb.0:\n'+'\n'.join('    '+rng.choice(ops) for _ in range(12))+'\n    $r0 = XOR_rr $r3, $r8\n    RET'
 original=ns['document'](body);docs,rows=layout_scalar_payloads(original.split('\n---\n'),machine_blocks,register_effects);changed='\n---\n'.join(docs)
 for j in range(16):
  initial=[rng.getrandbits(64) for _ in range(11)]
  assert ns['execute'](original,initial)==ns['execute'](changed,initial),(i,j)
  executions+=1
 programs+=1
print(json.dumps(dict(status='passed',programs=programs,executions=executions,seed=7401)))
