from pathlib import Path
import csv,json,subprocess,re,datetime,collections
R=Path('/workspaces/kprog-raw/aframe163');T=Path('/workspaces/.agent-state/kprog-lanes/coordinator/tools')
idx=list(csv.DictReader(open('/workspaces/kprog-raw/coordinator/vindex.tsv'),delimiter='\t'));accepted={}
for x in sorted(idx,key=lambda x:x['time']):
 if x['request'].startswith('arm64_') and x['verdict']=='accepted':accepted[x['request']]=dict(x,origin='index')
for x in csv.DictReader(open('/workspaces/repository/kprog/results/verify-census-arm64/20261204T091305Z-refresh/verdicts.tsv'),delimiter='\t'):
 if x['status']=='accepted' and x['key'] not in accepted:accepted[x['key']]=dict(request=x['key'],log=x['log'],object=x['retained_B'] or x['B'],verdict='accepted',origin='census',app=x['app'],stack_recorded=x['stack'])
(R/'index-snapshot.json').write_text(json.dumps(accepted,indent=2)+'\n')
rows={};summaries=[]
for k,x in accepted.items():
 p=subprocess.run(['python3',str(T/'vlog.py'),x['log']],stdin=subprocess.DEVNULL,capture_output=True,text=True)
 summaries.append(p.stdout.strip());m=re.search(r'\tstack=([0-9+ ]+)',p.stdout);stack=m.group(1).strip() if m else x.get('stack_recorded','');depth=sum(map(int,re.findall(r'\d+',stack))) if stack else None
 rows[k]=dict(x,app=json.loads(x['context'])['app'] if 'context' in x else x['app'],retained_stack=stack,retained_frame=depth,vlog=p.stdout.strip())
(R/'accepted-inventory.json').write_text(json.dumps(rows,indent=2)+'\n');(R/'retained-vlog.tsv').write_text('\n'.join(summaries)+'\n')
b=json.loads(Path('/workspaces/kprog-raw/aframe161/before.json').read_text());selected=sorted(k for k,x in rows.items() if x['retained_frame'] is not None and x['retained_frame']>=400)
b.update(time=datetime.datetime.now(datetime.timezone.utc).isoformat(),selected=selected,previous={k:rows[k] for k in selected},retained_acceptances=sorted(rows))
(R/'before.json').write_text(json.dumps(b,indent=2)+'\n');(R/'requests.tsv').write_text(''.join(b['requests'][k]+'\n' for k in selected));(R/'scan.done').write_text('complete\n')
print('inventory',len(rows),'selected',len(selected),'missing depth',sum(x['retained_frame'] is None for x in rows.values()),'apps',dict(collections.Counter(rows[k]['app'] for k in selected)),flush=True)
for k in selected:print(k.split('-post-')[-1],rows[k]['app'],rows[k]['retained_stack'])
