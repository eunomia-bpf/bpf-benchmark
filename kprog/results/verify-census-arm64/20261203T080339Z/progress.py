from pathlib import Path
import subprocess,json,collections
R=Path('/workspaces/kprog-raw');P=R/'acensus15'
for post in ['post-MopIOX','post-bbLKpz']:
 ps=list((P/'gen').glob('*-'+post+'/gen.json'))
 print(post,[(json.loads(p.read_text()).get('status'),json.loads(p.read_text()).get('source_commit_end')) for p in ps])
for task in ['acensus15','acensus16']:
 p=R/task/('generate.log' if task=='acensus15' else 'generate-extra.log');print(task,p.read_text()[-700:])
out=subprocess.check_output(['ps','-eo','pid,ppid,pgid,stat,rss,args'],text=True)
lines=[l.split(None,5) for l in out.splitlines()[1:]]
groups={619769,1543050,int((R/'acensus16/generate-extra.pid').read_text())}
print('CENSUS_RSS_KIB',sum(int(l[4]) for l in lines if len(l)==6 and int(l[2]) in groups))
print('GENERATION_PROCESSES',sum('generate-post' in l[5] for l in lines if len(l)==6 and int(l[2]) in groups))
print('RESULT_BATCHES',len(list((R/'acensus2').glob('batch*.collected'))))
