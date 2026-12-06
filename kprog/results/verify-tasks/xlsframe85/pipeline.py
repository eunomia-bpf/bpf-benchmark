from pathlib import Path
import datetime,gzip,hashlib,json,os,re,shutil,subprocess,traceback
root=Path('/workspaces/kprog-raw/xlsframe85')
worktree=Path('/var/tmp/kprog-worktrees/kprog-xlsframe85')
shared=Path('/workspaces/repository')
tools=Path('/workspaces/.agent-state/kprog-lanes/coordinator/tools')
control=Path('/workspaces/.agent-state/kprog-lanes/coordinator')
task='xlsframe85'
key='x86_kvm_corpus_20261201_143829_608812-post-LSEu4v'
source='0958163687'
binary=root/'gen'/key/'trusted_x86.bpf.o'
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
    pending='' if final else f'Pipeline PID {os.getpid()}; generation PID '+((root/'generate.pid').read_text().strip() if (root/'generate.pid').exists() else 'not started')+'. Expected generation finish about 2026-12-06T12:18Z; outputs under '+str(root)+'.'
    next_step=('Continue the census on landed source.' if landed else
        'Read /workspaces/kprog-raw/xlsframe85/pipeline-status.json, generate.exit, frames.log, bsame.log and summary.log. Complete only a missing step; reuse an indexed or identical B without another load. On retained refusal, address the nonconstant reaching definitions of clique members 1291, 1292 and 1325 using /workspaces/kprog-raw/xlsframe84/clique-definitions.json and clique-expressions.json; preserve volatile cells 994-1016.')
    text=f'''Candidate {source}: explicit traversal of immutable reaching definitions. Restores 663a08e4d7, whose generation stopped in recursive tracing before producing B.
Tracee post-LSEu4v named cohort: before 0 accepted / 1 refused; retained after {int(landed)} accepted / {int(not landed)} refused. Fresh generation has its own verdict only when reported below. Application totals belong to the census.
Outcome: {outcome}. Production landed: {landed}. Error: {error or 'none'}.
Retained B at 0f1b358e2d is identical to the indexed refused B from xlsframe77: B3 writes at -528, processed 4; rounded call-chain frame 576 bytes. B3 is generated entry-frame initialization before P begins, with no individual P instruction.
Checks: 22 immutable-definition cases, 15 reaching-value cases, and four deep traversal cases passed. The predecessor raises RecursionError on the 1501-block constant case. Predecessor offline retained-input analysis: zero constant reloads and zero dead stores removable; the 44-cell/352-byte clique has 23 original volatile cells (184 bytes) and 21 fresh layout cells (168 bytes). Of the fresh cells, 1295 also has partial-width accesses; 20 admit full-width definition analysis, with 367 immutable stores but no load whose incoming values are all one immutable expression. Frame-root reconstruction finds zero removable cells. These measurements describe retained MIR, not the fresh B.
Fresh B frame: {json.dumps(frame)}. Fresh B verdict: {verdict or 'pending'}.
Verification driver source: task commit {source}; run_guest.sh may use verify_guest.py from shared master, whose exact commit and file hash are written to verification-source-identity.json before a load.
Raw evidence: {root}.
Exact next step: {next_step}
Blocker: {'none' if landed else error or 'no landed acceptance gain'}.
{pending}
'''
    (root/'result.md').write_text(text)
    (control/'cx'/task/'result.md').write_text(text)
    receipt=shared/'kprog/results/verify-tasks'/task;receipt.mkdir(parents=True,exist_ok=True)
    (receipt/'README.md').write_text('# Private frame reaching definitions\n\n'+text)
    names=['result.md','generate.sh','pipeline.py','rematerialization_checks.py','unit-checks.json','deep_checks.py','deep-checks.json','predecessor-deep-check.json',
        'reaching_checks.py','reaching-checks.json','clique-definitions.json','clique-expressions.json',
        'frame-root-analysis.json','clique-eligibility.json','inspect_clique.py','trace_definitions.py','trace_roots.py','measure_constants.py',
        'constants.log','constants.exit','candidate-measurements.json','rematerialized-1.json','rematerialized-2.json',
        'context.json','frames.log','bsame.log','claim.log','lookup.log','index-add.log','summary.log',
        'verification-source-identity.json','pipeline-status.json','land.log','drop.log']
    for p in [root/n for n in names]+list(root.glob('*.exit')):
        if p.exists():shutil.copyfile(p,receipt/p.name)
    if (binary.parent/'gen.json').exists():shutil.copyfile(binary.parent/'gen.json',receipt/'gen.json')
    if (root/'verdicts').exists():
        for p in (root/'verdicts').iterdir():
            if p.is_file():shutil.copyfile(p,receipt/p.name)
    message=root/'receipt-message.txt';message.write_text('Record private frame reaching-definition outcome\n')
    paths=[str(p.relative_to(shared)) for p in receipt.iterdir() if p.is_file()]
    return run(['bash',control/'csub/commit.sh',task,message,*sorted(paths)],'receipt-final' if final else 'receipt-start')

if __name__=='__main__':
    try:
        assert run(['bash',root/'generate.sh'],'generate')==0,'generation failed'
        generation=json.loads((binary.parent/'gen.json').read_text());assert generation['status']=='generated','generation has no B'
        source=generation['source_commit']
        assert run(['python3','/workspaces/kprog-raw/xlsframe59/frames.py',binary],'frames')==0,'frame measurement failed'
        frame=json.loads((root/'frames.log').read_text())
        old=Path('/workspaces/kprog-raw/xlsframe83/gen')/key/binary.name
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
                run(['bash',worktree/'kprog/verify/run_guest.sh','1',root/'gen',root/'verdicts'],'load',env=env)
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
    if not worktree.exists():shutil.rmtree('/var/tmp/kprog-tmp/xlsframe85',ignore_errors=True)
    write_receipt(True)
