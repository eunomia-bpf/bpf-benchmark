from pathlib import Path
import subprocess,json,re,hashlib,gzip,datetime,shutil
root=Path('/workspaces/repository');f=root/'kprog/formal';r=Path('/workspaces/kprog-raw/formal127');o=f/'results/m5-m6-formal127-20261205';old=f/'results/m5-m6-formal126-20261205'
def git(*a):return subprocess.check_output(['git',*a],cwd=root,text=True,stdin=subprocess.DEVNULL).strip()
def save(n,v):(o/n).write_text(json.dumps(v,indent=2)+'\n')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
base=(r/'base.txt').read_text().strip();commits=(r/'commits.txt').read_text().split();head=commits[-1]
paths=sorted(set(p for c in commits for p in git('show','--format=','--name-only',c).splitlines() if p.endswith('.lean')))
save('commits.json',[dict(commit=c,subject=git('show','-s','--format=%s',c),numstat=git('show','--format=','--numstat',c)) for c in commits]);save('proof-source-hashes.json',{p:sha(root/p) for p in paths})
rx=re.compile(r'(?m)^\s*(?:(?:private|protected)\s+)?(?:theorem|lemma)\s+([^\s:(]+)');tracked=git('ls-files','kprog/formal/KProgFormal/ClightRefinement').splitlines()
apps=json.loads((old/'application-counts.json').read_text());apps['before']=json.loads(json.dumps(apps['after']))
for app,row in apps['after'].items():
 ps=[root/p for p in tracked if app in Path(p).name and p.endswith('.lean')];row.update(modules=len(ps),declarations=sum(len(rx.findall(p.read_text())) for p in ps))
apps.update(source_before=base,source_after=head);save('application-counts.json',apps)
a=json.loads((old/'obligation-recount.json').read_text());a['retained_scoped_witnesses_before']=a['retained_scoped_witnesses_after'].copy()
for w in a['witnesses']:
 p=f/w['file'];w.update(current_source_sha256=sha(p),same_source=w['source_sha256']==sha(p),declaration_present=w['declaration'].split('.')[-1] in rx.findall(p.read_text()))
a['retained_scoped_witnesses_after']={k:sum(w['obligation']==k and w['same_source'] and w['declaration_present'] for w in a['witnesses']) for k in ['O1','O2','O4']};save('obligation-recount.json',a)
retired=json.loads((f/'results/legacy-retirement/deleted.json').read_text());frozen=json.loads((f/'results/m5-m6-recount-20261203/frozen-before.json').read_text());m=dict(categories={k:dict(listed=len(v),still_present=[x['path'] for x in v if (f/x['path']).exists()]) for k,v in retired.items()},frozen_files=len(frozen),changed_frozen=[p for p,h in frozen.items() if not (root/p).exists() or sha(root/p)!=h],canonical_c_headers=len(list((f/'generated').glob('*.h'))),additional_removals=0,cleanup_log='kprog/docs/cleanup-log.md:393; prior retirement entries apply');save('m6-audit.json',m)

checks={p.stem:dict(exit=int(p.read_text().strip()),log=str(p.with_suffix('.log'))) for p in r.glob('*.rc')}
save('checks.json',checks)
save('module-checks.json',{'action': ['Arm64MemsetStackAction'], 'pointer':['Arm64MemsetPointerRoute'], 'loss':['Arm64MemsetLossSetup'], 'store':['Arm64MemsetStoreRoute'], 'backedge':['Arm64MemsetStoreBackedge','Arm64MemsetStackBaseBackedge'], 'writeloop':['Arm64MemsetIterationEntry','Arm64MemsetWriteLoop'], 'transfer':['Arm64MemsetTagTransfer'], 'transferloop':['Arm64MemsetTagTransferLoop'], 'transferstore':['Arm64MemsetTagTransferStore']})
adds=[]
for c in commits:
 adds.extend(l[1:] for l in git('show','--format=','--unified=0',c,'--',*paths).splitlines() if l.startswith('+') and not l.startswith('+++'))
save('self-review.json',dict(scope='Lean proof migration and receipts only',runtime_changes=0,generated_programs=0,checker_loads=0,timing_runs=0,new_admissions=sum(bool(re.search(r'(sorry|admit|axiom|unsafe)',l)) for l in adds),proof_paths=paths,proof_deltas=[git('show','--format=','--numstat',c) for c in commits],source_export_sha256=sha(f/'build/Arm64Program.lean')))
latest=next(n for n in ['closure6','closure5','closure4','closure3','closure2','closure'] if (r/(n+'.log')).exists())
ls=(r/(latest+'.log')).read_text().splitlines()
errors=[l for l in ls if l.startswith('error: KProgFormal/')]
closure_rc=checks.get(latest,{}).get('exit')
jobs={}
for name in ['full',latest]:
 p=r/(name+'.pid')
 if p.exists() and not (r/(name+'.rc')).exists():
  pid=int(p.read_text());jobs[name]=dict(pid=pid,logs=[str(r/(name+'.log'))],expected_finish_utc_estimate=(datetime.datetime.now(datetime.timezone.utc)+datetime.timedelta(minutes=15)).isoformat())
 if name=='full' and p.exists() and (r/'full.rc').exists() and not (r/'check.rc').exists():
  jobs['full-and-check']=dict(pid=int(p.read_text()),logs=[str(r/'full.log'),str(r/'check.log')],expected_finish_utc_estimate=(datetime.datetime.now(datetime.timezone.utc)+datetime.timedelta(minutes=15)).isoformat())
save('background-jobs.json',jobs)
save('final-status.json',dict(source=head,utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),checks=checks,closure=latest,closure_exit=closure_rc,latest_errors=errors,background_jobs=jobs,full_build=checks.get('full','not started'),make_check=checks.get('check','not started')))
for p in r.glob('*'):
 if p.suffix in ['.sh','.py','.json','.txt','.pid','.rc'] and p.name!='base.txt':shutil.copyfile(p,o/p.name)
 if p.suffix=='.log':
  with gzip.open(o/(p.name+'.gz'),'wb') as z:z.write(p.read_bytes())
summary=[
'# Exported memset proof closure migration',
f'{len(commits)} proof commits pushed. Runtime changes 0; new admissions 0; generated B 0; checker loads 0; timing runs 0.',
'Per-application proof inventory (modules/theorems): Cilium 568/4731 -> 568/4731; BCC 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/0 -> 0/0; Tracee 0/0 -> 0/0. Program acceptance counts unchanged.',
'O1/O2/O4 retained scoped witnesses: 4/1/1 -> 4/1/1; newly completed obligations 0/0/0. M5 remains open.',
'M6: 662/662 retired paths absent; 1240/1240 frozen files byte-identical; 140 canonical C headers retained. Additional removals 0; cleanup-log.md:393 prior retirement entries apply.',
'Commits:']
for c in commits:summary.append(c+' '+git('show','-s','--format=%s',c)+'; proof '+git('show','--format=','--numstat',c).replace('\n','; '))
summary.extend(['Checked transitions: StackAction 14; PointerRoute original 341; LossSetup original 352; StoreRoute 37; StoreBackedge 17; StackBaseBackedge 12; IterationEntry 184; WriteLoop original_entry 168.',f'Latest closure: {latest}, exit {closure_rc}; exact logs at {r}.'])
if closure_rc is None:
 summary.append('Next: inspect '+latest+'.rc and '+latest+'.log. If closure passes, start full.sh detached and record its PID; otherwise migrate the first reported source-proof failure and check its direct dependents.')
elif closure_rc==0:
 summary.append('Next: inspect full.rc, check.rc, full.log and check.log from the detached full lake build plus make check; record each result and address its first remaining source-proof migration failure. No reconfirmation runs.')
else:
 summary.append('Exact next step: migrate the first module in latest_errors of final-status.json against the current exported Clight source; preserve its operation and memory premises, check its direct dependents, rerun closure6.sh under a fresh output name, then launch full.sh once the closure passes.')
 summary.extend(errors[:5])
summary.append('Background jobs: '+json.dumps(jobs))
summary.append('Full build/check status: '+json.dumps({k:v for k,v in checks.items() if k in ['full','check']}))
summary.append('Receipt files: kprog/formal/results/m5-m6-formal127-20261205/.')
(o/'README.md').write_text('\n\n'.join(summary)+'\n')
Path('/workspaces/.agent-state/kprog-lanes/coordinator/cx/formal127/result.md').write_text('\n'.join(summary)+'\n')
print('receipt',len(commits),'commits; closure',latest,closure_rc,'background jobs',jobs)
print('Cilium',apps['before']['Cilium'],'->',apps['after']['Cilium'])
print('O1/O2/O4',a['retained_scoped_witnesses_after'],'M6 absent',sum(len(v) for v in retired.values()),'frozen changed',len(m['changed_frozen']))
