"""Record explicit-register uses and the retained private spill lifetime."""
from pathlib import Path
import collections,json,re
R=Path('/workspaces/kprog-raw/atetframe257')
rows=json.loads((R/'native.json').read_text())
body=[i for i in rows if 0x1518<=int(i['P'],16)<0x1ab4]
by={int(i['P'],16):i for i in body}
def reg(args):return {int(n) for n in re.findall(r'\b[wx](\d+)\b', ', '.join(args))}
defining=set('sub mov adrp adr add ldr ldrb ldrh ldrsb ldrsh ldrsw lsr asr lsl orr ands and cinv orn neg eor mvn ubfx sbfx ubfiz subs adds csel cset mul msub'.split())
readers=[];defs=[]
for i in body:
 op,args=i['op'],i['args'];used=reg(args);defined=set()
 if op in defining:defined=reg(args[:1]);used=reg(args[1:])
 elif op=='ldp':defined=reg(args[:2]);used=reg(args[2:])
 if 2 in used:readers.append(i)
 if 2 in defined:defs.append(i)
evidence=dict(request='post-JJoagQ',source_commit='1c62a4d15be89f6698fd9c7eccfff4d1d74d10ca',
 native_definition=[i for i in rows if int(i['P'],16) in [0xbbc,0xbc0,0xbc4]],
 native_call=[i for i in rows if int(i['P'],16) in [0xc44,0xc48]],
 explicit_X2_reads_in_equal=readers,explicit_X2_definitions_in_equal=defs,
 machine_spill_definition=dict(B=[27784,49163],native_region='P0xbdc',value='R1; zero-extended W2 load or the retained lowered load alternatives'),
 first_machine_spill_read=dict(B=52693,native_region='P0x1534',operation='R2 = *(u64 *)(fp-312); comparison against 4097'),
 checkpoint_first_events=json.loads((R/'slot312-first-events.json').read_text()),
 scope='Native explicit register operands and direct retained spill accesses. The production pass establishes its own complete nonescaping frame-index use set and CFG liveness, independent of native register attribution. Native helper effects and values copied into other registers are retained.')
(R/'native-lifetime-evidence.json').write_text(json.dumps(evidence,indent=2)+'\n')
print('native definition P0xbc0, spill first read B52693/P0x1534; explicit X2 reads',len(readers),'definitions',len(defs))
