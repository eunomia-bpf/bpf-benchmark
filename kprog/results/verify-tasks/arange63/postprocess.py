from pathlib import Path
import subprocess,time,json,os,signal,datetime
R=Path('/workspaces/kprog-raw/arange63')
while not (R/'arange63-diagnostic-result.tar.gz').exists():time.sleep(5)
subprocess.run(['python3',str(R/'analyze.py')],check=True)
h=json.loads((R/'histogram.json').read_text())
top=[x for x in h['top'] if x['B']<195231][:6]
subprocess.run(['python3',str(R/'map_b.py'),*[str(x['B']) for x in top]],check=True,stdout=(R/'map-source.log').open('w'))
identity=json.loads((R/'diagnostic/identity.json').read_text())
summary={'finished_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'diagnostic_identity':identity,'captured_instruction_visits':h['captured_instruction_visits'],'distinct_instructions':h['distinct_instructions'],'hotspots':[{'B':v['B'],'visits':v['visits'],'instruction':v['instruction'],'differing_registers_or_slots':list(v['differing'])} for v in top],'source_mapping':json.loads((R/'source-map.json').read_text()),'indexed_verdicts_unchanged':True}
(R/'analysis-summary.json').write_text(json.dumps(summary,indent=2)+chr(10))
evidence={'request':'arm64_qemu_corpus_19700101_000003_665543-post-3JT6pR','diagnostic_only':True,'hotspots':[{k:v for k,v in x.items() if k!='sample_states'} for x in top],'source_mapping':summary['source_mapping']}
(R/'instruction-evidence.json').write_text(json.dumps(evidence,indent=2)+chr(10))
(R/'analysis.done').write_text(summary['finished_utc']+chr(10))
os.kill(int((R/'server.pid').read_text()),signal.SIGTERM)
print('diagnostic postprocessing complete; server stopped',flush=True)
