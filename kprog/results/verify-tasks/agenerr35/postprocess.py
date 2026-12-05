from pathlib import Path
import json,subprocess,sys
R=Path('/workspaces/kprog-raw/agenerr35')
subprocess.run([sys.executable,str(R/'analyze.py')],check=True,stdin=subprocess.DEVNULL)
h=json.loads((R/'histogram.json').read_text())
indices=list(dict.fromkeys(x['B'] for x in h['top']))
with (R/'map.log').open('w') as f:subprocess.run([sys.executable,str(R/'map_b.py'),*map(str,indices)],stdout=f,stderr=subprocess.STDOUT,check=True,stdin=subprocess.DEVNULL)
m={x['B']:x for x in json.loads((R/'source-map.json').read_text())}
e={'source_commit':'92f78b8dded06daef205c917cd2575bae89554f1','request':'post-BYpc61','diagnostic_only':True,'captured_instruction_visits':h['captured_instruction_visits'],'distinct_instructions':h['distinct_instructions'],'top':[]}
for t in h['top']:
 r=m[t['B']];e['top'].append({'B':t['B'],'visits':t['visits'],'instruction':t['instruction'],'generated_line':r['line'],'file':r['file'],'P':r.get('P'),'source':r['text'],'differing':t['differing'],'sample_states':t['sample_states'][:3]})
(R/'instruction-evidence.json').write_text(json.dumps(e,indent=2)+'\n')
(R/'analysis.done').write_text('complete\n')
for v in e['top'][:6]:print('B'+str(v['B']),'visits',v['visits'],'P',v['P'],'differing',','.join(v['differing']))
