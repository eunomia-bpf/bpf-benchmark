from pathlib import Path
import csv,json,subprocess,hashlib,datetime,gzip,re,fcntl,collections,shutil
M=Path('/workspaces/repository'); R=Path('/workspaces/kprog-raw/xcensus17')
I=M/'kprog/results/verify-census-x86/20261204T0040Z'
O=M/'kprog/results/verify-census-x86/20261204T0040Z-landed-source';O.mkdir(exist_ok=True)
T=M/'kprog/results/verify-tasks/xcensus17';T.mkdir(exist_ok=True)
target=(I/'source-commit.txt').read_text().strip()
head=subprocess.check_output(['git','-C',str(M),'rev-parse','master'],text=True).strip()
def git(*args):return subprocess.check_output(['git','-C',str(M),*args],text=True).strip()
def read(p):return list(csv.DictReader(Path(p).open(),delimiter='\t'))
def write(n,rs,fs=None):
 fs=fs or list(dict.fromkeys(k for r in rs for k in r))
 with (O/n).open('w') as f:
  w=csv.DictWriter(f,fs,delimiter='\t',lineterminator='\n');w.writeheader();w.writerows(rs)
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
rows=read(I/'verdicts.tsv');assert len(rows)==385 and len({r['post'] for r in rows})==385
idx=json.loads(Path('/workspaces/kprog-raw/xcensus16/retained-index.json').read_text())
dec={d['post']:d for d in map(json.loads,Path('/workspaces/kprog-raw/xcensus16/refresh-decisions.jsonl').read_text().splitlines())}
cache=json.loads(Path('/workspaces/kprog-raw/xcensus16/digest-cache.json').read_text())
with Path('/workspaces/kprog-raw/coordinator/vindex.tsv').open() as f:
 fcntl.flock(f,fcntl.LOCK_SH);vindex=f.read()
with gzip.open(O/'vindex-snapshot.tsv.gz','wt') as f:f.write(vindex)
vis=list(csv.DictReader(vindex.splitlines(),delimiter='\t'))
bylog=collections.defaultdict(list)
for v in vis:bylog[v['log']].append(v)
ancestry={}
def ancestor(c):
 if c not in ancestry:ancestry[c]=subprocess.run(['git','-C',str(M),'merge-base','--is-ancestor',c,head],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL).returncode==0
 return ancestry[c]
# Source equality is deliberately conservative: these are generator/runtime source paths.
paths=['kprog/x86','kprog/arm64','kprog/stock-path','kprog/verify','kprog/trusted_service.py','kprog/verifier_shaping.py','kprog/formal/c','runner']
equivs={}
def at_target(c):
 if not c:return False
 if c not in equivs:equivs[c]=git('diff','--name-only',c,target,'--',*paths)==''
 return equivs[c]
assert at_target(head)
patch=M/'kprog/results/verify-tasks/xhelparg11/inherited-runs/round21/candidate.patch'
land='a4c89340fb96c45b91243dc9539df5484e9298a9';assert ancestor(land)
proof=[];f=None
for line in patch.read_text().splitlines():
 if line.startswith('diff --git '):f=line.split(' b/',1)[1]
 if line.startswith('index '):
  old,new=line.split()[1].split('..');blob=git('rev-parse',land+':'+f);assert blob.startswith(new)
  proof.append(dict(file=f,candidate_blob_prefix=new,landed_blob=blob,landed_commit=land,evidence=str(patch.relative_to(M))))
assert len(proof)==3
write('candidate-landing.tsv',proof)
# The committed task explicitly binds the final round21 candidate to its landed commit.
assert land in (M/'kprog/results/verify-tasks/xhelparg11/README.md').read_text()
logs=set();out=[];gens={};sourcechecks=[]
for r in rows:
 g=json.loads(Path(r['gen_json']).read_text());gens[r['gen_json']]=g
 loaded=json.loads(Path(r['loader_json']).read_text());assert loaded['status']==r['status']
 source=r['source_commit'];diff=g.get('source_diff',r['source_diff']);evidence=r['source_evidence'] or r['gen_json'];landed='';landing=''
 if g.get('source_commit'):assert g['source_commit']==source
 else:
  cs=[c for c in idx if c.get('loaded_gen_json',c['gen_json'])==r['gen_json'] and c['loader_json']==r['loader_json'] and c.get('loaded_source_commit',c['source_commit'])==source]
  assert cs,r['post'];evidence=cs[0]['source_evidence']
  e=next(x for x in read(M/evidence) if x['post']==r['post'])
  assert e['generator_commit']==source
  assert sha(r['loader_json'])==e['verdict_sha256']
  obj=Path(r['gen_json']).parent/'trusted_x86.bpf.o'
  raw=obj.read_bytes() if obj.exists() else subprocess.check_output(['zstd','-dcq',str(obj)+'.zst'],stdin=subprocess.DEVNULL)
  assert hashlib.sha256(raw).hexdigest()==e['B_sha256']
 if ancestor(source) and not diff:landed=source;landing=evidence
 if r['post'] in ['post-GGEWu5','post-q5UtGl']:
  assert '/xhelparg8/round21/' in r['gen_json'];landed=land;landing='kprog/results/verify-tasks/xhelparg11/README.md;'+str((O/'candidate-landing.tsv').relative_to(M))
 rg=json.loads(Path(r['refresh_gen_json']).read_text()) if r['refresh_gen_json'] else None
 if rg:gens[r['refresh_gen_json']]=rg
 refresh_landed=bool(rg and not rg.get('source_diff') and ancestor(rg['source_commit']))
 rlog=r['refresh_verifier_log'];logs.add(r['verifier_log'])
 if rlog:logs.add(rlog)
 obsgen=r['refresh_gen_json'] if refresh_landed and r['refresh_verdict'] else r['gen_json']
 obssource=rg['source_commit'] if obsgen==r['refresh_gen_json'] else source
 obsverdict=r['refresh_verdict'] if obsgen==r['refresh_gen_json'] else r['status']
 obslog=rlog if obsgen==r['refresh_gen_json'] else r['verifier_log']
 # A new, clean master B with a retained accepted verdict qualifies independently of a candidate.
 accepted_source=landed;accepted_gen=r['gen_json'] if landed and r['status']=='accepted' else '';accepted_log=r['verifier_log'] if accepted_gen else ''
 if refresh_landed and r['refresh_verdict']=='accepted':
  accepted_source=rg['source_commit'];accepted_gen=r['refresh_gen_json'];accepted_log=rlog;landing=r['refresh_gen_json']
 if r['status']=='refused':kind='no-retained-acceptance'
 elif not accepted_gen:kind='candidate-only-acceptance'
 elif refresh_landed and r['refresh_verdict']=='refused':kind='observed-master-regression'
 elif at_target(accepted_source):kind='accepted-at-census-source'
 else:kind='earlier-master-acceptance-current-unresolved'
 exact=bool(at_target(obssource) and (obsgen!=r['gen_json'] or (not diff and ancestor(source))))
 out.append(dict(app=r['app'],post=r['post'],run=r['run'],entry=r['entry'],classification=kind,before_status=r['status'],landed_ledger_accepted=kind in ('accepted-at-census-source','earlier-master-acceptance-current-unresolved'),accepted_master_commit=accepted_source if accepted_gen else '',accepted_gen_json=accepted_gen,accepted_verifier_log=accepted_log,source_landing_evidence=landing,original_source_commit=source,original_source_diff=diff,original_gen_json=r['gen_json'],original_verifier_log=r['verifier_log'],original_task_receipt=r['task_receipt'],source_evidence=evidence,latest_observed_master_commit=obssource if (refresh_landed or landed) else '',latest_observed_master_gen_json=obsgen,latest_observed_master_verdict=obsverdict,latest_observed_master_verifier_log=obslog,census_source_coverage='source-equal' if exact else 'source-not-refreshed',canonical_comparison=r['accepted_B_comparison'],refresh_state=r['refresh_state'],refresh_gen_json=r['refresh_gen_json'],refresh_source_commit=r['refresh_source_commit'],refresh_verdict=r['refresh_verdict'],refresh_log=rlog,verify_commit=r['verify_commit'],original_vindex_keys=';'.join(sorted({v['key'] for v in bylog[r['verifier_log']]})),observed_vindex_keys=';'.join(sorted({v['key'] for v in bylog[obslog]}))))
 sourcechecks.append(dict(post=r['post'],source_commit=source,source_on_master=ancestor(source),source_diff=diff,accepted_master_commit=accepted_source if accepted_gen else '',landing_evidence=landing))
assert len(out)==385
write('requests.tsv',out);write('source-checks.tsv',sourcechecks)
classes=collections.Counter(x['classification'] for x in out)
counts=[]
for app in sorted({r['app'] for r in out}):
 xs=[r for r in out if r['app']==app];c=collections.Counter(x['classification'] for x in xs)
 counts.append(dict(application=app,total=len(xs),before_mixed_accepted=sum(x['before_status']=='accepted' for x in xs),landed_ledger_accepted=sum(x['landed_ledger_accepted'] for x in xs),accepted_at_census_source=c['accepted-at-census-source'],earlier_master_acceptance_current_unresolved=c['earlier-master-acceptance-current-unresolved'],observed_master_regression=c['observed-master-regression'],candidate_only_acceptance=c['candidate-only-acceptance'],no_retained_acceptance=c['no-retained-acceptance'],regressions_source_equal=sum(x['classification']=='observed-master-regression' and x['census_source_coverage']=='source-equal' for x in xs)))
counts.append(dict(application='Total',**{k:sum(c[k] for c in counts) for k in counts[0] if k!='application'}));write('counts.tsv',counts)
write('regressions.tsv',[x for x in out if x['classification']=='observed-master-regression'])
write('candidate-only.tsv',[x for x in out if x['classification']=='candidate-only-acceptance'])
write('current-source-gaps.tsv',[x for x in out if x['classification']=='earlier-master-acceptance-current-unresolved' or x['classification']=='observed-master-regression' and x['census_source_coverage']!='source-equal'])
write('source-ancestry.tsv',[dict(source_commit=c,on_master=ancestry[c],generator_paths_equal_census=at_target(c)) for c in sorted(ancestry)])
(O/'generation-identities.jsonl').write_text(''.join(json.dumps(dict(path=p,generation=g),sort_keys=True)+'\n' for p,g in sorted(gens.items())))
shutil.copyfile(I/'verdicts.tsv',O/'input-verdicts.tsv')
p=subprocess.run(['python3','/workspaces/.agent-state/kprog-lanes/coordinator/tools/vlog.py',*sorted(logs)],stdin=subprocess.DEVNULL,text=True,capture_output=True,check=True);(O/'vlog-summary.tsv').write_text(p.stdout)
summaries={x.split('\t')[0]:x.split('\t')[1:] for x in p.stdout.splitlines()}
for r in out:
 assert summaries[r['original_verifier_log']][0]==r['before_status'],r['post']
 if r['refresh_log']:assert summaries[r['refresh_log']][0]==r['refresh_verdict'],r['post']
assert classes['accepted-at-census-source']==17,classes
assert classes['observed-master-regression']==16,classes
assert classes['candidate-only-acceptance']==2,classes
assert classes['earlier-master-acceptance-current-unresolved']==217,classes
assert classes['no-retained-acceptance']==133,classes
# Existing canonical comparison evidence is copied; this audit neither generates nor loads B.
shutil.copyfile(I/'accepted-B-comparisons.tsv',O/'accepted-B-comparisons.tsv')
summary=dict(time=datetime.datetime.now(datetime.timezone.utc).isoformat(),census_source_commit=target,master_at_audit=head,requests=len(out),unique_requests=len({r['post'] for r in out}),classes=dict(classes),landed_ledger_accepted=234,prior_mixed_accepted=252,new_generations=0,new_loads=0,verifier_logs_summarized=len(logs),current_source_acceptances=17,unresolved_current_source_acceptances=217,current_source_observed_regressions=1,predecessor_source_observed_regressions=15,source_equivalence_paths=paths,production_files_changed=0)
(O/'audit.json').write_text(json.dumps(summary,indent=2)+'\n')
(O/'input-sha256.json').write_text(json.dumps({str(p):sha(p) for p in [I/'verdicts.tsv',I/'accepted-B-comparisons.tsv',Path('/workspaces/kprog-raw/xcensus16/retained-index.json'),patch]},indent=2)+'\n')
print((O/'counts.tsv').read_text());print(json.dumps(summary))
