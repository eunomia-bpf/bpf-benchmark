from pathlib import Path
import datetime,gzip,hashlib,json,os,shutil,subprocess,time,traceback
R=Path('/workspaces/kprog-raw/xlsframe113');D=R/'diagnostic';O=Path('/workspaces/repository/kprog/results/verify-tasks/xlsframe113');C=Path('/workspaces/.agent-state/kprog-lanes/coordinator');TASK='xlsframe113'
O.mkdir(parents=True,exist_ok=True)
def run(args,name):
 with (R/name).open('w') as f:
  return subprocess.run(list(map(str,args)),stdin=subprocess.DEVNULL,stdout=f,stderr=subprocess.STDOUT).returncode
try:
 # The capture owns its one diagnostic load; this driver only reads its completion.
 for _ in range(600):
  if (D/'exit').exists() and (D/'end.utc').exists() and (D/'full-state.log.gz').exists() and not (D/'full-state.log').exists():break
  time.sleep(3)
 else:raise RuntimeError('diagnostic completion not yet available; retain the running job')
 assert (D/'exit').read_text().strip()=='0','capture runner failed'
 assert run(['python3',D/'analyze.py'],'analyze.log')==0,'diagnostic analysis failed'
 n=json.loads((D/'grouped-visits.json').read_text());old=json.loads((R/'previous/grouped-visits.json').read_text())
 def region(report,site):return next((x['visits'] for x in report['regions'] if x['call']['P']==site),0)
 measured=dict(request='post-LSEu4v',source_commit=n['source_commit'],diagnostic_only=True,indexed_verdict_unchanged=True,total=n['target_visits'],three_largest_regions=[dict(P=x['call']['P'],visits=x['visits'],percent=100*x['visits']/n['target_visits']) for x in n['regions'][:3]],P0x1654=dict(previous_source=old['source_commit'],previous_visits=region(old,'0x1654'),previous_percent=100*region(old,'0x1654')/old['target_visits'],current_visits=region(n,'0x1654'),current_percent=100*region(n,'0x1654')/n['target_visits']),leading_region_instructions=n['leading_region_instructions'],unmapped_visits=n['unmapped_visits'],last_logged_B=n['last_logged_B'])
 (R/'measured-regions.json').write_text(json.dumps(measured,indent=2)+'\n')
 assert run(['python3',C/'tools/vlog.py',next(D.glob('verdicts/*.log.gz'))],'diagnostic-vlog.txt')==0,'log summary failed'
 W=Path('/var/tmp/kprog-worktrees/kprog-xlsframe113')
 if W.exists():assert run(['bash',C/'wt.sh','drop',TASK],'drop.log')==0,'worktree save/drop failed'
 scratch=Path('/var/tmp/kprog-tmp/xlsframe113')
 if scratch.exists():shutil.rmtree(scratch)
 for f in ['finish.py','measured-regions.json','instruction-evidence.json','render-source.json','map_source.py','render_source.py','diagnostic-vlog.txt']:
  shutil.copy2(R/f,O/f)
 for f in ['analyze.py','identity.json','run.sh','guest.sh','preflight.tsv','start.utc','end.utc','exit','guest-uname.txt','run.log']:
  if (D/f).exists():shutil.copy2(D/f,O/('diagnostic-'+f))
 for f in ['grouped-visits.json','instruction-counts.json','visits.tsv']:
  with (D/f).open('rb') as src,gzip.open(O/(f+'.gz'),'wb') as dst:shutil.copyfileobj(src,dst)
 shutil.copy2(R/'previous/diagnostic-summary.json',O/'previous-diagnostic-summary.json')
 shutil.copy2(R/'btf-native-map.json.gz',O/'btf-native-map.json.gz')
 for p in (D/'verdicts').glob('*'):
  if p.is_file() and not p.name.startswith('.'):shutil.copy2(p,O/p.name)
 p=D/'full-state.log.gz';identity=dict(path=str(p),bytes=p.stat().st_size,sha256=hashlib.file_digest(p.open('rb'),'sha256').hexdigest());(O/'capture-identity.json').write_text(json.dumps(identity,indent=2)+'\n')
 largest='; '.join(f"P{x['P']} {x['visits']:,} ({x['percent']:.3f}%)" for x in measured['three_largest_regions'])
 delta=measured['P0x1654'];instructions='; '.join(f"B{x['B']}/P{x.get('P')} {x['visits']:,} visits" for x in n['leading_region_instructions'][:3])
 next_step=f"Inspect the measured incoming states at {instructions}. Implement the next semantics-preserving lowering change in the largest measured region, retaining live native values and memory operations; keep the rounded call chain at most 512 B. Generate only post-LSEu4v from that task worktree, compare with the retained e006bfb48d B using bsame.py, and claim/load/add each changed B once."
 text=f"""Tracee post-LSEu4v: before 0/1 accepted; after on landed source 0/1 accepted. Recorded x86 baseline 299/385; application totals belong to the census.
B at e006bfb48d retains its indexed processing-limit refusal: 16,777,217 processed instructions, first refusal B373696, 472 B frame, 480 B rounded chain. No new generation, ordinary load, comparison or index claim. One whole-run diagnostic was captured for this B; its indexed verdict stays unchanged.
Three largest native call regions: {largest}. P0x1654 changed from {delta['previous_visits']:,} ({delta['previous_percent']:.3f}%) at {old['source_commit']} to {delta['current_visits']:,} ({delta['current_percent']:.3f}%) at e006bfb48d. Counts cover {n['target_visits']:,} target visits with {n['unmapped_visits']:,} unmapped visits. Counter checks retain zero read failures and zero out-of-range indices.
Measured leading-region instructions: {instructions}. Complete region counts and incoming-state evidence are in grouped-visits.json.gz. Generated-source BTF attribution: 20,072 rows match at their recorded source line, 630 match exact nearby text with one native origin, zero remain unmatched. C and preprocessed C have distinct hashes by construction.
The analyzer reads the archived CFG and counts unvisited selected loop entries as zero. The earlier 66f6bfbcb9 capture was analyzed from its retained logs without loading it again. All captures and logs stay under /workspaces/kprog-raw/xlsframe113 and /workspaces/kprog-raw/xlsframe110. Capture identity is recorded in capture-identity.json.
Production changes: none landed. The restored candidate was saved and its task worktree removed. Rebuildable candidate C was removed from /var/tmp/kprog-tmp/xlsframe113; raw evidence remains.
Exact next step: {next_step}
Blockers: the named request still reaches the static checker's processing limit. Background: capture and analysis finished; no task job remains.
"""
 for dest in [O/'README.md',O/'result.md',R/'result.md',C/'cx/xlsframe113/result.md']:dest.write_text(text)
 paths=sorted(str(p.relative_to('/workspaces/repository')) for p in O.iterdir() if p.is_file());(R/'receipt-paths.txt').write_text('\n'.join(paths)+'\n')
 (R/'receipt-message.txt').write_text('Record whole-run regions for native-dead join lowering\n')
 rc=run(['bash',C/'csub/commit.sh',TASK,R/'receipt-message.txt',*paths],'receipt-final.log');assert rc==0,'receipt commit failed'
 (R/'finish.exit').write_text('0\n')
except Exception:
 (R/'finish-error.txt').write_text(traceback.format_exc());(R/'finish.exit').write_text('1\n')
