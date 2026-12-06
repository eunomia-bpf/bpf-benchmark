from pathlib import Path
import datetime,gzip,hashlib,json,os,re,shutil,subprocess,traceback
root=Path('/workspaces/kprog-raw/xlsframe86')
worktree=Path('/var/tmp/kprog-worktrees/kprog-xlsframe86')
shared=Path('/workspaces/repository')
tools=Path('/workspaces/.agent-state/kprog-lanes/coordinator/tools')
control=Path('/workspaces/.agent-state/kprog-lanes/coordinator')
task='xlsframe86'
key='x86_kvm_corpus_20261201_143829_608812-post-LSEu4v'
source='e9cb255977'
binary=root/'gen-v3'/key/'trusted_x86.bpf.o'
verdict=None;outcome='generation running';landed=False;error='';frame=None

def run(args,name,**kwargs):
    with (root/(name+'.log')).open('w') as stream:
        p=subprocess.Popen([str(a) for a in args],cwd=worktree if worktree.exists() else shared,
            stdin=subprocess.DEVNULL,stdout=stream,stderr=subprocess.STDOUT,**kwargs)
        (root/(name+'.pid')).write_text(str(p.pid)+'\n')
        code=p.wait()
    (root/(name+'.exit')).write_text(str(code)+'\n')
    return code

def write_receipt(final=False):
    pending='' if final else f'Pipeline PID '+(root/'pipeline.pid').read_text().strip()+'; generation PID '+((root/'generate.pid').read_text().strip() if (root/'generate.pid').exists() else 'not started')+'. Expected completion around 2026-12-06T13:03Z; outputs under '+str(root)+'.'
    next_step=('Continue the census on landed source.' if landed else
        'Read /workspaces/kprog-raw/xlsframe86/pipeline-status.json, generate.exit, frames.log, bsame.log and summary.log. Complete only a missing step and reuse retained verdicts without loading again. If refused, summarize the indexed new verdict with vlog.py and map its first instruction using the new frames.log and generation metadata; inspect root-measurements.json, candidate-measurement/candidate-measurements.json and selected-definitions.json; cell 1291 holds the entry context, cell 1292 holds the volatile integer input, and cell 1325 snapshots cell 1315 plus 32138. Preserve all original volatile cells and source values. Restore e9cb255977 in the next task worktree to continue the measured storage change.')
    measurement=root/'candidate-measurement/candidate-measurements.json'
    roots_measurement=root/'root-measurements.json'
    text=f'''Candidate {source}: preserve integer input types during private spill layout; restored 0958163687 as f0f5472c76, then committed integer type propagation as d866422b04, equal-root reconstruction as 4da7168aef, and observable-access preservation as e9cb255977.
Tracee post-LSEu4v named cohort: before 0 accepted / 1 refused; after {int(landed)} accepted / {int(not landed)} refused. Application totals belong to the census.
Outcome: {outcome}. Fresh verdict: {verdict or 'pending'}. Production landed: {landed}. Error: {error or 'none'}.
Retained B at 0958163687 refused at B3, processed 4, stack write -528; rounded chain 576 bytes. B3 initializes the generated entry frame before P begins and has no individual P instruction. The previous xlsframe85 pipeline completed and its verdict was summarized without a repeated claim or load.
Measured change: recognize the declared integer input only through its direct address or a local copy; retain every volatile read and all 64 value bits; clear address provenance at definitions, calls and block boundaries. Slot 1292 has one such store and 2094 reloads in retained pre-color MIR. Slot 1291 stores the entry argument. Slot 1325 stores a reload of slot 1315 plus 32138. Both predecessors provide the same root, and no root write reaches any of its 469 reloads. The candidate joins matching root expressions with explicit traversal and retains root-write checks.
Checks: 14 frame-root traversal cases and 15 numeric spill propagation cases pass; a separate missing-declaration case stays unproved. Baseline retained-input layout: 7 full scalar components, 399 cells, 44 colors, 352 bytes. These are offline measurements, distinct from a fresh B frame.
Candidate offline measurement: {measurement.read_text().strip() if measurement.exists() else 'running; PID in candidate-measurement.pid'}.
Earlier equal-root offline measurement at 4da7168aef: {roots_measurement.read_text().strip() if roots_measurement.exists() else 'pending'}. Fresh B frame: {json.dumps(frame)}.
Verification source: task commit {source}; exact shared guest driver commit and file hashes are recorded in verification-source-identity.json before any load.
Raw evidence: {root}.
Exact next step: {next_step}
Blocker: {'none' if landed else error or 'no landed acceptance gain'}.
{pending}
'''
    (root/'result.md').write_text(text)
    (control/'cx'/task/'result.md').write_text(text)
    receipt=shared/'kprog/results/verify-tasks'/task;receipt.mkdir(parents=True,exist_ok=True)
    (receipt/'README.md').write_text('# Integer input spill layout\n\n'+text)
    names=['result.md','generate.sh','pipeline.py','unit_checks.py','unit-checks.json',
        'selected-definitions.json','snapshot-lifetime.json','snapshot-join.json','snapshot_lifetime.py','root_checks.py','root-checks.json','first-candidate-status.json','measure_candidate.py','measure_changed_candidate.py',
        'context.json','frames.log','bsame.log','claim.log','lookup.log','index-add.log','summary.log',
        'verification-source-identity.json','pipeline-status.json','land.log','drop.log',
        'candidate-measurement.log','candidate-measurement.pid','production-message.txt','root-production-message.txt','root-measurements.json','root-measurements.log','measure_roots.py']
    for p in [root/n for n in names]+list(root.glob('*.exit')):
        if p.exists():shutil.copyfile(p,receipt/p.name)
    if measurement.exists():shutil.copyfile(measurement,receipt/'candidate-measurements.json')
    if (binary.parent/'gen.json').exists():shutil.copyfile(binary.parent/'gen.json',receipt/'gen.json')
    if (root/'verdicts').exists():
        for p in (root/'verdicts').iterdir():
            if p.is_file():shutil.copyfile(p,receipt/p.name)
    message=root/'receipt-message.txt';message.write_text('Record integer input spill layout outcome\n')
    paths=[str(p.relative_to(shared)) for p in receipt.iterdir() if p.is_file()]
    return run(['bash',control/'csub/commit.sh',task,message,*sorted(paths)],'receipt-final' if final else 'receipt-start')

if __name__=='__main__':
    try:
        assert run(['bash',root/'generate.sh'],'generate')==0,'generation failed'
        generation=json.loads((binary.parent/'gen.json').read_text());assert generation['status']=='generated','generation has no B'
        source=generation['source_commit']
        assert run(['python3','/workspaces/kprog-raw/xlsframe59/frames.py',binary],'frames')==0,'frame measurement failed'
        frame=json.loads((root/'frames.log').read_text())
        old=Path('/workspaces/kprog-raw/xlsframe85/gen')/key/binary.name
        assert run(['python3',tools/'bsame.py',old,binary],'bsame')==0,'bytecode comparison failed'
        context=root/'context.json';shutil.copyfile('/workspaces/kprog-raw/xlsframe77/context.json',context)
        if (root/'bsame.log').read_text().startswith('same'):
            assert run(['python3',tools/'vindex.py','lookup',binary,context],'lookup')==0,'retained lookup failed'
            entry=json.loads((root/'lookup.log').read_text());verdict=entry['verdict'];outcome='same B; retained '+verdict+'; zero loads'
            run(['python3',tools/'vlog.py',entry['log']],'summary')
        else:
            code=run(['python3',tools/'vindex.py','claim',binary,context,task],'claim')
            if code==0:
                entry=json.loads((root/'claim.log').read_text());verdict=entry['verdict'];outcome='retained '+verdict+'; zero loads'
                if entry.get('log'):run(['python3',tools/'vlog.py',entry['log']],'summary')
            elif code==3:outcome='busy claim; zero loads'
            elif code!=1:raise RuntimeError('claim error')
            else:
                identity=dict(candidate=source,shared_driver_commit=subprocess.check_output(['git','-C',str(shared),'rev-parse','HEAD'],text=True).strip(),files={})
                for p in [worktree/'kprog/verify/run_guest.sh',shared/'kprog/verify/verify_guest.py',worktree/'kprog/verify/inner_shapes.py']:
                    identity['files'][str(p)]=hashlib.sha256(p.read_bytes()).hexdigest()
                (root/'verification-source-identity.json').write_text(json.dumps(identity,indent=2)+'\n')
                env=os.environ.copy();env.update(REQ='/workspaces/kprog-raw/xlsframe72/requests.tsv',INNER='/workspaces/kprog-raw/xlsframe5/inner',CPUS='8-11')
                run(['bash',worktree/'kprog/verify/run_guest.sh','1',root/'gen-v3',root/'verdicts'],'load',env=env)
                result=json.loads((root/'verdicts'/(key+'.json')).read_text());verdict=result['status'];assert verdict in ['accepted','refused'],'load has no verdict; claim retained'
                log=root/'verdicts'/(key+'.log.gz')
                assert run(['python3',tools/'vindex.py','add',binary,context,verdict,log,task],'index-add')==0,'index update failed'
                run(['python3',tools/'vlog.py',log],'summary');outcome='changed B '+verdict+'; one load; indexed'
        if verdict=='accepted':
            assert run(['bash',control/'wt.sh','land',task],'land')==0,'landing failed';landed=True
        else:
            assert run(['bash',control/'wt.sh','drop',task],'drop')==0,'save/drop failed'
    except Exception as exc:
        outcome='pipeline stopped';error=str(exc);(root/'pipeline-error.log').write_text(traceback.format_exc())
        if worktree.exists():run(['bash',control/'wt.sh','drop',task],'drop')
    (root/'pipeline-status.json').write_text(json.dumps(dict(source=source,outcome=outcome,verdict=verdict,landed=landed,error=error,utc=datetime.datetime.now(datetime.timezone.utc).isoformat()),indent=2)+'\n')
    if not worktree.exists():shutil.rmtree('/var/tmp/kprog-tmp/xlsframe86',ignore_errors=True)
    write_receipt(True)
