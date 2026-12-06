from pathlib import Path
import json,re,datetime
raw=Path('/workspaces/kprog-raw/aframe179');out={}
status=dict(l.split('\t') for l in (raw/'phases.tsv').read_text().splitlines())
for phase in ['state-simplify','promotion']:
 t=raw/(phase+'.time');l=raw/(phase+'.log');s=t.read_text() if t.exists() else '';passes=[x for x in l.read_text().splitlines() if x.startswith('Running pass:')] if l.exists() else []
 m=re.search(r'Maximum resident set size \(kbytes\): (\d+)',s);e=re.search(r'Elapsed \(wall clock\) time \(h:mm:ss or m:ss\): (\S+)',s);sig=re.search(r'Command terminated by signal (\d+)',s)
 out[phase]=dict(returncode=int(status[phase]) if phase in status else None,maximum_resident_kib=int(m[1]) if m else None,elapsed=e[1] if e else None,termination_signal=int(sig[1]) if sig else None,last_pass=passes[-1] if passes else None)
result=dict(snapshot_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),request='post-5VMIVk',source_commit='465f9495fad3d0695068ef58c4e1bc99cd1cd365',input='/var/tmp/kprog-tmp/aframe176/sliced.bc',address_space_limit_kib=6291456,phases=out)
(raw/'state-measurements.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))
