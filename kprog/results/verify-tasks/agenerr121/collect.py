from pathlib import Path
import tarfile,json,bisect,hashlib
R=Path('/workspaces/kprog-raw/agenerr121');D=R/'diagnostic';D.mkdir(exist_ok=True)
a=R/'agenerr121-diagnostic-result.tar.gz'
assert a.is_file(), 'Diagnostic archive has not arrived; read the relay result and Spark run.log without starting another capture.'
with tarfile.open(a) as t:
 for m in t:
  assert m.isfile() and '/' not in m.name and m.name not in {'.','..'}
  (D/m.name).write_bytes(t.extractfile(m).read())
identity=json.loads((D/'identity.json').read_text());assert identity['source_commit']=='5a67c1f398906cf199b988526b59f1ca42eabcc8'
assert identity['Image_sha256']=='0977c4b227eaacd85b5a1b58f7eb586d2858670210a1485831e374e806887265'
assert identity['verify_b_sha256']=='3f6f5697d60044a7aeefc7112d588ad3683fb0194050c7e54616c12ef18c7b8c'
h=json.loads((D/'histogram.json').read_text());m=json.loads((R/'B-to-P.json').read_text())
for v in h['top']:
 n=v['B'];sec='kprobe/trusted' if n<m['main_instructions'] else '.text';rel=n if sec!='.text' else n-m['main_instructions'];rows=m['sections'][sec];idx=bisect.bisect_right([r['B'] for r in rows],rel)-1
 v['source']=dict(rows[idx],section=sec) if idx>=0 else None
(R/'diagnostic-summary.json').write_text(json.dumps(h,indent=2)+'\n')
print('diagnostic-only visits',h['captured_instruction_visits'],'distinct',h['distinct_instructions'])
for v in h['top'][:8]: print('B'+str(v['B']),'visits',v['visits'],'P',v['source'].get('P') if v['source'] else None)
print('Indexed first verdict remains unchanged. Transfer server PID is recorded in server.pid; stop only after checking its command line.')
