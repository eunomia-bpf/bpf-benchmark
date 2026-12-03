from pathlib import Path
import sys,subprocess,shutil,json,time
w=Path('/workspaces/repository');r=Path('/workspaces/kprog-raw/allctime5');t=Path('/var/tmp/kprog-tmp/allctime5')
sys.path.insert(0,str(w/'kprog'))
import verifier_shaping as v
ns={};exec(Path('/workspaces/kprog-raw/allctime3/check.py').read_text().split('out=[]')[0],ns)
records=[]
for row in Path('/workspaces/kprog-raw/allctime3/samples.tsv').read_text().splitlines():
    fields=row.split('\t');post=fields[2];d=t/post;d.mkdir(exist_ok=True)
    original=Path('/var/tmp/kprog-tmp/allctime3')/post/'generated/trusted_arm64.bpf.before.mir'
    source=d/'sample.c';obj=r/(post+'.o');commands=[]
    def run(cmd):
        commands.append([str(x) for x in cmd])
        if '-stop-before=prologepilog' in cmd:
            shutil.copyfile(original,Path(cmd[-1]))
        else:
            subprocess.run(['taskset','-c','19',*map(str,cmd)],check=True,stdin=subprocess.DEVNULL,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    start=time.monotonic()
    if not obj.exists():
        v.frame_allocation('clang-18',source,d/'unused.bc',obj,run,arch='arm64',flags=[])
    baseline=Path('/workspaces/kprog-raw/allctime3')/post/'candidate.o'
    same=subprocess.run(['python3','/workspaces/.agent-state/kprog-lanes/coordinator/tools/bsame.py',str(baseline),str(obj)],check=True,stdin=subprocess.DEVNULL,capture_output=True,text=True).stdout.strip()
    before=original.read_text();after=source.with_suffix('.ordered.mir').read_text()
    a,b=ns['ext'](baseline),ns['ext'](obj)
    rec=dict(post=post,app=fields[1],seconds=time.monotonic()-start,comparison=same,baseline=str(baseline),func_info_identical=a['func']==b['func'],func_records_before=sum(len(x[1]) for x in a['func']),func_records_after=sum(len(x[1]) for x in b['func']),line_info_identical=a['line']==b['line'],metadata_before=len(v.re.findall(r'^  !\d+ =',before,v.re.M)),metadata_after=len(v.re.findall(r'^  !\d+ =',after,v.re.M)),commands=commands)
    assert same.startswith('same ') and rec['func_info_identical'],rec
    records.append(rec)
    (r/'integration.json').write_text(json.dumps(records,indent=2)+'\n')
print(json.dumps([{k:v for k,v in x.items() if k!='commands'} for x in records],indent=2))
