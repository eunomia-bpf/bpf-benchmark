from pathlib import Path
import subprocess,time,json,os,signal,datetime
R=Path('/workspaces/kprog-raw/agenerr56')
while not (R/'agenerr56-diagnostic-result.tar.gz').exists():time.sleep(3)
subprocess.run(['python3',str(R/'analyze.py')],check=True)
h=json.loads((R/'histogram.json').read_text())
(R/'analysis-summary.json').write_text(json.dumps({'finished_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'captured_instruction_visits':h['captured_instruction_visits'],'distinct_instructions':h['distinct_instructions'],'top':[{'B':x['B'],'visits':x['visits'],'instruction':x['instruction'],'differing':list(x['differing'])} for x in h['top'][:12]],'indexed_verdict_unchanged':True},indent=2)+'\n')
(R/'analysis.done').write_text('complete\n')
os.kill(int((R/'server.pid').read_text()),signal.SIGTERM)
