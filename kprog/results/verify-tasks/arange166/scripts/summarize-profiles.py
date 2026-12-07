from pathlib import Path
import json,time
R=Path('/workspaces/kprog-raw/arange166');summary=[]
for d in sorted((R/'profiles').iterdir()):
 rows=[]
 for f in d.glob('*.json'):
  x=json.loads(f.read_text());log=f.with_suffix('.log');events=[]
  if log.exists():
   for line in log.read_text().splitlines():
    try:t,event=line.split(' ',1);events.append((float(t),event))
    except ValueError:pass
  gaps=[{'seconds':round(b[0]-a[0],3),'event':a[1]} for a,b in zip(events,events[1:])]
  elapsed=x.get('seconds',time.time()-x['started'])
  if x['state']=='running' and events:gaps.append({'seconds':round(elapsed-events[-1][0],3),'event':events[-1][1],'ongoing':True})
  rows.append({'pid':x['pid'],'state':x['state'],'seconds':round(elapsed,3),'command':x['command'],'largest_event_gap':max(gaps,key=lambda x:x['seconds']) if gaps else None})
 summary.append({'request':d.name,'opt_processes':rows})
(R/'stage-evidence.json').write_text(json.dumps({'snapshot_utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),'note':'Time gaps are intervals between timestamped pass-manager events, not exclusive pass timings. Active intervals and unfinished whole-stage times are lower bounds.','requests':summary},indent=2)+'\n')
for x in summary:
 top=sorted(x['opt_processes'],key=lambda y:y['seconds'],reverse=True)[:1]
 for t in top:print(x['request'],t['state'],round(t['seconds'],1),'s',str(t['largest_event_gap'])[:200])
