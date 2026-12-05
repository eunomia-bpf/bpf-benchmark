import sys,json,re,subprocess
from pathlib import Path
raw=Path('/workspaces/kprog-raw/copyhelper58');scratch=Path('/var/tmp/kprog-tmp/copyhelper58');base=Path('/workspaces/repository/kprog/results/verify-tasks/copyhelper/round57/requests.json');records=[]
for row in json.loads(base.read_text()):
 arch='arm64' if row['request'].startswith('arm64') else 'x86';name='trusted_'+arch+'.bpf';out=raw/('gen-'+arch)/row['request'];g=scratch/arch/row['request']/'generated';obj=out/(name+'.o')
 if not obj.exists():continue
 packed=g/(name+'.packed.mir')
 if not packed.exists():packed=g/(name+'.ordered.mir')
 if not packed.exists():continue
 frame=g/'evidence.frame.mir';rebuild=g/'evidence.o';logs=[]
 for mode,target in [('frame',frame),('object',rebuild)]:
  c=['llc-18','-O2' if arch=='arm64' else '-O1','-march=bpf','-mcpu=v4','-bpf-stack-size=4096','-start-before=prologepilog']
  c+=['-stop-after=prologepilog'] if mode=='frame' else ['-filetype=obj']
  c+=[str(packed),'-o',str(target)];p=subprocess.run(c,capture_output=True,text=True,stdin=subprocess.DEVNULL);(raw/(row['request']+'-'+mode+'.log')).write_text(p.stdout+p.stderr);logs.append(p.returncode)
 p=subprocess.run(['python3','/workspaces/.agent-state/kprog-lanes/coordinator/tools/bsame.py',str(obj),str(rebuild)],capture_output=True,text=True,stdin=subprocess.DEVNULL) if not any(logs) else None
 old=row.get('candidate_B',row['retained_B']);q=subprocess.run(['python3','/workspaces/.agent-state/kprog-lanes/coordinator/tools/bsame.py',old,str(obj)],capture_output=True,text=True,stdin=subprocess.DEVNULL)
 rec=dict(request=row['request'],B=str(obj),input_MIR=str(packed),rc=logs,reconstruction_comparison=p.stdout.strip() if p else None,old_B=old,old_comparison=q.stdout.strip(),functions=[])
 if not any(logs):
  ins=[d for d in packed.read_text().split('\n---\n') if 'body:             |' in d]
  outs=[d for d in frame.read_text().split('\n---\n') if 'body:             |' in d]
  for before,after in zip(ins,outs):
   h,before_body=before.split('body:             |',1);head,body=after.split('body:             |',1)
   inputs=list(map(int,re.findall(r'^  - \{ id: (\d+),',h,re.M)));decl=list(re.finditer(r'^  - \{ id: (\d+),[^\n]*offset: (-?\d+), size: (\d+)',head,re.M));mapping=dict(zip((int(m[1]) for m in decl),inputs))
   f=dict(name=re.search(r'^name: +(.*)',after,re.M)[1],frame=int(re.search(r'^  stackSize: +(\d+)',after,re.M)[1]),peak=[])
   for m in decl:
    slot,offset,size=map(int,m.groups())
    if offset>-480:continue
    original=mapping.get(slot);events=[];block=None
    for i,line in enumerate(before_body.splitlines()):
     bm=re.match(r'  bb\.(\d+)',line)
     if bm:block=int(bm[1])
     if re.search(r'%stack\.'+str(original)+r'\b',line):events.append(dict(line=i+1,block=block,instruction=line.strip()))
    f['peak'].append(dict(final_slot=slot,input_slot=original,offset=offset,size=size,accesses=events))
   rec['functions'].append(f)
 records.append(rec);print(row['request'].split('post-')[-1],rec['old_comparison'],'reconstruction',rec['reconstruction_comparison'],[(f['frame'],[(p['input_slot'],p['offset'],len(p['accesses'])) for p in f['peak']]) for f in rec['functions']],flush=True)
(raw/'frame-evidence.json').write_text(json.dumps(records,indent=2)+'\n')
