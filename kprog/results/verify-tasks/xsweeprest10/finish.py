import datetime, gzip, hashlib, importlib.util, json, math, os, pathlib, re, subprocess, sys
raw=pathlib.Path('/workspaces/kprog-raw/xsweeprest10')
root=pathlib.Path('/var/tmp/kprog-worktrees/kprog-xsweeprest10')
tools=pathlib.Path('/workspaces/.agent-state/kprog-lanes/coordinator/tools')
if (raw/'candidate-result.json').exists():
 print('finish already recorded');sys.exit(0)
row=(raw/'request.tsv').read_text().strip().split('\t');key=row[0]+'-'+row[2]
g=raw/'gen'/key;obj=g/'trusted_x86.bpf.o';result={}
def save(): (raw/'candidate-result.json').write_text(json.dumps(result,indent=2))
def run(args,**kwargs):return subprocess.run(list(map(str,args)),stdin=subprocess.DEVNULL,capture_output=True,text=True,**kwargs)
if not (raw/'generation-complete.json').exists():
 result['state']='generation-running';save();sys.exit(0)
gen=json.loads((g/'gen.json').read_text());result['generation']=gen
if gen['status']!='generated':result['state']='generation-error';save();sys.exit(0)
choice=raw/'trusted_x86.bpf.frame-choice.json'
if not choice.exists():result['state']='frame-report-missing';save();sys.exit(0)
choices=json.loads(choice.read_text());result['frame_choices']=choices
frames=choices[-1].get('frames',[]);result['rounded_chain_bytes']=sum(math.ceil(f/32)*32 for f in frames)
old='/workspaces/kprog-raw/xsweeprest8/gen/'+key+'/trusted_x86.bpf.o'
cmp=run(['python3',tools/'bsame.py',old,obj]);result['comparison']=cmp.stdout.strip()
(raw/'comparison.txt').write_text(cmp.stdout+cmp.stderr)
if not frames or result['rounded_chain_bytes']>512:
 result['state']='layout-exceeded' if frames else 'frame-report-missing';save();sys.exit(0)
if cmp.stdout.startswith('same '):result['state']='same-retained-B';save();sys.exit(0)
if not cmp.stdout.startswith('different:'):result['state']='comparison-error';save();sys.exit(0)
spec=importlib.util.spec_from_file_location('vindex',tools/'vindex.py');vi=importlib.util.module_from_spec(spec);spec.loader.exec_module(vi)
oldctx=json.loads(pathlib.Path('/workspaces/kprog-raw/xsweeprest1/context-post-MtIuQx.json').read_text())
art=json.loads((g/'artifacts.json').read_text())
verify=pathlib.Path('/workspaces/kprog-raw/verify-separate-20261201/bin/verify-b')
ctx=vi.request_context(row,art,hashlib.sha256(verify.read_bytes()).hexdigest(),oldctx['inner_shapes'],resolved_globals=oldctx['globals'])
context=raw/'candidate-context.json';context.write_text(json.dumps(ctx,indent=2))
look=run(['python3',tools/'vindex.py','lookup',obj,context]);(raw/'candidate-lookup.json').write_text(look.stdout+look.stderr)
claim=run(['python3',tools/'vindex.py','claim',obj,context,'xsweeprest10']);result['claim_exit']=claim.returncode
(raw/'candidate-claim.json').write_text(claim.stdout+claim.stderr)
if claim.returncode!=1:result['state']={0:'retained',3:'busy',2:'index-error'}.get(claim.returncode,'claim-error');save();sys.exit(0)
out=raw/('verdicts-'+datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%M%SZ'))
env=dict(os.environ,REQ=str(raw/'request.tsv'),CPUS='8-11',VCPUS='4',MEM='16G')
with (raw/'guest.log').open('w') as log:
 p=subprocess.run(['bash',str(root/'kprog/verify/run_guest.sh'),'1',str(raw/'gen'),str(out)],env=env,stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT)
result.update(guest_exit=p.returncode,output=str(out))
record=out/(key+'.json');loadlog=out/(key+'.log.gz')
if record.exists() and loadlog.exists():
 r=json.loads(record.read_text());result['load']=r
 verdict=r.get('status')
 if verdict not in {'accepted','refused'}:
  text=gzip.open(loadlog,'rt',errors='replace').read()
  verdict='accepted' if r.get('rc')==0 else 'refused' if re.search(r'processed \d+ insns',text) else 'load-error'
 add=run(['python3',tools/'vindex.py','add',obj,context,verdict,loadlog,'xsweeprest10'])
 result.update(state=verdict,index_add_exit=add.returncode)
 (raw/'candidate-index-add.json').write_text(add.stdout+add.stderr)
 vlog=run(['python3',tools/'vlog.py',loadlog]);(raw/'vlog.txt').write_text(vlog.stdout+vlog.stderr)
else:result['state']='guest-output-missing'
save()
print(json.dumps({k:result[k] for k in ['state','rounded_chain_bytes','claim_exit'] if k in result}))
