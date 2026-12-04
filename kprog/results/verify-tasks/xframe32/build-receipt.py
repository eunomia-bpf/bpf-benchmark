from pathlib import Path
import csv,json,subprocess,shutil,datetime
R=Path('/workspaces/kprog-raw/xframe31/xframe32');M=Path('/workspaces/repository');W=Path('/var/tmp/kprog-worktrees/kprog-xframe32');D=M/'kprog/results/verify-tasks/xframe32'
D.mkdir(parents=True,exist_ok=True)
def copy(p,name=None):
 if p.exists():shutil.copy2(p,D/(name or p.name))
before=json.loads((R/'before.json').read_text());decisions={}
for p in (R/'decisions').glob('*.json'):
 g=json.loads(p.read_text());decisions[g['post']]=g;copy(p,'decision-'+p.name)
for name in ['before.json','candidate.patch','source-commit.txt','tag-equivalence.log','generate.sh','load-pilots.py','generate.log','generate.pid','generate.exit','load.exit','verify-source.json','vlog-summary.tsv','candidate-frame-objects.json','frame-choices.json','load-ready.log','load-ready.pid']:
 copy(R/name)
for p in (R/'gen').glob('*/gen.json'):copy(p,p.parent.name+'-generation.json')
for pattern in ['*-attempt.json','*-claim-error.json','*-guest.log']:
 for p in R.glob(pattern):copy(p)
for p in (R/'contexts').glob('*.json'):copy(p,'context-'+p.name)
for pattern in ['*.json','*.log.gz']:
 for p in (R/'verdicts').glob(pattern):copy(p,'checker-'+p.name)
frames=[]
for p in Path('/var/tmp/kprog-tmp/xframe32').glob('*/cache/.build-*/generated/*.frame-choice.json'):
 try:frames.append(dict(request=p.parents[3].name,choices=json.loads(p.read_text()),path=str(p)))
 except ValueError:pass
if frames:
 (R/'frame-choices.json').write_text(json.dumps(frames,indent=2)+'\n');copy(R/'frame-choices.json')

programs=[]
for old in before:
 post=old['post'];g=decisions.get(post,{});verdict=g.get('verdict');verdict=verdict if verdict in ['accepted','refused'] else 'refused'
 programs.append(dict(post=post,app=old['app'],before='refused',after=verdict,candidate_mode=g.get('mode','pending' if post in ['post-MtIuQx','post-6yvtCV'] else 'retained'),candidate_verdict=g.get('verdict',''),candidate_object=g.get('object',''),candidate_log=g.get('log',''),retained_source=old.get('source_commit',''),retained_object=old['object'],retained_log=old['log'],retained_cause=old['cause'],retained_instruction=old.get('instruction','')))
with (D/'programs.tsv').open('w') as f:
 wr=csv.DictWriter(f,fieldnames=list(programs[0]),delimiter='\t');wr.writeheader();wr.writerows(programs)
counts=[]
for app in ['tracee','tetragon']:
 group=[x for x in programs if x['app']==app];counts.append(dict(application=app,before_accepted=0,before_refused=len(group),after_accepted=sum(x['after']=='accepted' for x in group),after_refused=sum(x['after']=='refused' for x in group)))
with (D/'application-counts.tsv').open('w') as f:
 wr=csv.DictWriter(f,fieldnames=list(counts[0]),delimiter='\t');wr.writeheader();wr.writerows(counts)
state=dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),source_commit=(R/'source-commit.txt').read_text().strip(),worktree=str(W),raw=str(R),expected_finish_utc='2026-12-04T10:30:00Z',finish_is_estimate=True,counts=counts,decisions={p:{k:v for k,v in g.items() if k in ['mode','verdict','comparison','verify_commit','log','object']} for p,g in decisions.items()})
try:
 root=int((R/'generate.pid').read_text());lines=subprocess.check_output(['ps','-eo','pid,ppid,etime,rss,stat,comm'],text=True).splitlines()[1:];owned={root};ownedlines=[]
 for _ in range(8):
  for line in lines:
   a=line.split()
   if int(a[1]) in owned and int(a[0]) not in owned:owned.add(int(a[0]));ownedlines.append(line)
 state['generation_shell_pid']=root;state['owned_descendants']=ownedlines
except (ValueError,FileNotFoundError):pass
(D/'state.json').write_text(json.dumps(state,indent=2)+'\n')
commit=state['source_commit'];loads=sum(g.get('mode')=='first-load' for g in decisions.values());gains=sum(g.get('verdict')=='accepted' for g in decisions.values())
summary='; '.join(f"{x['application']} {x['before_accepted']}/{x['before_refused']} to {x['after_accepted']}/{x['after_refused']}" for x in counts)
(D/'README.md').write_text(f'''# Independent auxiliary tag words\n\nCandidate {commit} replaces packed tag updates with independent whole-word tag cells in kprog/verifier_range_shaping.h (+6/-15 production lines). The inline binding retains its whole-word storage interface. The four-bit tag values and pointer representative stores retain their semantics. tag-equivalence.log records 32,768 equivalent tag updates.\n\nThe inherited independent-scalar candidate e1ad3ead7a in xframe31 stopped during compilation because x86_sim_inline.h still referenced undeclared local tags. This candidate keeps the binding interface intact. Raw predecessor records remain at /workspaces/kprog-raw/xframe31/.\n\nNamed cohort counts (accepted/refused): {summary}. before.json and programs.tsv retain the source, B, log and cause for all 44 requests, including the twelve Tetragon requests added after xaddrtet. There were {loads} actual new loads and {gains} new acceptances in this pilot at this snapshot. Each completed decision records bsame comparison, index claim or retained reuse, verification source and verdict. Unchanged B retain their existing verdict without a load.\n\nThe two pilots are post-MtIuQx and post-6yvtCV. Candidate source has not landed unless result.md records a landing. The snapshot status and exact next step are in result.md and state.json. Native P, the checker, kernel and timing inputs have zero changes.\n''')
print(summary,'new loads',loads,'pilot decisions',len(decisions))
