"""Exercise completion subprocesses with retained bytes and an isolated fixture index."""
import ast
import csv
import importlib.util
import json
from pathlib import Path
import subprocess

RAW=Path('/workspaces/kprog-raw/cxa-completion')
source=Path('/workspaces/kprog-raw/cxa-argindex/observe.py')
ast.parse(source.read_text())
spec=importlib.util.spec_from_file_location('completion_observer',source)
module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
fixture=RAW/'indexed-boundary-check2';fixture.mkdir()
module.RAW=fixture;module.REQUIRED_INDEX=fixture/'fixture-index.tsv'
reference=json.loads(Path('/workspaces/kprog-raw/cxa-argindex/accepted-control.json').read_text())['retained']
key='fixture-post-one';row=['fixture','','post-one']
context=json.loads(reference['context']);context['request']=key
(fixture/(key+'.context.json')).write_text(json.dumps(context))
obj=fixture/'gen'/key/'trusted_arm64.bpf.o';obj.parent.mkdir(parents=True)
original=Path('/workspaces/kprog-raw/cxa-argindex/gen/arm64_qemu_corpus_19700101_000002_713901-post-1DUesK/trusted_arm64.bpf.o')
if original.exists():obj.symlink_to(original)
else:Path(str(obj)+'.zst').symlink_to(str(original)+'.zst')
(fixture/'land.py').write_text('from pathlib import Path\nimport json\np=Path(__file__).parent\nwith (p/"landing-calls.jsonl").open("a") as f:f.write("1\\n")\n(p/"landing.json").write_text(json.dumps({"landed_commit":"fixture-commit"}))\n')
(fixture/'harvest.py').write_text('from pathlib import Path\nimport json,sys\np=Path(__file__).parent\nwith (p/"harvest-calls.jsonl").open("a") as f:f.write(sys.argv[1]+"\\n")\n(p/(sys.argv[1]+".harvest.json")).write_text(json.dumps({"records":[{"verdict":"accepted"},{"verdict":"accepted"}]}))\n')
module.finish_accepted(row)
assert not (fixture/'landing.json').exists()
assert 'Linux 6.19.6 validation pending' in (fixture/'observations.jsonl').read_text()
with module.REQUIRED_INDEX.open('w') as stream:
    writer=csv.DictWriter(stream,fieldnames=module.vindex.FIELDS,delimiter='\t');writer.writeheader()
    writer.writerow({field:reference[field] for field in module.vindex.FIELDS})
module.finish_accepted(row)
module.finish_accepted(row)
assert (fixture/'landing-calls.jsonl').read_text().splitlines()==['1']
assert (fixture/'harvest-calls.jsonl').read_text().splitlines()==['post-one','post-one']
(fixture/'accepted-control.json').write_text(json.dumps({'request':'fixture-post-control'}))
module.finish_accepted(['fixture','','post-control'])
assert len((fixture/'harvest-calls.jsonl').read_text().splitlines())==2
failed=RAW/'indexed-failure-check2';failed.mkdir();module.RAW=failed
(failed/(key+'.context.json')).write_text(json.dumps(context))
obj=failed/'gen'/key/'trusted_arm64.bpf.o';obj.parent.mkdir(parents=True)
if original.exists():obj.symlink_to(original)
else:Path(str(obj)+'.zst').symlink_to(str(original)+'.zst')
(failed/'land.py').write_text('raise SystemExit(6)\n')
try:module.finish_accepted(row)
except subprocess.CalledProcessError as error:assert error.returncode==6
else:raise AssertionError('landing failure was hidden')
assert not (failed/'post-one.harvest.log').exists()
result=dict(syntax='passed',missing_requested_kernel_observation_retains_acceptance='passed',
            landing_runs_once='passed',each_named_acceptance_reaches_harvest='passed',
            accepted_control_reuses_retained_verdict='passed',landing_failure_propagates='passed',
            guest_loads=0,live_index_writes=0,
            fixture_scope='Retained 7.0 bytes and context exercise an isolated fixture index; no Linux 6.19.6 result is produced.')
(RAW/'indexed-completion-check.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(result))
