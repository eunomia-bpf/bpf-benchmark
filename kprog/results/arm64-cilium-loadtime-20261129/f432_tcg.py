"""Attribute the current ordinary TCG endpoint failure using retained records and binary."""
from pathlib import Path
import datetime
import filecmp
import importlib.util
import json
import os
import re
import resource
import subprocess

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
spec=importlib.util.spec_from_file_location('retained_loads',HERE/'review.py')
loader=importlib.util.module_from_spec(spec);spec.loader.exec_module(loader)
CASE=ROOT/'corpus/results/arm64_qemu_corpus_19700101_000014_969401'


def main():
    os.sched_setaffinity(0,{16,18});resource.setrlimit(resource.RLIMIT_AS,(48*1024**3,48*1024**3))
    app=json.loads((CASE/'details/apps/cilium__agent.json').read_text())
    native=loader.calls((CASE/'details/shim-logs/cilium__agent.post_rejit.log').read_text())
    baseline=loader.calls((CASE/'details/shim-logs/cilium__agent.baseline.log').read_text())
    installed=[c for c in native['completed'] if 'replacement_line' in c]
    union=loader.interval_union([(c['start_seconds'],c['end_seconds']) for c in installed])
    events=[];templates=[]
    for line in app['error'].splitlines():
        clock=re.search(r'time=1970-01-01T(\d+):(\d+):([\d.]+)Z',line)
        if not clock:
            continue
        h,m,s=map(float,clock.groups());seconds=h*3600+m*60+s
        for name in ['Create endpoint request','Waiting for endpoint to be generated','Reloaded endpoint BPF program','Removed endpoint','Creation of endpoint failed']:
            if 'msg="'+name+'"' in line:
                events.append(dict(name=name,wall_seconds=seconds,line=line))
        match=re.search(r'file-path=(\S+) BPFCompilationTime=([\d.]+)s',line)
        if match:
            templates.append(dict(file=match[1],seconds=float(match[2]),end_wall_seconds=seconds,line=line))
    binary=ROOT/'vendor/build/arm64/cilium/bin/cilium-agent'
    activated=ROOT/'.cache/qemu-arm64-root/usr/local/bin/cilium-agent'
    equal=filecmp.cmp(binary,activated,shallow=False)
    command=['go','tool','objdump','-s',r'github.com/cilium/cilium/pkg/endpoint\.\(\*Endpoint\)\.WaitForFirstRegeneration$',str(binary)]
    dis=subprocess.run(command,text=True,capture_output=True)
    (HERE/'f432-endpoint-wait.dis').write_text(dis.stdout);(HERE/'f432-endpoint-wait.stderr').write_text(dis.stderr);dis.check_returncode()
    lines=dis.stdout.splitlines();call=next(i for i,line in enumerate(lines) if 'CALL context.WithTimeout(SB)' in line)
    # Go ARM64 ABI passes duration in R2 after the two context-interface words.
    words=[];duration=0
    for line in lines[call-3:call]:
        match=re.search(r'0x[0-9a-f]+\s+([0-9a-f]{8})\s',line);assert match,line
        word=int(match[1],16);kind=word&0xff800000;assert word&31==2
        immediate=(word>>5)&0xffff;shift=((word>>21)&3)*16
        if kind==0xd2800000:
            duration=immediate<<shift
        elif kind==0xf2800000:
            duration=(duration&~(0xffff<<shift))|(immediate<<shift)
        else:
            raise ValueError(('Unexpected duration load instruction',line))
        words.append(dict(raw_line=line,word=word,immediate=immediate,shift=shift))
    def event(name):
        matches=[e for e in events if e['name']==name]
        if len(matches)!=1:
            raise ValueError((name,len(matches)))
        return matches[0]['wall_seconds']
    previous=json.loads((HERE/'review.json').read_text())['ordinary_tcg']
    result=dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),revision=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),case=str(CASE),image='f4324f7fb6b4',app_status=app['status'],native_phase_present=app['post_rejit'] is not None,native=native,baseline=baseline,completed_native_installations=len(installed),native_load_interval_union=union,native_load_span_seconds=max(c['end_seconds'] for c in installed)-min(c['start_seconds'] for c in installed),summed_inclusive_native_load_seconds=sum(c['inclusive_seconds'] for c in installed),application_events=events,application_template_compiles=templates,wait_to_reload_wall_seconds=event('Reloaded endpoint BPF program')-event('Waiting for endpoint to be generated'),wait_to_failure_message_wall_seconds=event('Creation of endpoint failed')-event('Waiting for endpoint to be generated'),endpoint_timeout_binary=dict(path=str(binary),activated_path=str(activated),all_bytes_equal=equal,command=command,returncode=dis.returncode,duration_instruction_words=words,timeout_ns=duration,timeout_seconds=duration/1e9),previous_43f=dict(image=previous['image'],completed_installations=previous['native']['replacements'],load_union=previous['native']['completed_replacement_union'],load_span_seconds=previous['native']['completed_replacement_elapsed_span_seconds'],unfinished=previous['native']['unfinished'],template_compiles=previous['application_bpf_template_compiles']),source_facts=dict(wait='pkg/endpoint/endpoint.go:2733 uses context.WithTimeout with EndpointGenerationTimeout',timeout='pkg/endpoint/bpf.go:46 defines330seconds; binary immediate above independently verifies it',error_reporting='pkg/endpoint/api/endpoint_api_manager.go:76 removes the endpoint before logging Creation of endpoint failed'),limits=['Program-load intervals include original JIT and all native stages; queue/compile/link/patch/upload partition requires separate stage records.','Application event intervals use one wall clock; shim intervals use monotonic time. No cross-clock subtraction or stage-share estimate is made.','Failure log follows endpoint removal, so its timestamp describes reporting after cleanup rather than exact timer expiration.','Earlier43f and currentf432 have different installed counts/context; interval changes alone establish no loading speedup.','Canonical binary byte equality with activated root binds the decoded330second constant; native app startup still failed.'])
    (HERE/'f432-tcg-review.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(dict(installed=len(installed),native_failures=len(native['errors']),unfinished=len(native['unfinished']),load_union_seconds=union['seconds'],load_span_seconds=result['native_load_span_seconds'],template_seconds=[t['seconds'] for t in templates],wait_to_reload_seconds=result['wait_to_reload_wall_seconds'],wait_to_failure_message_seconds=result['wait_to_failure_message_wall_seconds'],binary_timeout_seconds=duration/1e9,binary_matches_activated_root=equal),indent=2))


if __name__=='__main__':
    main()
