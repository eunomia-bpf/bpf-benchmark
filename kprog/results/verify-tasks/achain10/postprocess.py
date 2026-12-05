from pathlib import Path
import subprocess,json,os,signal,datetime
R=Path('/workspaces/kprog-raw/achain10')
assert (R/'achain10-diagnostic-result.tar.gz').exists()
subprocess.run(['python3',str(R/'analyze.py')],check=True)
h=json.loads((R/'histogram.json').read_text());top=h['top'][:12]
subprocess.run(['python3',str(R/'map_b.py'),*[str(x['B']) for x in top]],check=True)
maps={v['B']:v for v in json.loads((R/'source-map.json').read_text())}
summary={'captured_instruction_visits':h['captured_instruction_visits'],'distinct_instructions':h['distinct_instructions'],'top':[{k:v for k,v in x.items() if k!='sample_states'}|{'mapping':maps[x['B']]} for x in top]}
(R/'analysis-summary.json').write_text(json.dumps(summary,indent=2)+chr(10))
(R/'analysis.done').write_text(datetime.datetime.now(datetime.timezone.utc).isoformat()+chr(10))
os.kill(int((R/'server.pid').read_text()),signal.SIGTERM)
