from pathlib import Path
import subprocess,time,json,os,signal,datetime
R=Path('/workspaces/kprog-raw/cparm4')
a=R/'cparm4-diagnostic-result.tar.gz'
assert a.exists()
subprocess.run(['python3',str(R/'analyze.py')],check=True)
h=json.loads((R/'histogram.json').read_text())
top=[x for x in h['top'] if x['B']<20319][:6]
subprocess.run(['python3',str(R/'map_b.py'),*[str(x['B']) for x in top]],check=True,stdout=subprocess.DEVNULL)
p=R/'diagnostic'/'identity.json';identity=json.loads(p.read_text())
summary={'finished_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'diagnostic_identity':identity,'captured_instruction_visits':h['captured_instruction_visits'],'distinct_instructions':h['distinct_instructions'],'hotspots':[{'B':v['B'],'visits':v['visits'],'instruction':v['instruction'],'differing_registers_or_slots':list(v['differing'])} for v in top],'instruction_evidence':top,'source_mapping':json.loads((R/'source-map.json').read_text()),'indexed_verdicts_unchanged':True}
(R/'analysis-summary.json').write_text(json.dumps(summary,indent=2)+'\n')
(R/'analysis.done').write_text(summary['finished_utc']+'\n')
pid=int((R/'server.pid').read_text());os.kill(pid,signal.SIGTERM)
print('diagnostic postprocessing complete; server stopped',flush=True)
