from pathlib import Path
import subprocess,json,datetime,os,signal
R=Path('/workspaces/kprog-raw/agenerr78')
subprocess.run(['python3',str(R/'analyze.py')],check=True,stdin=subprocess.DEVNULL)
subprocess.run(['python3',str(R/'map_b.py')],check=True,stdin=subprocess.DEVNULL)
h=json.loads((R/'histogram.json').read_text())
s={'finished_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'identity':json.loads((R/'diagnostic/identity.json').read_text()),'captured_instruction_visits':h['captured_instruction_visits'],'distinct_instructions':h['distinct_instructions'],'hotspots':[{'B':x['B'],'visits':x['visits'],'differing':list(x['differing'])} for x in h['top'][:12]],'source_mapping':json.loads((R/'source-map.json').read_text()),'regions_128':h['regions_128'],'target_window':[{'B':x['B'],'visits':x['visits'],'instruction':x['instruction'],'differing':x['differing']} for x in h['top'] if 20535<=x['B']<=20558],'indexed_verdict_unchanged':True}
(R/'analysis-summary.json').write_text(json.dumps(s,indent=2)+'\n')
(R/'analysis.done').write_text(s['finished_utc']+'\n')
print('summary ready',flush=True)
os.kill(int((R/'server.pid').read_text()),signal.SIGTERM)
print('analysis complete; transfer server stopped',flush=True)
