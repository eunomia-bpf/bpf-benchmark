from pathlib import Path
import json,subprocess,time,traceback,re,hashlib,sys
R=Path('/workspaces/kprog-raw/atetframe196');M=Path('/workspaces/repository');C=Path('/workspaces/.agent-state/kprog-lanes/coordinator');W=Path('/var/tmp/kprog-worktrees/kprog-atetframe196');D=M/'kprog/results/verify-tasks/atetframe196';candidate=(R/'candidate-commit.txt').read_text().strip();KEY='arm64_qemu_corpus_19700101_000003_665543-post-JJoagQ'
def run(args):return subprocess.run(list(map(str,args)),stdin=subprocess.DEVNULL,capture_output=True,text=True)
try:
 while not (R/'initial-receipt.done').exists():time.sleep(1)
 deadline=time.time()+1750
 while time.time()<deadline:
  state=json.loads((R/'pipeline-state.json').read_text())
  if state['state'] in ('complete','error'):break
  time.sleep(5)
 else:raise RuntimeError('pipeline deadline; preserve jobs and candidate; recover only unfinished step')
 if (R/'layout.json').exists():
  layout=json.loads((R/'layout.json').read_text())
  b=R/'candidate-gen'/KEY/'trusted_arm64.bpf.o'
  if b.exists() and layout['frame_bytes']>512:
   sys.path.insert(0,str(R));from map_btf import source_line
   assembly=run(['llvm-objdump-18','-d',b]);assert assembly.returncode==0
   anchors=json.loads((R/'generated-line-map.json').read_text())['anchors'] if (R/'generated-line-map.json').exists() else {}
   deepest=[]
   for text in assembly.stdout.splitlines():
    offset=re.search(r'r10 - (0x[0-9a-f]+)',text);instruction=re.match(r'\s*(\d+):',text)
    if offset and instruction and int(offset[1],16)>=layout['frame_bytes']-16:
     index=int(instruction[1]);line=source_line(b,index);entry=dict(instruction=index,offset=int(offset[1],16),operation=text.strip(),source=line)
     if line:
      preceding=[int(n) for n in anchors if int(n)<=line['line']]
      if preceding:entry['native_pc']='0x'+anchors[str(max(preceding))]
     deepest.append(entry)
     if len(deepest)>=24:break
   (R/'deep-stack-evidence.json').write_text(json.dumps(dict(source_commit=candidate,layout=layout,instructions=deepest),indent=2)+'\n')
 records=json.loads((R/'load-results.json').read_text()) if (R/'load-results.json').exists() else []
 retained=None
 if not records and state.get('verdict')=='retained':
  for name in ('lookup.json','claim.json'):
   if (R/name).exists():
    value=json.loads((R/name).read_text())
    if value.get('verdict') in ('accepted','refused'):retained=value;break
 accepted=any(x['status']=='accepted' for x in records) or bool(retained and retained['verdict']=='accepted')
 if records or retained:
  record=records[0] if records else dict(key=KEY,B=str(R/'candidate-gen'/KEY/'trusted_arm64.bpf.o'),log=retained['log'],status=retained['verdict'],source_commit=candidate,verify_commit=run(['git','-C',W,'log','-1','--format=%H','HEAD','--','kprog/verify']).stdout.strip())
  b=Path(record['B']);vlog=run(['python3',C/'tools/vlog.py',record['log']]);assert vlog.returncode==0,vlog.stderr
  (R/'vlog.txt').write_text(vlog.stdout)
  evidence=dict(request=KEY,source_commit=candidate,verify_commit=record['verify_commit'],verdict=record['status'],B_sha256=hashlib.sha256(b.read_bytes()).hexdigest(),log=record['log'],vlog=vlog.stdout.strip(),frame=json.loads((R/'layout.json').read_text()),additional_loads=0 if retained else 1)
  if retained:evidence['retained_index_record']=retained
  match=re.search(r'\tB(\d+)\t',vlog.stdout)
  if match:
   instruction=int(match[1]);evidence['instruction']=instruction;sys.path.insert(0,str(R));from map_btf import source_line
   line=source_line(b,instruction);evidence['BTF_source_at_or_before']=line
   if line and (R/'generated-line-map.json').exists():
    anchors=json.loads((R/'generated-line-map.json').read_text())['anchors'];prior=[int(n) for n in anchors if int(n)<=line['line']]
    if prior:evidence['native_pc_at_source_line']='0x'+anchors[str(max(prior))]
   asm=run(['llvm-objdump-18','-d',b]);assert asm.returncode==0
   evidence['B_instructions']=[l.strip() for l in asm.stdout.splitlines() if (m:=re.match(r'\s*(\d+):',l)) and abs(int(m[1])-instruction)<=8]
   if 'native_pc_at_source_line' in evidence:
    pc=int(evidence['native_pc_at_source_line'],16);native=run(['aarch64-linux-gnu-objdump','-dr',b.with_name('trusted_arm64.proof.o')]);assert native.returncode==0
    evidence['P_instructions']=[l.strip() for l in native.stdout.splitlines() if (m:=re.match(r'\s*([0-9a-f]+):',l)) and abs(int(m[1],16)-pc)<=32]
  (R/'candidate-instruction-evidence.json').write_text(json.dumps(evidence,indent=2)+'\n')
 reserved=(R/'claim.rc').exists() and (R/'claim.rc').read_text().strip()=='1'
 action=('land' if accepted else ('preserve' if reserved and not records and not retained else 'drop'))
 if action=='preserve':finish=subprocess.CompletedProcess([],0,'Candidate and reservation preserved; recover only unfinished load step.\n','')
 else:finish=run(['bash',C/'wt.sh',action,'atetframe196'])
 (R/'worktree-finish.log').write_text(finish.stdout+finish.stderr)
 if state['state']=='error':(R/'candidate-instruction-evidence.json').write_text(json.dumps(dict(source_commit=candidate,pipeline=state,layout=json.loads((R/'layout.json').read_text()) if (R/'layout.json').exists() else None,claim_reserved=reserved),indent=2)+'\n')
 final=dict(action=action,exit_code=finish.returncode,pipeline=state,accepted=accepted,source_candidate=candidate,finished_utc=time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()))
 if accepted and finish.returncode==0:
  match=re.search(r'landed ([0-9a-f]+)',finish.stdout);final['landed_commit']=match[1] if match else None
 (R/'worktree-finish.json').write_text(json.dumps(final,indent=2)+'\n');D.mkdir(parents=True,exist_ok=True)
 files=[]
 for name in ['worktree-finish.json','deep-stack-evidence.json','pipeline.error','layout.json','comparison.txt','comparison-evidence.json','load-results.json','vlog.txt','lookup.json','claim.json','claim.rc','atetframe196-001-identity.json','pipeline-state.json','candidate-instruction-evidence.json','generated-line-map.json','instruction-evidence.json','prior-instruction-evidence.json','deep-stack-summary.json','selector-evidence.json','focused-results.json','state-class-evidence.json','state-class-summary.json','diagnostic-scope.json','histogram.json','diagnostic-mapping.json']:
  p=R/name
  if p.exists():(D/name).write_bytes(p.read_bytes());files.append(str((D/name).relative_to(M)))
 after='1/1' if accepted and finish.returncode==0 else '0/1'
 nextstep=('Generate the other fourteen named Tetragon requests lacking retained acceptance at the landed source; compare each B with bsame.py and load only changed, newly reserved B once in a 16 GiB guest. Coordinator census owns application totals.' if after=='1/1' else 'Read candidate-instruction-evidence.json and continue from the newly measured instruction. Keep all retained verdicts and do not repeat a load. Restore source candidate '+candidate+' only for a new source-preserving change at the measured instruction; preserve binary-sized release tails, static release-group expansion and frame-address transport; inspect the newly measured instruction.')
 if accepted and finish.returncode!=0:nextstep='Resolve the recorded landing failure in worktree-finish.log and land accepted candidate '+candidate+' with wt.sh land atetframe196; retain its existing verdict without reloading. Then generate only the other fourteen named Tetragon requests lacking retained acceptance.'
 if state['state']=='error':nextstep='Read pipeline.error and candidate-instruction-evidence.json; recover only the unfinished step. '+('Keep the reservation with this task and finish its first load outside the generation memory limit.' if reserved else 'The source candidate was saved and dropped; read deep-stack-evidence.json for the largest emitted offsets and native PCs; change storage lifetime at those sites before generating a new B. Retain the static release-group semantics and restored-base interval transport.')
 if state.get('verdict')=='busy':nextstep='Read claim.json and the owner task result; the busy claim stays with its owner. Do not load this B.'
 detail=(R/'vlog.txt').read_text().strip() if (R/'vlog.txt').exists() else json.dumps(state)
 finaltext=f'\nCompletion: {detail}. Worktree {action} exit {finish.returncode}; source {candidate}. Named Tetragon 0/1 -> {after}; BCC, Cilium, Katran, OTel and Tracee each 0/0 -> 0/0. Exact next step: {nextstep}\n'
 for p in [D/'README.md',D/'result.md',R/'result.md',C/'cx/atetframe196/result.md',C/'cxc/atetframe196/result.md']:
  with p.open('a') as f:f.write(finaltext)
 files+=['kprog/results/verify-tasks/atetframe196/README.md','kprog/results/verify-tasks/atetframe196/result.md']
 (R/'final-receipt-message.txt').write_text('Record arm64 binary release-tail verdict and instruction evidence\n')
 result=run([C/'csub/commit.sh','atetframe196-final',R/'final-receipt-message.txt',*files]);(R/'final-receipt-commit.log').write_text(result.stdout+result.stderr);assert result.returncode==0,result.stderr
 (R/'finalizer.done').write_text('complete\n')
except BaseException:
 (R/'finalizer-error.log').write_text(traceback.format_exc());raise
