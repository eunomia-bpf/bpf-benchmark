"""Compare both metadata entry forms on the retained real request envelopes."""
from pathlib import Path
import ast, gzip, hashlib, importlib.util, json, subprocess, sys
ROOT=Path('/workspaces/repository');HERE=Path(__file__).resolve().parent
sys.dont_write_bytecode=True
sys.path.insert(0,str(ROOT/"kprog"))
spec=importlib.util.spec_from_file_location('service_under_check',ROOT/'kprog/trusted_service.py')
module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
old=subprocess.check_output(['git','show','f2ffbd22beadc0efcd62b75cd024f8b5a53828c3:kprog/trusted_service.py'],text=True)
node=next(n for n in ast.parse(old).body if isinstance(n,ast.FunctionDef) and n.name=='normalize')
namespace={k:getattr(module,k) for k in ['SHAPE','SECTIONS','u32','elf_symbol','declarations']}
exec(compile(ast.Module(body=[node],type_ignores=[]),'original-normalize','exec'),namespace)
with gzip.open('/workspaces/kprog-raw/perf/post-verdict-20261130/generation-comparison-corrected-20261130/comparison.json.gz','rt') as f:report=json.load(f)
counts=dict(registered_unchanged=0,post_equals_registered_view=0,same_input_errors=0,missing_envelope=0)
for h in report['historical']:
 path=Path(h.get('cache_file','/var/tmp/kprog-tmp/perf/generation-comparison-corrected-20261130/historical-'+h['app']+'.json.gz'))
 if path.suffix=='.gz':
  with gzip.open(path,'rt') as f:data=json.load(f)
 else:data=json.loads(path.read_text())
 for row in data['rows']:
  if not all(k in row for k in ['kernel.metadata.json','kernel.facts.json']):counts['missing_envelope']+=1;continue
  envelope,actual=row['kernel.metadata.json'],row['kernel.facts.json']
  try:expected=namespace['normalize'](envelope,actual)
  except Exception as old_error:
   try:module.normalize(envelope,actual)
   except Exception as new_error:assert type(new_error)==type(old_error) and str(new_error)==str(old_error)
   else:raise AssertionError('Original input error disappeared')
   counts['same_input_errors']+=1;continue
  result=module.normalize(envelope,actual);assert result==expected,(h['app'],row['request_id'])
  counts['registered_unchanged']+=1
  assert module.normalize(result)==result,(h['app'],row['request_id'])
  counts['post_equals_registered_view']+=1
paths=['kprog/trusted_generation.py','kprog/trusted_service.py','kprog/x86/trusted_specializer.py','kprog/arm64/trusted_specializer.py','kprog/libnativeloader/package_service.py','kprog/results/five-step-selftests-20261130/submit.py']
for p in paths:ast.parse((ROOT/p).read_text())
receipt=dict(baseline_source_commit='f2ffbd22beadc0efcd62b75cd024f8b5a53828c3',baseline_source_sha256=hashlib.sha256(old.encode()).hexdigest(),counts=counts,python_sources_parsed=len(paths),source_sha256={p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in paths},scope='Actual retained kernel request metadata, not synthetic map shapes. Legacy registered normalization equality and identical flat post view; no guest, B load, native execution, timing or full generation acceptance.')
(HERE/'one-generation-normalization.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt))
