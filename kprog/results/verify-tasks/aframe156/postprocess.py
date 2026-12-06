from pathlib import Path
import subprocess,time,json
r=Path('/workspaces/kprog-raw/aframe156')
a=r/'aframe156-diagnostic-result.tar.gz'
limit=time.monotonic()+1500
while not a.exists():
 if time.monotonic()>limit:raise SystemExit('archive not received within 25 minutes')
 time.sleep(2)
for name in ['analyze.py','trace_store_states.py']:
 subprocess.run(['python3',str(r/name)],check=True,stdin=subprocess.DEVNULL)
h=json.loads((r/'histogram.json').read_text())
s=json.loads((r/'store-states.json').read_text())
e=json.loads((r/'instruction-evidence.json').read_text())
e['status']='diagnostic state histogram complete'
e['histogram_neighborhood']=[11020,11199]
e['captured_instruction_visits']=h['captured_instruction_visits']
e['distinct_instructions']=h['distinct_instructions']
e['hot_instructions']=[{'B':v['B'],'visits':v['visits'],'instruction':v['instruction']} for v in h['top'][:12]]
e['neighborhood']=[{'B':v['B'],'visits':v['visits'],'distinct_state_lines':v['distinct_state_lines'],'field_alternatives':{k:len(w) for k,w in v['fields'].items()}} for v in s['instructions']]
(r/'instruction-evidence.json').write_text(json.dumps(e,indent=2)+'\n')
(r/'postprocess.done').write_text(time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime())+'\n')
print('diagnostic histogram complete',flush=True)
