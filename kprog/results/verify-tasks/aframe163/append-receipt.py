from pathlib import Path
import csv,json,subprocess,re
R=Path('/workspaces/kprog-raw/aframe163');T=Path('/workspaces/.agent-state/kprog-lanes/coordinator/tools');b=json.loads((R/'before.json').read_text());inv=json.loads((R/'accepted-inventory.json').read_text())
x=next(x for x in csv.DictReader(open('/workspaces/repository/kprog/results/verify-tasks/aplimit2/programs.tsv'),delimiter='\t') if 'X3m69G' in x['request']);ctx=json.loads(Path('/workspaces/kprog-raw/aplimit1/contexts/'+x['request']+'.json').read_text());summary=subprocess.check_output(['python3',str(T/'vlog.py'),x['log']],stdin=subprocess.DEVNULL,text=True);stack=re.search(r'\tstack=([0-9+ ]+)',summary).group(1).strip()
k=x['request'];row=dict(x,verdict='accepted',object=x['B'],context=json.dumps(ctx),origin='aplimit2 receipt with indexed cross-request equivalent B',retained_stack=stack,retained_frame=sum(map(int,re.findall(r'\d+',stack))),vlog=summary.strip());inv[k]=row;b['retained_acceptances']=sorted(inv)
if row['retained_frame']>=400:b['selected'].append(k);b['previous'][k]=row
(R/'accepted-inventory.json').write_text(json.dumps(inv,indent=2)+'\n');(R/'before.json').write_text(json.dumps(b,indent=2)+'\n');(R/'requests-extra.tsv').write_text(b['requests'][k]+'\n');(R/'retained-vlog.tsv').open('a').write(summary)
print('receipt-only request',x['post'],'stack',stack,'accepted inventory',len(inv),'selected',len(b['selected']))
