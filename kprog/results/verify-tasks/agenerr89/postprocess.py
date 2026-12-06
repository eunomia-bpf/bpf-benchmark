from pathlib import Path
import subprocess,sys,json,hashlib,gzip,re,shutil
R=Path('/workspaces/kprog-raw/agenerr89')
subprocess.run([sys.executable,str(R/'analyze.py')],check=True)
actual=json.loads((R/'diagnostic/identity.json').read_text());expected=json.loads((R/'expected-identity.json').read_text());assert all(actual[k]==expected[k] for k in ('source_commit','verify_b_sha256','Image_sha256'))
h=json.loads((R/'histogram.json').read_text());mapped={v['B']:v for v in json.loads((R/'source-map-all.json').read_text())}
top=[]
for v in h['top'][:12]:
 m=mapped[v['B']];top.append(dict(B=v['B'],visits=v['visits'],instruction=v['instruction'],line=m['line'],file=m['file'],P=m.get('P'),differing=v['differing']))
report=dict(diagnostic_only=True,indexed_verdict_unchanged=True,request='post-xKDiTz',source_commit='2d172060eccb4af374319e9dd3e4f1ee3e17cb76',captured_instruction_visits=h['captured_instruction_visits'],distinct_instructions=h['distinct_instructions'],top=top)
(R/'analysis-summary.json').write_text(json.dumps(report,indent=2)+'\n')
(R/'analysis.done').write_text('complete\n')
print('mapped diagnostic sites',len(top))
for v in top[:5]:print('B'+str(v['B']),'visits',v['visits'],'P',v['P'])
