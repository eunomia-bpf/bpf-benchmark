from pathlib import Path
import subprocess,time,json,gzip,traceback,datetime
R=Path('/workspaces/kprog-raw/agenerr128')
try:
 deadline=time.time()+1500
 while not (R/'agenerr128-diagnostic-result.tar.gz').exists():
  if time.time()>deadline:raise TimeoutError('diagnostic archive not received; inspect relay and Spark run.log')
  time.sleep(3)
 with (R/'postprocess-detail.log').open('w') as f:subprocess.run(['python3',str(R/'analyze.py')],stdin=subprocess.DEVNULL,stdout=f,stderr=subprocess.STDOUT,check=True)
 h=json.loads((R/'histogram.json').read_text());mp=json.load(gzip.open('/workspaces/kprog-raw/agenerr126/B-mapping.json.gz','rt'))['mapping']
 top=h['top'][:12]
 for v in top:
  v.pop('sample_states',None);v['source_mapping']=mp.get(str(v['B']))
 evidence=dict(source_commit='8223ea2e2ddcc20b39c2e8b45f7303258dae3da3',request='arm64_qemu_corpus_19700101_000002_713901-post-xKDiTz',indexed_verdict='refused',indexed_processed=16777217,indexed_first_instruction=32955,diagnostic_only=True,captured_instruction_visits=h['captured_instruction_visits'],distinct_instructions=h['distinct_instructions'],hotspots=top,identity=json.loads((R/'diagnostic/identity.json').read_text()))
 (R/'instruction-evidence.json').write_text(json.dumps(evidence,indent=2)+'\n');(R/'analysis.done').write_text(datetime.datetime.now(datetime.timezone.utc).isoformat()+'\n')
except Exception:(R/'analysis.error').write_text(traceback.format_exc())
