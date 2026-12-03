from pathlib import Path
import subprocess,re,json,hashlib
root=Path('/workspaces/repository');d=Path(__file__).resolve().parent
def git(*args):return subprocess.check_output(['git',*args],cwd=root,text=True).strip()
before=(d/'baseline.txt').read_text().strip();after=git('rev-parse','HEAD')
subjects={p.read_text().strip() for p in Path('/workspaces/.agent-state/kprog-lanes/coordinator/cx/formal68').glob('*-message.txt') if p.stem!='receipt-message'}
commits=[{'hash':h,'subject':s} for h,s in (line.split(' ',1) for line in git('log','--reverse','--format=%H %s',before+'..'+after).splitlines()) if s in subjects]
paths=sorted({p for c in commits for p in git('diff','--name-only',c['hash']+'^',c['hash']).splitlines() if p.endswith('.lean')})
attempts=[{'label':p.stem,**json.loads(p.read_text())} for p in sorted((d/'logs').glob('*.json')) if '-migration' not in p.stem and not p.stem.startswith('topo-events')]
attempts=[r for r in attempts if 'exit' in r]
compiled={}
for p in paths:
 sha=hashlib.sha256((root/p).read_bytes()).hexdigest()
 matches=[r for r in attempts if r['exit']==0 and not r.get('memory_cutoff') and any(src.removeprefix(str(root/'kprog/formal')+'/')==p.removeprefix('kprog/formal/') and h==sha for src,h in r.get('source_hashes',{}).items())]
 assert matches,('no matching successful receipt',p)
 compiled[p]={'source_sha256':sha,'successful_receipts':[r['label'] for r in matches]}
for c in commits:
 assert all(p.startswith('kprog/formal/') for p in git('diff','--name-only',c['hash']+'^',c['hash']).splitlines())
stats=[line.split('\t') for c in commits for line in git('diff','--numstat',c['hash']+'^',c['hash']).splitlines()]
delta={'added':sum(int(a) for a,b,p in stats),'removed':sum(int(b) for a,b,p in stats)}
trees={c:{p:h for h,p in (line.split(' ',1) for line in git('ls-tree','-r','--format=%(objectname) %(path)',c,'--','kprog/formal/KProgFormal/ClightRefinement').splitlines()) if p.endswith('.lean')} for c in [before,after]}
objects=sorted({h for t in trees.values() for p,h in t.items() if any(app.lower() in Path(p).stem.lower() for app in ['Cilium','BCC','Katran','OTel','Tetragon','Tracee'])})
process=subprocess.Popen(['git','cat-file','--batch'],cwd=root,stdin=subprocess.PIPE,stdout=subprocess.PIPE)
data=process.communicate((''.join(h+'\n' for h in objects)).encode())[0];blobs={};pos=0
for h in objects:
 end=data.index(b'\n',pos);size=int(data[pos:end].split()[-1]);pos=end+1;blobs[h]=data[pos:pos+size].decode();pos+=size+1
counts={}
for label,c in [('before',before),('after',after)]:
 counts[label]={}
 for app in ['Cilium','BCC','Katran','OTel','Tetragon','Tracee']:
  selected={p:h for p,h in trees[c].items() if app.lower() in Path(p).stem.lower()}
  counts[label][app]={'modules':len(selected),'declarations':sum(len(re.findall(r'^(?:(?:private|protected) )?(?:theorem|lemma)\s+',blobs[h],re.M)) for h in selected.values())}
(d/'counts.json').write_text(json.dumps({'before_commit':before,'after_commit':after,'scope':'Application-named ClightRefinement source modules and theorem/lemma declarations, including private declarations.',**counts},indent=2)+'\n')
scans=[];seen_scans=set()
for p in [d/name for name in ['scan-summary-first.json','scan-summary-second.json','scan-summary-third.json','scan-summary-fourth.json','scan-summary.json'] if (d/name).exists()]:
 payload=p.read_bytes();signature=hashlib.sha256(payload).hexdigest()
 if signature in seen_scans:continue
 seen_scans.add(signature)
 r=json.loads(payload);fails=[x for x in r['builds'] if x['rc']]
 scans.append({'file':p.name,'modules':r['total'],'build_attempts':len(r['builds']),'successful_build_attempts':sum(x['rc']==0 for x in r['builds']),'failed_modules':sorted({x['module'] for x in fails}),'failed_or_blocked':len(r['failed_or_blocked']),'reused':len(r['reused'])})
closures=[]
for r in attempts:
 if 'closure' in r['label'] or '1317' in r['label']:
  log=(d/'logs'/(r['label']+'.log')).read_text()
  closures.append({'label':r['label'],'exit':r['exit'],'forbidden_axioms':[a for a in ['sorryAx','Lean.ofReduceBool'] if a in log],'printed_axiom_closures':len(re.findall(r"(?:depends on axioms:|does not depend on any axioms)",log))})
summary={'baseline':before,'head':after,'proof_commits':commits,'proof_delta':delta,'runtime_production_lines_changed':0,'committed_source_receipts':compiled,'scans':scans,'closures':closures,'attempts':attempts,'verify_tree':git('rev-parse','HEAD:kprog/verify'),'verifier_loads':0,'timing_runs':0}
(d/'summary.json').write_text(json.dumps(summary,indent=2)+'\n')
(d/'source.patch').write_bytes(subprocess.check_output(['git','diff',before,after,'--',*paths],cwd=root))
print(json.dumps({'commits':len(commits),'compiled_changed_sources':len(compiled),'proof_delta':delta,'counts':counts,'scans':scans,'closures':closures}))

from datetime import datetime,timezone
running=[]
for row in subprocess.check_output(['ps','-eo','pid,ppid,args'],text=True).splitlines()[1:]:
 a=row.split(None,2)
 if len(a)!=3:continue
 if a[2].startswith(('/usr/bin/python3 '+str(d/'scan.py')+' ','bash '+str(d.relative_to(root)/'finish-scan.sh'))):
  running.append({'pid':int(a[0]),'parent':int(a[1]),'command':a[2][:240]})
last_report=sorted((d/'logs').glob('topo-events-*.json'))[-1]
live=json.loads(last_report.read_text());latest={}
for event in live['builds']:latest[event['module']]=event
unresolved=[];subsequent=[]
for module,event in latest.items():
 if not event['rc']:continue
 source=root/'kprog/formal'/(module.replace('.','/')+'.lean')
 sha=hashlib.sha256(source.read_bytes()).hexdigest()
 failed_time=Path(event['compiler_receipt']).stat().st_mtime
 matches=[]
 for rp in (d/'logs').glob('*.json'):
  if rp.stat().st_mtime<=failed_time or rp.name.startswith('topo-events') or '-migration' in rp.stem:continue
  r=json.loads(rp.read_text())
  if r.get('exit')==0 and sha in r.get('source_hashes',{}).values():matches.append(rp.name)
 (subsequent if matches else unresolved).append({'module':module,'compiler_log':event['compiler_log'],'later_successful_receipts':matches})
state={'timestamp':datetime.now(timezone.utc).isoformat(),'running':running,'expected_finish_estimate_utc':'2026-12-03T14:35:00Z' if running else None,'latest_scan_report':str(last_report),'unresolved':unresolved,'subsequently_compiled':subsequent}
(d/'handoff-state.json').write_text(json.dumps(state,indent=2)+'\n')
commits_text='\n'.join('- '+c['hash']+' '+c['subject'] for c in commits)
counts_text='\n'.join('| '+app+' | '+str(counts['before'][app]['modules'])+'/'+str(counts['before'][app]['declarations'])+' | '+str(counts['after'][app]['modules'])+'/'+str(counts['after'][app]['declarations'])+' |' for app in counts['before'])
scans_text='\n'.join('| '+s['file']+' | '+str(s['modules'])+' | '+str(s['successful_build_attempts'])+' | '+str(len(s['failed_modules']))+' | '+str(s['failed_or_blocked'])+' | '+str(s['reused'])+' |' for s in scans)
closures_text='\n'.join('- '+c['label']+': exit '+str(c['exit'])+', '+str(c['printed_axiom_closures'])+' printed axiom closures; forbidden closure axioms '+str(c['forbidden_axioms'])+'.' for c in closures)
next_module=unresolved[0]['module'] if unresolved else 'the first failing provider recorded by the active dependency scan'
next_log=unresolved[0]['compiler_log'] if unresolved else str(d/'full-scan-v7.log')
report=f'''# PUSH storage and complete-library migration continuation

Baseline: {before}. Receipt source head: {after}.
Runtime production changes: 0 lines. Proof changes: +{delta['added']}/-{delta['removed']}.
{len(compiled)} committed proof source files have matching successful current-source compiler receipts.

## Completed proof steps

PUSH storage selection uses the original width-return temporaries 25/39 and selector temporaries 40/41. Actual cache reads/stores use temporary 231. Loss checking uses temporaries 220/221. Current producer resources carry the shared Mint64 word at source row 8 and the pointer target at row 7 through cache writes, local freeing, header preservation and actual SUB allocation/read sites. The producer header has 19 source rows and size 184; context fields start at 152, with offsets 152/160/168/176/177.

Instruction-local PUSH composition uses the actual volatile CC.Step2 transitions and the original empty trace. The release storage, full-width/partial leaves, flag tails, caller/native wrappers and all XOR register cases retain shared-word witnesses and real typed-memory frames. Generic release statements expose nonvolatile metadata, tag/cache separation and tag ownership where needed by their current callees. Actual caller ownership supplies the tag-word frame; no new provider law or arithmetic assumption is introduced. Pointer-valued unsigned-long ADD stays at its imported boundary.

AArch64 input, scalar writer, scalar reader and branch helper name exclusions use bounded kernel-checked name segments. Later byte/half/LDP continuations reuse those same exclusion theorems. Every public type/axiom query log retains its complete statement and imported assumptions.

## Commits

{commits_text}

## Application source inventory

These counts inventory application-named ClightRefinement source modules and theorem/lemma declarations, including private declarations.

| Application | Before modules/declarations | After modules/declarations |
| --- | ---: | ---: |
{counts_text}

## Dependency scans and closure queries

The inherited full scan recorded 353 blocked dependents. Each scan keeps its own source/artifact evidence and compiler invocation records.

| Scan | Local modules | Successful build attempts | Failed modules | Failed or blocked | Reused modules |
| --- | ---: | ---: | ---: | ---: | ---: |
{scans_text}

{closures_text}

Compiler runs use CPUs 16-19 and -j2 under the inherited 8 GiB process-PSS guard. Invocation JSON files record source hashes, source patches, outcomes and measured peak PSS. Raw output stays on /workspaces. Verification-tool tree at receipt source head: {summary['verify_tree']}. Verifier loads: 0. Timing runs: 0.

## Exact next step

The fresh scan found the old temporary 211 in X86ProducerPushStoreObservation. It now uses the actual cache temporary 231 and has a matching successful compiler receipt. X86ProducerPushBoundary now compiles. X86ProducerPushDecode and X86ProducerPushNextCall compile after marking the actual decode source definition noncomputable; driver-decode1.log retains their receipts. The current new boundary is X86ProducerSubTemporaries: its first noncomputable migration is retained uncommitted in pending-source.patch, and the retry log records the kernel declaration mismatch at undefined_exact (line 45), where the produced reflexivity proof does not identify the cached undefined value. Preserve that in-progress proof file and continue from its current contents.

Monitor the existing finish-scan.sh process first: it waits for the active scan and invokes the 1317-query suite once. Read its completed receipts before starting another run. Then continue from {next_module}, starting with {next_log}, scan.py, run.py, compile.sh, FinalPublicQueries.lean and PublicQueries1317.lean in this directory. Inspect the active scan before starting another compiler for a module it owns. The scan artifact overlay is /var/tmp/kprog-tmp/formal68/lean; prepend a successor overlay and retain formal68 as its predecessor. Complete the dependency scan for all 2168 local modules, then run the 1317 type/axiom queries and ensure their closures contain neither sorryAx nor Lean.ofReduceBool.

Current process/handoff state: {json.dumps(state,ensure_ascii=False)}.
No external blocker is recorded. Full-library completion is determined by the final dependency scan and 1317-query receipt.
'''
(d/'README.md').write_text(report)
Path('/workspaces/.agent-state/kprog-lanes/coordinator/cx/formal68/result.md').write_text(report)
