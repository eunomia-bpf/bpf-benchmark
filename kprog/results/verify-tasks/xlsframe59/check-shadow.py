from pathlib import Path
import json,re,sys,gzip
sys.path.insert(0,'/var/tmp/kprog-worktrees/kprog-xlsframe59/kprog')
import verifier_shaping as v
r=Path('/workspaces/kprog-raw/xlsframe59');s=Path('/var/tmp/kprog-tmp/xlsframe59')
t=(s/'LSEu4v.separate-ext.mir').read_text();body=next(d.split('body:             |',1)[1] for d in t.split('\n---\n') if 'body:             |' in d);blocks=v.machine_blocks(body)
j=json.loads((r/'merged-shadow.json').read_text());slot=j['shadow_slot'];tag=j['component_byte'];clone=j['temporary_overwritten_in_successor']
def ins(n):return [l.strip() for l in blocks[n]['lines'] if l.strip() and not l.strip().startswith(('liveins:','successors:','DBG_'))]
assert ins(30107)[0]=='$w1 = LDB32 %stack.'+str(slot)+', 0'
assert [n for n in blocks if any(re.match(r'STB32 \$w\d+, %stack\.'+str(slot)+', 0$',l) for l in ins(n))]==[30094,30096,30097,30103]
for n in [30094,30096,30103]:
 a=ins(n);pos=next(i for i,l in enumerate(a) if re.match(r'\$w6 = (?:COPY|MOV_ri_32)',l));assert a[pos+1]=='STB32 $w6, %stack.'+str(slot)+', 0'
a=ins(30097);pos=next(i for i,l in enumerate(a) if '$w6 = LDW32 %stack.1382, 0' in l);assert a[pos+1:pos+3]==['$w1 = LDB32 %stack.'+str(tag)+', 0','STB32 $w1, %stack.'+str(slot)+', 0']
assert blocks[30097]['successors']==[clone];assert ins(clone)[0]=='$w1 = LDB32 %stack.'+str(tag)+', 0'
trace=json.loads(Path('/workspaces/kprog-raw/xlsframe41/wide-use-trace.json').read_text());preserved=[]
for row in trace['full_word_uses']:
 if row['block']==30107:
  assert row['instruction'].startswith('$w1 = COPY $w6,');continue
 canonical=lambda x:re.sub(r'%stack\.\d+','%stack',x.replace('killed ',''))
 assert canonical(row['instruction']) in [canonical(l) for l in ins(row['block'])],row
 preserved.append(row['block'])
lines=t.splitlines();stores=[n for n,l in enumerate(lines) if re.match(r'\s*STW32 (?:killed )?\$w\d+, %stack\.1382, 0',l)];assert len(stores)==24
assert all(re.match(r'\s*STB32 \$w\d+, %stack\.'+str(tag)+', 0',lines[n+1]) for n in stores)
e=dict(shadow_definitions=j['definitions'],shadow_use_block=30107,shadow_slot=slot,full_word_use_blocks_preserved=preserved,component_matching_byte_stores=24,temporary_overwritten_by_successor=True)
(r/'shadow-proof.json').write_text(json.dumps(e,indent=2)+'\n');print('shadow proof: four definitions, seven remaining full-word uses and 24 stores preserved; one masked use replaced')
