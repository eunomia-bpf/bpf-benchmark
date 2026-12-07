import json,subprocess,os
from pathlib import Path
R=Path('/workspaces/kprog-raw/vfhist3');a=json.loads((R/'inventory.json').read_text());src=Path('/workspaces/repository/kprog/results/verify-baseline-20261202/requests.tsv');rm={l.split('\t')[2]:l for l in src.read_text().splitlines()};chosen=[x for x in a if x['status']=='needs-refresh' and x['latest_indexed']['task']!='xtable4'];(R/'requests.tsv').write_text('\n'.join(rm[x['post']] for x in chosen)+'\n')
jobs=[]
for i in range(3):
 req=R/f'requests-{i}.tsv';req.write_text('\n'.join(rm[x['post']] for x in chosen[i::3])+'\n');script=R/f'generate-{i}.sh';script.write_text(f'''#!/bin/bash
ulimit -v 6291456
taskset -c 8-19 python3 /var/tmp/kprog-worktrees/kprog-vfhist3/kprog/verify/gen.py {req} {R}/gen /var/tmp/kprog-tmp/vfhist3/{i} 1
printf '%s\\n' "$?" > {R}/generate-{i}.exit
''');log=(R/f'generate-{i}.log').open('w');p=subprocess.Popen(['setsid','nohup','bash',str(script)],stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT,start_new_session=False);jobs.append(dict(pid=p.pid,requests=[x['key'] for x in chosen[i::3]],log=str(R/f'generate-{i}.log')))
(R/'jobs.json').write_text(json.dumps(jobs,indent=2));print('generation started',len(chosen),'requests',','.join(str(j['pid']) for j in jobs))
