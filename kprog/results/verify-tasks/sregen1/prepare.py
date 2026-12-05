from pathlib import Path
import csv,json,collections,subprocess,datetime
R=Path('/workspaces/kprog-raw/sregen1');W=Path('/var/tmp/kprog-worktrees/kprog-sregen1')
idx=list(csv.DictReader(open('/workspaces/kprog-raw/coordinator/vindex.tsv'),delimiter='\t'))
accepted={r['request'] for r in idx if r['verdict']=='accepted'}
last={}
for r in sorted(idx,key=lambda r:r['time']):
 if r['verdict'] in ('accepted','refused'):last[r['request']]=r
owners={'xdivscalar2','xtetfilter22','xunbound','xscalarmem16','xrange14','amapmath3','asubptr12'}
special={'post-LZV15h','post-r9Lp3W'}
selection=[];excluded=[];baseline=[];reqs={}
for a,source in [('x86','verify-separate-20261201'),('arm64','verify-arm64-20261202')]:
 rr=[l.split('\t') for l in Path('/workspaces/kprog-raw',source,'requests.tsv').read_text().splitlines()]
 reqs[a]={r[0]+'-'+r[2]:r for r in rr}
 rows=list(csv.DictReader(open(f'kprog/results/verify-tasks/census25/{a}.tsv'),delimiter='\t'))
 for (app,status),count in sorted(collections.Counter((r['application'],r['status']) for r in rows).items()):
  baseline.append(dict(arch=a,application=app,status=status,count=count))
 selected=[]
 for r in rows:
  relevant=r['owner'] in owners or r['request'] in special or 'sleep' in r['first_refusal'] or r['request'] in {'post-vSeBHs','post-32eXpP','post-Kz5ys3','post-v5OkZx','post-Xpuai5','post-l4q9XW','post-p6cqdZ'}
  if not relevant:continue
  reason='retained-acceptance' if r['status']=='accepted' or r['request_context'] in accepted else 'owned-by-running-task' if r['ownership']=='running' else ''
  if reason:excluded.append(dict(arch=a,request=r['request'],owner=r['owner'],reason=reason));continue
  key=r['request_context'];assert key in reqs[a],key
  prior=last.get(key);assert prior and prior['verdict']=='refused',key
  row=dict(r,prior_index=prior,request_row=reqs[a][key]);selection.append(row);selected.append(reqs[a][key])
 (R/(a+'-requests.tsv')).write_text(''.join('\t'.join(r)+'\n' for r in selected))
snapshot=dict(timestamp=datetime.datetime.now(datetime.timezone.utc).isoformat(),source_commit=subprocess.check_output(['git','-C',str(W),'rev-parse','HEAD']).decode().strip(),selection=selection,excluded=excluded,baseline=baseline)
(R/'selection.json').write_text(json.dumps(snapshot,indent=2)+'\n')
print('selected',dict(collections.Counter(r['arch'] for r in selection)),'excluded',dict(collections.Counter(r['reason'] for r in excluded)))
for a in ('x86','arm64'):print(a,'apps',dict(collections.Counter(r['application'] for r in selection if r['arch']==a)))
