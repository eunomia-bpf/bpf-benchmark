"""Record first observations of the prepared AArch64 word-copy artifacts."""
import csv, datetime, hashlib, importlib.util, json, os, subprocess, sys
from pathlib import Path
sys.path.insert(0,'/workspaces/.agent-state/kprog-lanes/coordinator/tools')
import vindex
RAW=Path('/workspaces/kprog-raw/cxa-argindex');ROOT=Path('/workspaces/repository');TASK='cxa-argindex'
def record(stage,**data):
    with (RAW/'observations.jsonl').open('a') as stream:stream.write(json.dumps(dict(stage=stage,time=datetime.datetime.now(datetime.timezone.utc).isoformat(),**data))+'\n')
def main():
    spec=importlib.util.spec_from_file_location('serial_arm64_observation','/workspaces/kprog-raw/cxa-loop76/finish.py')
    previous=importlib.util.module_from_spec(spec);spec.loader.exec_module(previous)
    if previous.guest_running():record('existing serial guest continues');return
    rows=[]
    for name in ('requests.tsv','next-requests.tsv'):rows.extend(csv.reader((RAW/name).open(),delimiter='\t'))
    index=list(csv.DictReader(vindex.INDEX.open(),delimiter='\t'))
    binary=Path('/workspaces/kprog-raw/verify-arm64-20261202/bin/verify-b')
    for row in rows:
        key=row[0]+'-'+row[2];directory=RAW/'gen'/key
        if not (directory/'gen.json').exists():record('generation pending',request=key);continue
        generation=json.loads((directory/'gen.json').read_text())
        if generation['status']!='generated':record('generation outcome',request=key,detail=generation);continue
        prior=[r for r in index if r['request']==key]
        reference=json.loads(prior[-1]['context']);artifact=json.loads((directory/'artifacts.json').read_text());obj=directory/'trusted_arm64.bpf.o'
        context=vindex.request_context(row,artifact,hashlib.sha256(binary.read_bytes()).hexdigest(),reference['inner_shapes'],reference['globals'])
        (RAW/(key+'.context.json')).write_text(json.dumps(context,indent=2)+'\n')
        comparison=subprocess.run(['python3','/workspaces/.agent-state/kprog-lanes/coordinator/tools/bsame.py',prior[-1]['object'],str(obj)],stdin=subprocess.DEVNULL,capture_output=True,text=True,check=True)
        (RAW/(key+'.comparison.txt')).write_text(comparison.stdout)
        if comparison.stdout.startswith('same '):record('same retained B',request=key,verdict=prior[-1]['verdict'],log=prior[-1]['log']);continue
        retained=vindex.lookup(obj,context)
        if retained.get('match'):record('retained observation',request=key,verdict=retained['verdict'],log=retained['log']);continue
        frame=RAW/(key+'.frame.json')
        if not frame.exists():record('frame measurement pending',request=key);continue
        measurement=json.loads(frame.read_text())
        if measurement['combined_bytes']>512:record('frame above 512 bytes',request=key,measurement=measurement);continue
        claim=vindex.claim(obj,context,TASK)
        record('claim',request=key,detail=claim)
        if claim.get('match'):record('retained observation',request=key,verdict=claim['verdict'],log=claim['log']);continue
        if not claim.get('claimed'):record('claim deferred',request=key);continue
        inner=RAW/'inner';inner.mkdir(exist_ok=True);(inner/(key+'.json')).write_text(json.dumps(context['inner_shapes'])+'\n')
        req=RAW/(row[2]+'.tsv');req.write_text('\t'.join(row)+'\n');out=RAW/('verdicts-'+row[2])
        env=dict(os.environ,REQ=str(req),INNER=str(inner),CPUS='8-9',VCPUS='2',MEM='16G')
        record('first load',request=key,producer_commit=generation['source_commit'],kernel_release=Path('/workspaces/.agent-state/kprog-ck/build-arm64/include/config/kernel.release').read_text().strip())
        with (RAW/(key+'.guest.log')).open('w') as log:
            subprocess.run([str(ROOT/'kprog/verify/run_guest_arm64.sh'),'1',str(RAW/'gen'),str(out)],env=env,stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT,check=True)
        result=json.loads((out/(key+'.json')).read_text());log=str(out/(key+'.log.gz'))
        vindex.add(obj,context,result['status'],log,TASK);record('observation',request=key,verdict=result['status'],log=log)
    record('prepared observations complete')
if __name__=='__main__':main()
