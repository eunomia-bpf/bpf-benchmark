from pathlib import Path
import csv,json,hashlib,datetime,collections,sys,bisect,subprocess
R=Path('/workspaces/kprog-raw/aframe165');W=Path('/var/tmp/kprog-worktrees/kprog-aframe165');M=Path('/workspaces/repository');sys.path.insert(0,str(W/'kprog/verify'))
from inner_shapes import Log,shape
idx=list(csv.DictReader(open(R/'index-before.tsv'),delimiter='\t'));rows=list(csv.reader(open(R/'manifest.tsv'),delimiter='\t'));ids={x['request'] for x in idx if x['verdict'] in ('accepted','refused')};selected=[r for r in rows if r[0]+'-'+r[2] not in ids];sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
inventory=[];recover=[];shapes={};contexts={};logs={}
for r in selected:
 key=r[0]+'-'+r[2];d=Path(r[5]).parent;c=d/'cache.json';log=d/'generation.log';x=dict(request=key,app=r[1],manifest_entry=r[3],manifest_native=r[4],metadata=r[5],source_bytecode=str(d/'source.bpf.o'),source_bytecode_sha256=sha(d/'source.bpf.o'),source_instruction_count=(d/'source.bpf.o').stat().st_size//8,prior_index_rows=[z for z in idx if z['request']==key],entry_present=False,native_file_present=False)
 x['evidence_files']={str(p):sha(p) for p in [d/'metadata.json',d/'source.bpf.o',c,log,d/'verification.stderr'] if p.is_file()}
 if not log.exists():
  x.update(cause='never-generated',detail='capture contains raw source bytecode and metadata; native entry, native ELF and generation log are absent',next_step='recover the original native ELF and entry from the retained run artifacts before invoking generate-post')
 else:
  cmds=[]
  for line in log.read_text().splitlines():
   try:v=json.loads(line)
   except ValueError:continue
   if 'command' in v:cmds.append(v)
  first=cmds[0];cmd=first['command'];entry=cmd[cmd.index('--symbol')+1];last=cmds[-1];assert last['returncode']==-9
  candidates=[a for a in rows if a[0]==r[0] and a[4] and Path(a[4]).is_file()];native=Path(candidates[0][4]);folder={'tracee':'tracee','otel':'otelcol-ebpf-profiler'}[r[1]];frozen=M/'.cache/qemu-arm64-root/artifacts/user/native-bpf/arm64'/folder
  matches=[p for p in frozen.glob('*.o') if sha(p)==sha(native)];assert len(matches)==1;frozen_native=matches[0]
  symbols=subprocess.check_output(['llvm-nm-18','--defined-only',str(native)],stdin=subprocess.DEVNULL,text=True);assert any(l.split()[-1]==entry for l in symbols.splitlines() if l.split())
  rr=r.copy();rr[3]=entry;rr[4]=str(native);recover.append(rr);inner={};evidence={}
  for m in json.loads(Path(r[5]).read_text())['maps']:
   if m['map_type'] not in (12,13):continue
   found=[]
   for z in idx:
    if not z['request'].startswith(r[0]+'-'):continue
    ctx=json.loads(z['context']);outer=next((v for v in ctx['maps'] if v['name']==m['name']),None);fields=['map_type','key_size','value_size','max_entries','map_flags']
    if outer is not None and all(int(outer[k])==int(m[k]) for k in fields) and m['name'] in ctx['inner_shapes']:found.append((ctx['inner_shapes'][m['name']],z))
   if found:
    assert len({json.dumps(v[0],sort_keys=True) for v in found})==1
    inner[m['name']]=found[0][0];evidence[m['name']]={k:found[0][1][k] for k in ('request','key','task','context')}
   else:
    if r[0] not in logs:
     lp=next(d.parents[1].glob('*.post_rejit.log'));logs[r[0]]=(Log(lp),lp)
    lg,lp=logs[r[0]];li,pid=lg.prog_load(r[2]);ix,creates=lg.maps[(pid,m['name'][:15],m['map_type'],m['key_size'],m['value_size'],m['max_entries'])];n=bisect.bisect_left(ix,li)-1;assert n>=0 and creates[n]['inner'] is not None
    inner[m['name']]=shape(creates[n]['inner']);evidence[m['name']]=dict(shim_log=str(lp),outer_create_line=ix[n]+1,load_line=li+1,outer=creates[n])
  shapes[key]=inner;contexts[key]=evidence
  x.update(cause='generation-error',detail='historical frontend compile ended with exit status -9 before B publication; failed-generation cleanup removed request.native.o',generation_log=str(log),failed_command=last['command'],generation_returncode=last['returncode'],native_link_returncode=first['returncode'],native_link_summary=first['stderr'],recovered_entry=entry,recovered_native=str(native),native_sha256=sha(native),identical_frozen_native=str(frozen_native),recovery_basis='native-link command records entry; same-run retained native ELF is byte-identical to the frozen application object',next_step='generate B from current landed source using recovered native ELF and recorded entry')
 inventory.append(x)
(R/'inventory.json').write_text(json.dumps(inventory,indent=2)+'\n');(R/'requests.tsv').write_text(''.join('\t'.join(r)+'\n' for r in recover));(R/'before.json').write_text(json.dumps(dict(time=datetime.datetime.now(datetime.timezone.utc).isoformat(),selected=[r[0]+'-'+r[2] for r in recover],requests={r[0]+'-'+r[2]:'\t'.join(r) for r in recover},manifest_requests=len(rows),manifest_only=len(selected)),indent=2)+'\n');(R/'shape-provenance.json').write_text(json.dumps(contexts,indent=2)+'\n');(R/'inner').mkdir(exist_ok=True)
for k,v in shapes.items():(R/'inner'/(k+'.json')).write_text(json.dumps(v,indent=2)+'\n')
source=subprocess.check_output(['git','-C',str(W),'rev-parse','HEAD'],stdin=subprocess.DEVNULL,text=True);(R/'source-commit.txt').write_text(source);(R/'verify-commit.txt').write_text(source);(R/'jobs.json').write_text('[]\n')
print('inventory',dict(collections.Counter(x['cause'] for x in inventory)),'recovered generation inputs',len(recover),'source',source.strip()[:12])
