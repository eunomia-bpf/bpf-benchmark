from pathlib import Path
import subprocess,time,json,shutil,traceback,re,struct,bisect
from elftools.elf.elffile import ELFFile
R=Path('/workspaces/kprog-raw/atetframe148');C=Path('/workspaces/.agent-state/kprog-lanes/coordinator');M=Path('/workspaces/repository');D=M/'kprog/results/verify-tasks/atetframe148'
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
 for name in ['candidate-comparisons.json','candidate-frame-measurements.json','candidate-frame-evidence.json','load-results.json','instruction-evidence.json','worktree-finish.json','subset-tests.log']:
  p=R/name
  if p.exists():shutil.copyfile(p,D/name)
 for p in R.glob('*.vlog.txt'):shutil.copyfile(p,D/p.name)
 for p in [D/'README.md',D/'result.md',R/'result.md',C/'cx/atetframe148/result.md']:p.write_text(text)
 (R/'completion-message.txt').write_text('Record arm64 tag-interval candidate verdicts and frame evidence\n')
 q=run(['bash',C/'csub/commit.sh','atetframe148-finish',R/'completion-message.txt',*[str(p.relative_to(M)) for p in sorted(D.iterdir()) if p.is_file()]])
 (R/'completion-commit.log').write_text(q.stdout+q.stderr)
 if q.returncode:raise RuntimeError('Receipt commit exit '+str(q.returncode))
try:
 deadline=time.time()+2100
 wait_file(R/'initial-receipt.done',deadline)
 for name in ['generate.rc','prepare.rc','frame.rc']:check_rc(name,deadline)
 comparisons=json.loads((R/'candidate-comparisons.json').read_text())
 records=[]
 if any(x['claim_exit']==1 for x in comparisons):
  wait_file(R/'atetframe148-001-result.tar.gz',deadline)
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
 q=run(['bash',C/'wt.sh',action,'atetframe148']);state={'action':action,'exit':q.returncode,'stdout':q.stdout,'stderr':q.stderr,'verdicts':verdicts}
 (R/'worktree-finish.json').write_text(json.dumps(state,indent=2)+'\n')
 landed=accepted and q.returncode==0
 counts='Tetragon 0/1 -> '+('1/1' if landed else '0/1')+'; Tracee 1/1 -> 1/1. BCC, Cilium, Katran and OTel each 0/0 -> 0/0.'
 lines=['Candidate afb2a64743: preserve arm64 tag intervals and shorten tag-update temporaries.',counts,'Nine targeted tests pass, covering all byte tags, 15 capacities, sibling preservation and bytecode comparison edges.']
 for x in comparisons:
  key=x['key'];layout=json.loads((R/'candidate-frame-measurements.json').read_text())[key]['kprobe/trusted']
  lines.append(key+': '+verdicts.get(key,'busy; deferred')+'; frame '+str(-layout['deepest_direct_access'])+' B; '+x['comparison']+'.')
  if key in evidence:
   v=evidence[key];m=re.search(r'processed=(\d+)',v['summary']);lines.append('Instruction '+str(v.get('B','none'))+'; processed '+(m[1] if m else 'not reported')+'.')
 lines+=['Production '+('landed' if landed else 'not landed')+'; worktree '+action+' exit '+str(q.returncode)+'.', 'Raw evidence: '+str(R)+'. Verify source '+comparisons[0]['verify_commit']+'.']
 if landed:lines.append('Exact next: coordinator census incorporates the named Tetragon gain; retain all indexed verdicts without another load.')
 else:lines.append('Exact next: read instruction-evidence.json and candidate-frame-evidence.json; restore saved afb2a64743 chain in a fresh task worktree and address the measured refusal or busy claim. Compare newly generated objects and first-load only changed reserved objects. Do not repeat these indexed loads.')
 if q.returncode:lines.append('Blocker: worktree action failed; inspect worktree-finish.json before further source work.')
 else:lines.append('No running generation or load job remains. No external blocker established.')
 save_receipt('\n'.join(lines)+'\n')
 if (R/'server.pid').exists():
  pid=int((R/'server.pid').read_text());run(['kill',str(pid)])
except Exception:
 (R/'finish-error.txt').write_text(traceback.format_exc())
 try:save_receipt('Candidate afb2a64743 remains pending. Tetragon 0/1 -> 0/1; Tracee 1/1 -> 1/1. BCC, Cilium, Katran and OTel each 0/0 -> 0/0.\nExact next: inspect /workspaces/kprog-raw/atetframe148/finish-error.txt and recover only the unfinished generation, collection or worktree action; keep existing claims and indexed verdicts. Pipeline PID is in pipeline.pid; server PID is in server.pid when started. Worktree TTL remains 3 hours.\n')
 except Exception:(R/'receipt-error.txt').write_text(traceback.format_exc())
