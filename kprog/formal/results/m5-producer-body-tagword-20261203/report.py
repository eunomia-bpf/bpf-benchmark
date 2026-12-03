from pathlib import Path
import hashlib,json,re,subprocess
root=Path('/workspaces/repository');d=Path(__file__).resolve().parent
before=(d/'baseline-head.txt').read_text().strip()
after='e633f2946f15be70e4283dc83f4c25e13696675b'
apps={'Cilium':'Cilium','BCC':'Bcc|BCC','Katran':'Katran','OTel':'Otel|OTel','Tetragon':'Tetragon','Tracee':'Tracee'}
cache={}
def inventory(commit):
 entries=subprocess.check_output(['git','ls-tree','-r',commit,'kprog/formal/KProgFormal/ClightRefinement'],cwd=root,text=True).splitlines()
 selected={app:[] for app in apps}
 for row in entries:
  info,path=row.split('\t',1);blob=info.split()[2]
  for app,pattern in apps.items():
   if path.endswith('.lean') and re.search(pattern,Path(path).stem):selected[app].append((path,blob))
 result={}
 for app,rows in selected.items():
  count=0
  for path,blob in rows:
   if blob not in cache:
    content=subprocess.check_output(['git','cat-file','blob',blob],cwd=root,text=True)
    cache[blob]=len(re.findall(r'^(?:(?:private|protected)\s+)*(?:theorem|lemma)\s+',content,re.M))
   count+=cache[blob]
  result[app]={'modules':len(rows),'declarations':count}
 return result
counts={'before_commit':before,'after_commit':after,'scope':'ClightRefinement application-named modules and all theorem/lemma source declarations, including private/protected','before':inventory(before),'after':inventory(after)}
(d/'counts.json').write_text(json.dumps(counts,indent=2)+'\n')
rows=[]
for f in sorted((d/'logs').glob('*.json')):
 a=json.loads(f.read_text());log=f.with_suffix('.log')
 rows.append({'label':f.stem,'exit':a['exit'],'seconds':a['seconds'],'peak_pss_kib':a['peak_pss_kib'],'memory_cutoff':a['memory_cutoff'],'log_sha256':hashlib.sha256(log.read_bytes()).hexdigest(),'panic':bool(re.search('PANIC',log.read_text()))})
(d/'summary.json').write_text(json.dumps({'proof_commit':after,'builds_and_queries':rows,'target_builds_before':0,'target_builds_after':2,'target_modules':4,'checked_theorem_pairs':12,'stock_verifier_loads':0,'timing_runs':0},indent=2)+'\n')
q=(d/'logs/body-closure.log').read_text();assert not any(s in q for s in ['sorryAx','Lean.ofReduceBool','PANIC','error:'])
assert q.count('depends on axioms')+q.count('does not depend on any axioms')==12
for label in ['X86ProducerPushBody-scoped','X86ProducerSubBody-scoped','body-closure']:
 a=next(row for row in rows if row['label']==label);assert a['exit']==0 and not a['panic'] and not a['memory_cutoff']
for app in apps:print(app,counts['before'][app],'=>',counts['after'][app])
print('proof commit',after,'attempts',len(rows))
