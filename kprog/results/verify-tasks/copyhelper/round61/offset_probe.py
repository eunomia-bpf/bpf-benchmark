import sys,re,json,subprocess
from pathlib import Path
sys.path.insert(0,'/var/tmp/kprog-worktrees/kprog-copyhelper61/kprog');import verifier_shaping as v
tmp=Path('/var/tmp/kprog-tmp/copyhelper61');raw=Path('/workspaces/kprog-raw/copyhelper61')
docs=(tmp/'fg2gAp.mir').read_text().split('\n---\n');di=next(i for i,d in enumerate(docs) if 'body:             |' in d);head,body=docs[di].split('body:             |',1);b=v.machine_blocks(body);parents={n:[] for n in b}
for n,x in b.items():
 for q in x['successors']:parents[q].append(n)
def reach(seeds,edges):
 todo=list(seeds);seen=set()
 while todo:
  n=todo.pop()
  if n in seen:continue
  seen.add(n);todo.extend(edges(n))
 return seen
restores=[21698,21841,47943,48086,48254,48397,48568,48711]
forward=reach(b[21525]['successors'],lambda n:b[n]['successors'])
corridor=forward & reach(restores,lambda n:parents[n]);writes=[]
for n in corridor:
 for i,l in enumerate(b[n]['lines']):
  if re.search(r'\bST\w* .*%stack\.325,',l):writes.append((n,i,l.strip()))
raw.joinpath('slot360-base-preservation.json').write_text(json.dumps(dict(slot=325,restores=restores,corridor=len(corridor),writes=writes),indent=2))
print('slot360 reconstruction base325:',len(writes),'intervening stores',flush=True)
if writes:sys.exit(0)
newslot=max(map(int,re.findall(r'^  - \{ id: (\d+),',head,re.M)))+1
definition=re.search(r'^  - \{ id: 360,.*?(?=\n  - |\n[^ ])',head,re.M|re.S)[0]
head=head.replace(definition,definition+'\n'+definition.replace('id: 360,','id: '+str(newslot)+',').replace('size: 8,','size: 4,'),1)
lines=b[21525]['lines'];idx=next(i for i,l in enumerate(lines) if 'STD killed $r5, %stack.360,' in l)
lines[idx:idx+1]=['    $r1 = LDD %stack.325, 0','    $r5 = SUB_rr killed $r5, killed $r1',f'    STW32 killed $w5, %stack.{newslot}, 0']
scratch=[]
for n in restores:
 lines=b[n]['lines'];idx=next(i for i,l in enumerate(lines) if '%stack.360,' in l);dest=int(re.search(r'\$r(\d+)',lines[idx])[1])
 live=set().union(*(b[q]['liveins'] for q in b[n]['successors']))
 for line in reversed(lines[idx+1:]):
  used,defs=v.register_effects(line);live=(live-defs)|used
 temp=next(r for r in range(10) if r not in live and r!=dest)
 lines[idx:idx+1]=[f'    $w{dest} = LDW32 %stack.{newslot}, 0',f'    $r{temp} = LDD %stack.325, 0',f'    $r{dest} = ADD_rr killed $r{dest}, killed $r{temp}']
 scratch.append((n,dest,temp))
docs[di]=head+'body:             |\n'+'\n'.join(x['label']+'\n'+'\n'.join(x['lines']) for x in b.values())+'\n'
source=tmp/'offset.mir';source.write_text('\n---\n'.join(docs))
with (raw/'offset.lower.log').open('w') as log:
 p=subprocess.run(['llc-18','-O1','-march=bpf','-mcpu=v4','-bpf-stack-size=4096','-verify-machineinstrs','-start-before=prologepilog','-stop-after=prologepilog',str(source),'-o',str(tmp/'offset.frame.mir')],stdout=log,stderr=subprocess.STDOUT,stdin=subprocess.DEVNULL)
result=dict(exit_status=p.returncode,scratch=scratch,frames=[] if p.returncode else list(map(int,re.findall(r'stackSize:\s*(\d+)',(tmp/'offset.frame.mir').read_text()))))
raw.joinpath('offset-result.json').write_text(json.dumps(result,indent=2));print(json.dumps(result),flush=True)
