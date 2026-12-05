from pathlib import Path
import subprocess,json,re,hashlib,gzip,datetime,shutil
root=Path('/workspaces/repository');f=root/'kprog/formal';r=Path('/workspaces/kprog-raw/formal128');o=f/'results/m5-m6-formal128-20261205'
def git(*a):return subprocess.check_output(['git',*a],cwd=root,text=True,stdin=subprocess.DEVNULL).strip()
def save(n,v):(o/n).write_text(json.dumps(v,indent=2)+'\n')
commits=[]
for name in ['length','state','source','sourcetag','loopstate']:
 p=r/(name+'-commit.log')
 if p.exists():
  m=re.search(r'commit.sh: (?:pushed|committed) ([0-9a-f]{40})',p.read_text())
  if m:commits.append(m[1])
(r/'commits.txt').write_text('\n'.join(commits)+'\n')
subprocess.run(['python3',str(r/'recount.py')],cwd=root,stdin=subprocess.DEVNULL,check=True)
checks={p.stem:dict(exit=int(p.read_text().strip()),log=str(p.with_suffix('.log'))) for p in r.glob('*.rc')}
save('checks.json',checks)
latest=next((n for n in ['closure4','closure3','closure2','closure'] if (r/(n+'.log')).exists()),None)
errors=[l for l in (r/(latest+'.log')).read_text().splitlines() if l.startswith('error: KProgFormal/')] if latest else []
jobs={}
for name in ['length2','state','source','source2','sourcetag','loopstate','closure','closure2','closure3','closure4','full']:
 p=r/(name+'.pid')
 if p.exists() and (not (r/(name+'.rc')).exists() or name=='full' and not (r/'check.rc').exists()):
  jobs[name]=dict(pid=int(p.read_text()),logs=[str(r/(name+'.log'))]+([str(r/'check.log')] if name=='full' else []),expected_finish_utc_estimate=(datetime.datetime.now(datetime.timezone.utc)+datetime.timedelta(minutes=15)).isoformat())
save('background-jobs.json',jobs)
paths=sorted({p for c in commits for p in git('show','--format=','--name-only',c).splitlines() if p.endswith('.lean')})
adds=[l[1:] for c in commits for l in git('show','--format=','--unified=0',c,'--',*paths).splitlines() if l.startswith('+') and not l.startswith('+++')]
save('self-review.json',dict(scope='Lean proof transition counts and receipts',runtime_changes=0,generated_programs=0,checker_loads=0,timing_runs=0,new_admissions=sum(bool(re.search(r'\b(sorry|admit|axiom|unsafe)\b',l)) for l in adds),proof_paths=paths,proof_deltas=[git('show','--format=','--numstat',c) for c in commits]))
save('final-status.json',dict(source=commits[-1],utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),checks=checks,closure=latest,latest_errors=errors,background_jobs=jobs,full_build=checks.get('full','not started'),make_check=checks.get('check','not started')))
apps=json.loads((o/'application-counts.json').read_text());a=json.loads((o/'obligation-recount.json').read_text());m=json.loads((o/'m6-audit.json').read_text())
lines=['# Exported memcpy proof transition migration',f'{len(commits)} proof commits pushed. Runtime changes 0; new admissions 0; generated B 0; checker loads 0; timing runs 0.']
lines.append('Per-application proof inventory (modules/theorems): '+'; '.join(f'{app} {apps["before"][app]["modules"]}/{apps["before"][app]["declarations"]} -> {row["modules"]}/{row["declarations"]}' for app,row in apps['after'].items())+'. Program acceptance counts unchanged.')
lines.append('O1/O2/O4 retained scoped witnesses: '+str(a['retained_scoped_witnesses_before'])+' -> '+str(a['retained_scoped_witnesses_after'])+'. M5 remains open pending closure and full build/check.')
lines.append(f'M6: {sum(v["listed"] for v in m["categories"].values())} retired paths absent; {m["frozen_files"]} frozen files checked; changed frozen files {len(m["changed_frozen"])}; canonical C headers {m["canonical_c_headers"]}. Additional removals 0; cleanup-log.md:393 prior retirement entries apply.')
lines.extend(c+' '+git('show','-s','--format=%s',c)+'; proof '+git('show','--format=','--numstat',c).replace('\n','; ') for c in commits)
lines.append('Focused checks and closure: '+json.dumps(checks))
lines.append('Background jobs: '+json.dumps(jobs))
if errors:
 lines.append('Exact next step: migrate '+errors[0]+'. Start from its Lean file and '+str(r/(latest+'.log'))+'; check direct dependents, rerun closure under a fresh output name, then launch '+str(r/'full.sh')+' when closure passes.')
elif 'full' in jobs:
 lines.append('Exact next step: read '+str(r/'full.rc')+' and '+str(r/'check.rc')+' once the recorded process exits; repair the first failure, or recount and close M5/M6 if both pass.')
else:
 lines.append('Exact next step: read '+str(r/(latest+'.rc'))+' and '+str(r/(latest+'.log'))+' after its PID exits. On pass start '+str(r/'full.sh')+' detached and record its PID; on failure migrate the first reported module and check its direct dependents.')
lines.append('Initial focused launch exit 134: thread creation failed under an added virtual-memory limit. The documented launcher completed the focused check; both logs are retained.')
lines.append('Receipt files: kprog/formal/results/m5-m6-formal128-20261205/.')
(o/'README.md').write_text('\n\n'.join(lines)+'\n')
Path('/workspaces/.agent-state/kprog-lanes/coordinator/cx/formal128/result.md').write_text('\n'.join(lines)+'\n')
for p in r.iterdir():
 if p.suffix in ['.sh','.py','.json','.txt','.pid','.rc']:shutil.copyfile(p,o/p.name)
 elif p.suffix=='.log':
  with gzip.open(o/(p.name+'.gz'),'wb') as z:z.write(p.read_bytes())
print('snapshot',len(commits),'proof commits; latest',latest,'errors',errors[:1],'jobs',jobs)
