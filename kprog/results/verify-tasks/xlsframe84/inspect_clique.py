from pathlib import Path
import sys,re,json,collections
sys.path.insert(0,'/var/tmp/kprog-worktrees/kprog-xlsframe84/kprog')
import verifier_shaping as v
s=Path('/var/tmp/kprog-tmp/xlsframe84/pre-color-1.mir').read_text();head,body=s.split('body:             |',1)
clique=set(json.loads(Path('/workspaces/kprog-raw/xlsframe83/graph-analysis.json').read_text())['clique_slots'])
rows={slot:dict(slot=slot,ops=collections.Counter(),stores=0,immediates=collections.Counter(),definitions=collections.Counter(),examples=[]) for slot in clique}
blocks=v.machine_blocks(body)
for n,b in blocks.items():
 for i,l in enumerate(b['lines']):
  refs=set(map(int,re.findall(r'%stack\.(\d+)',l)))&clique
  for slot in refs:
   row=rows[slot];opcode=re.sub(r'^\s*(?:(?:dead )?\$[rw]\d+ = )?','',l).split()[0];row['ops'][opcode]+=1
   if opcode=='STD_imm':row['immediates'][l.strip().split()[1]]+=1
   m=re.match(r'\s*STD (?:killed )?\$r(\d+),',l)
   if m:
    row['stores']+=1;reg=int(m[1])
    for t in reversed(b['lines'][:i]):
     if reg in v.register_effects(t)[1]:
      op=re.sub(r'^\s*(?:(?:dead )?\$[rw]\d+ = )?','',t).split()[0];row['definitions'][op]+=1
      if len(row['examples'])<2:row['examples'].append(dict(block=n,store_index=i,definition=op))
      break
    else:row['definitions']['predecessor']+=1
out=list(rows.values());Path('/workspaces/kprog-raw/xlsframe84/clique-definitions.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
