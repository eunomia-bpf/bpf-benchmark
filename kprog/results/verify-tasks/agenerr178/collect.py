from pathlib import Path
import json,time,subprocess,sys,os,signal
R=Path('/workspaces/kprog-raw/agenerr178')
while not (R/'agenerr178-diagnostic-result.tar.gz').exists():time.sleep(5)
with (R/'analysis.log').open('w') as f:
 subprocess.run([sys.executable,str(R/'analyze.py')],stdout=f,stderr=subprocess.STDOUT,stdin=subprocess.DEVNULL,check=True)
sys.path.insert(0,str(R))
import map_candidate
h=json.loads((R/'histogram.json').read_text())
evidence={'source_commit':'b3393e6e3c44a7f5412fffd1a143564f5d47b17d','request':'arm64_qemu_corpus_19700101_000002_713901-post-xKDiTz','indexed_verdict_unchanged':True,'captured_instruction_visits':h['captured_instruction_visits'],'top':[]}
for v in h['top']:
 v['location']=map_candidate.location(v['B']);evidence['top'].append(v)
(R/'instruction-evidence.json').write_text(json.dumps(evidence,indent=2)+'\n')
with (R/'heads-analysis.log').open('w') as f:
 subprocess.run([sys.executable,str(R/'analyze-heads.py')],stdout=f,stderr=subprocess.STDOUT,stdin=subprocess.DEVNULL,check=True)
(R/'collection.done').write_text('analysis complete\n')
pid=int((R/'server.pid').read_text());os.kill(pid,signal.SIGTERM)
