"""Attribute the closed Cilium failure and inspect canonical LTO input roots."""
from pathlib import Path
from elftools.elf.elffile import ELFFile
import datetime
import hashlib
import importlib.util
import json
import os
import re
import subprocess

ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
OLD = ROOT/'kprog/results/arm64-cilium-loadtime-20261129/review.py'
spec = importlib.util.spec_from_file_location('cilium_previous_reader', OLD)
reader = importlib.util.module_from_spec(spec)
spec.loader.exec_module(reader)


def case(run):
    app = json.loads((run/'details/apps/cilium__agent.json').read_text())
    phases = {}
    for phase in ['baseline', 'post_rejit']:
        path = run/'details/shim-logs'/('cilium__agent.'+phase+'.log')
        text = path.read_text()
        parsed = reader.calls(text)
        installed = [r for r in parsed['completed'] if 'replacement_seconds' in r]
        phases[phase] = dict(source=str(path), records=parsed,
            replacement_union=reader.interval_union([(r['start_seconds'],r['end_seconds']) for r in installed]),
            replacement_span=(max(r['end_seconds'] for r in installed)-min(r['start_seconds'] for r in installed)) if installed else None,
            timing_lines=[line for line in text.splitlines() if 'timing' in line.lower()])
    events, templates = [], []
    for line in app['error'].splitlines():
        clock = re.search(r'time=1970-01-01T(\d+):(\d+):([\d.]+)Z',line)
        if not clock:
            continue
        h,m,s = map(float,clock.groups())
        name = re.search(r'msg="([^"]*)"',line)
        if name and name[1] in ['Create endpoint request','Waiting for endpoint to be generated',
                               'Reloaded endpoint BPF program','Creation of endpoint failed']:
            events.append(dict(name=name[1],wall_seconds=h*3600+m*60+s,raw=line))
        match = re.search(r'file-path=(\S+) BPFCompilationTime=([\d.]+)s',line)
        if match:
            templates.append(dict(file=match[1],seconds=float(match[2]),raw=line))
    return dict(run=str(run),status=app['status'],error=app['error'],post_present=app['post_rejit'] is not None,
        phases=phases,application_events=events,application_template_compiles=templates)


def inventory(path):
    with path.open('rb') as stream:
        data = ELFFile(stream).get_section_by_name('.llvmbc').data()
    result = subprocess.run(['llvm-dis-18','-o','-','-'],input=data,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
    result.check_returncode()
    text = result.stdout.decode()
    functions = sorted(set(re.findall(r'^define\b[^\n]*@([^ (]+)\(',text,re.M)))
    roots = [line for line in text.splitlines() if 'llvm.compiler.used' in line or 'llvm.used' in line]
    global_function_refs = []
    for line in text.splitlines():
        if not line.startswith('@'):
            continue
        refs = sorted(set(re.findall(r'@([^ ,\[\]()]+)',line)) & set(functions))
        if refs:
            global_function_refs.append(dict(raw=line,functions=refs))
    return dict(source=str(path),source_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
        ir_sha256=hashlib.sha256(data).hexdigest(),function_definitions=functions,
        used_retention_lines=roots,global_function_references=global_function_refs,
        llvm_dis_returncode=result.returncode,llvm_dis_stderr=result.stderr.decode())


def main():
    os.sched_setaffinity(0,{16,18})
    old_controller = json.loads((ROOT/'kprog/results/native-local-data-20261128/tetragon-map-identity-20261129-check/controller.json').read_text())
    old_run = next(r['run'] for r in old_controller['checks'] if r['app']=='cilium/agent')
    current_run = ROOT/'corpus/results/arm64_qemu_corpus_19700101_000015_314828'
    old, current = case(Path(old_run)), case(current_run)
    modules = [inventory(ROOT/'vendor/build/native-bpf/arm64/stage/cilium'/name)
               for name in ['bpf_lxc.native.o','bpf_host.native.o']]
    result = dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
        revision=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),
        old_image='83f826c39859',current_image='a44a4db14940',before=old,after=current,modules=modules,
        limits=[
            'Inclusive shim intervals contain original JIT and every native stage; the current records contain no timing-stage lines. Queue/compile/link/upload shares are not assigned.',
            'Application wall events and shim monotonic events are retained separately; no cross-clock subtraction.',
            'Application BPF-template compilation is separate from native LTO.',
            'Unfinished loads have no inferred end or duration; cleanup/reporting can follow the endpoint timer expiration.',
            'Canonical input IR inventory is not an observation of which functions the optimizer processed. Retention-list hypothesis must follow actual roots and measured compiler behavior.',
            'Neither a compiler performance defect nor a fix is established by this failure alone. No benchmark timeout/setting or compiler flag changes.'])
    with (HERE/'cilium-timeout-review.json').open('x') as stream:
        stream.write(json.dumps(result,indent=2)+'\n')
    print(json.dumps(dict(cases=[dict(image=image,status=data['status'],
        installs=data['phases']['post_rejit']['records']['replacements'],
        failed=len(data['phases']['post_rejit']['records']['errors']),
        unfinished=len(data['phases']['post_rejit']['records']['unfinished']),
        union=data['phases']['post_rejit']['replacement_union']['seconds'],
        span=data['phases']['post_rejit']['replacement_span']) for image,data in [('83f',old),('a44',current)]],
        modules=[dict(name=Path(m['source']).name,functions=len(m['function_definitions']),used_lines=len(m['used_retention_lines'])) for m in modules])))


if __name__ == '__main__':
    main()
