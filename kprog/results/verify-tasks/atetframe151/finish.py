from pathlib import Path
import subprocess,time,json,shutil,traceback,re,struct,bisect
from elftools.elf.elffile import ELFFile
R=Path('/workspaces/kprog-raw/atetframe151');C=Path('/workspaces/.agent-state/kprog-lanes/coordinator');M=Path('/workspaces/repository');D=M/'kprog/results/verify-tasks/atetframe151'
def run(args):return subprocess.run(list(map(str,args)),stdin=subprocess.DEVNULL,capture_output=True,text=True)
def wait_file(p,deadline):
 while not p.exists():
  if time.time()>deadline:raise RuntimeError('Output pending at deadline: '+str(p))
  time.sleep(5)
def check_rc(name,deadline):
 p=R/name;wait_file(p,deadline)
 if p.read_text().strip()!='0':raise RuntimeError(name+' exit '+p.read_text().strip())
def save_receipt(text):
 D.mkdir(parents=True,exist_ok=True)
 for name in ['candidate-comparisons.json','candidate-frame-measurements.json','candidate-frame-evidence.json','load-results.json','instruction-evidence.json','worktree-finish.json','subset-tests.log','prior-scalar-spill-evidence.json','prior-source-tests.json','prior-source-tests.log','candidate-commits.txt','failure-summary.json']:
  p=R/name
  if p.exists():shutil.copyfile(p,D/name)
 for p in R.glob('*.vlog.txt'):shutil.copyfile(p,D/p.name)
 for p in [D/'README.md',D/'result.md',R/'result.md',C/'cx/atetframe151/result.md']:p.write_text(text)
 (R/'completion-message.txt').write_text('Record arm64 scalar-dependency candidate verdicts and frame evidence\n')
 q=run(['bash',C/'csub/commit.sh','atetframe151-finish',R/'completion-message.txt',*[str(p.relative_to(M)) for p in sorted(D.iterdir()) if p.is_file()]])
 (R/'completion-commit.log').write_text(q.stdout+q.stderr)
 if q.returncode:raise RuntimeError('Receipt commit exit '+str(q.returncode))
try:
 deadline=time.time()+2100
 wait_file(R/'initial-receipt.done',deadline)
 for name in ['generate.rc','prepare.rc','frame.rc']:check_rc(name,deadline)
 comparisons=json.loads((R/'candidate-comparisons.json').read_text())
 records=[]
 if any(x['claim_exit']==1 for x in comparisons):
  wait_file(R/'atetframe151-001-result.tar.gz',deadline)
  q=run(['python3',R/'collect.py']);(R/'collect.log').write_text(q.stdout+q.stderr)
  if q.returncode:raise RuntimeError('Collection exit '+str(q.returncode))
  records=json.loads((R/'load-results.json').read_text())
 verdicts={x['key']:x['status'] for x in records}
 for x in comparisons:
  if x['claim_exit']==0:verdicts[x['key']]=x['retained']['verdict']
 evidence={}
 for x in records:
  summary=(R/(Path(x['context']).stem+'.vlog.txt')).read_text();m=re.search(r'\tB(\d+)\t',summary)
  item={'verdict':x['status'],'summary':summary.strip()}
  if m:
   n=int(m[1]);item['B']=n
   with Path(x['B']).open('rb') as f:
    e=ELFFile(f);b=e.get_section_by_name('.BTF').data();h=struct.unpack_from('<HBBIIIII',b);strings=b[h[3]+h[6]:h[3]+h[6]+h[7]]
    def st(i):return strings[i:strings.index(b'\0',i)].decode(errors='replace')
    data=e.get_section_by_name('.BTF.ext').data();h=struct.unpack_from('<HBBIIIIIII',data);p=h[3]+h[6];end=p+h[7];size=struct.unpack_from('<I',data,p)[0];p+=4
    while p<end:
     name,num=struct.unpack_from('<II',data,p);p+=8;rows=[]
     for _ in range(num):
      off,file,line,col=struct.unpack_from('<IIII',data,p);p+=size;rows.append({'B':off//8,'file':st(file),'text':st(line),'line':col>>10})
     if st(name)=='kprobe/trusted' and rows:
      idx=bisect.bisect_right([v['B'] for v in rows],n)-1
      if idx>=0:item['source']=rows[idx]
  evidence[x['key']]=item
 (R/'instruction-evidence.json').write_text(json.dumps(evidence,indent=2)+'\n')
 accepted=len(verdicts)==2 and all(v=='accepted' for v in verdicts.values())
 action='land' if accepted else 'drop'
 q=run(['bash',C/'wt.sh',action,'atetframe151']);state={'action':action,'exit':q.returncode,'stdout':q.stdout,'stderr':q.stderr,'verdicts':verdicts}
 (R/'worktree-finish.json').write_text(json.dumps(state,indent=2)+'\n')
 landed=accepted and q.returncode==0
 counts='Tetragon 0/1 -> '+('1/1' if landed else '0/1')+'; Tracee 1/1 -> 1/1. BCC, Cilium, Katran and OTel each 0/0 -> 0/0.'
 lines=['Candidate 07d32c8bfc: retain scalar intervals at refusal predicates and pointer additions.',counts,'Sixteen targeted tests pass, covering scalar control/address dependencies, independent scalar storage, all byte tags, sibling preservation, reaching stores and half-word storage.']
 for x in comparisons:
  key=x['key'];layout=json.loads((R/'candidate-frame-measurements.json').read_text())[key]['kprobe/trusted']
  lines.append(key+': '+verdicts.get(key,'busy; deferred')+'; frame '+str(-layout['deepest_direct_access'])+' B; '+x['comparison']+'.')
  if key in evidence:
   v=evidence[key];m=re.search(r'processed=(\d+)',v['summary']);lines.append('Instruction '+str(v.get('B','none'))+'; processed '+(m[1] if m else 'not reported')+'.')
 lines+=['Production '+('landed' if landed else 'not landed')+'; worktree '+action+' exit '+str(q.returncode)+'.', 'Raw evidence: '+str(R)+'. Verify source '+comparisons[0]['verify_commit']+'.']
 if landed:lines.append('Exact next: coordinator census incorporates the named Tetragon gain; retain all indexed verdicts without another load.')
 else:lines.append('Exact next: read instruction-evidence.json and candidate-frame-evidence.json; restore saved 07d32c8bfc chain in a fresh task worktree and address the measured refusal or busy claim. Compare newly generated objects and first-load only changed reserved objects. Do not repeat these indexed loads.')
 if q.returncode:lines.append('Blocker: worktree action failed; inspect worktree-finish.json before further source work.')
 else:lines.append('No running generation or load job remains. No external blocker established.')
 save_receipt('\n'.join(lines)+'\n')
 if (R/'server.pid').exists():
  pid=int((R/'server.pid').read_text());run(['kill',str(pid)])
except Exception:
 error=traceback.format_exc();(R/'finish-error.txt').write_text(error)
 failure={'error':error,'generation':{}}
 for p in (R/'gen').glob('*/gen.json'):
  item=json.loads(p.read_text());failure['generation'][p.parent.name]={k:item.get(k) for k in ('status','error','error_head','source_commit')}
 q=run(['bash',C/'wt.sh','drop','atetframe151'])
 failure['worktree']={'exit':q.returncode,'stdout':q.stdout,'stderr':q.stderr}
 (R/'failure-summary.json').write_text(json.dumps(failure,indent=2)+'\n')
 try:save_receipt('Candidate 07d32c8bfc retains scalar dependencies at existing refusal predicates and pointer additions. Sixteen targeted tests pass.\nTetragon 0/1 -> 0/1; Tracee 1/1 -> 1/1. BCC, Cilium, Katran and OTel each 0/0 -> 0/0.\nProduction not landed. Completion stopped at: '+error.strip().splitlines()[-1]+'. Worktree drop exit '+str(q.returncode)+'.\nMeasured earlier cause: externalized scalar reads at Tetragon B37478 precede refusal B37522; Tracee B2519 precedes interval refusal B2530. Prior indexed verdicts remain retained.\nExact next: read failure-summary.json, candidate-frame-measurements.json when present, and generation.log. Restore the saved 07d32c8bfc chain in a fresh task worktree, rematerialize the measured scalar dependencies if the frame exceeds 512 B, then regenerate only the named candidate requests. Compare objects and first-load only changed reserved objects. Recover any existing reserved loads with the same claims; do not repeat indexed loads.\nRaw evidence: /workspaces/kprog-raw/atetframe151.\n')
 except Exception:(R/'receipt-error.txt').write_text(traceback.format_exc())
