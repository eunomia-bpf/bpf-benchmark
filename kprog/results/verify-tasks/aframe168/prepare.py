from pathlib import Path
import json,csv,hashlib,struct,subprocess,gzip
R=Path('/workspaces/kprog-raw/aframe168');M=Path('/workspaces/repository');W=Path('/var/tmp/kprog-worktrees/kprog-aframe168');old=Path('/workspaces/kprog-raw/aframe165')
rows=list(csv.reader(open(old/'manifest.tsv'),delimiter='\t'));selected=[];evidence=[]
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
for suffix,rid,match,app,frozen in [('665543','zI4Shd','fSeJSO','tetragon','bpf_generic_retkprobe_v61.native.o'),('297251','m1Ugyx','L40QZp','cilium','bpf_host.native.o')]:
 r=next(r for r in rows if r[0].endswith(suffix) and r[2]=='post-'+rid);q=next(q for q in rows if q[0]==r[0] and q[2]=='post-'+match);b=(Path(r[5]).parent/'source.bpf.o').read_bytes();a=(Path(q[5]).parent/'source.bpf.o').read_bytes();assert len(a)==len(b)
 diffs=[i for i in range(0,len(a),8) if a[i:i+8]!=b[i:i+8]];mapping={}
 for i in diffs:
  assert a[i]==b[i]==0x18 and a[i+1]==b[i+1] and a[i+1]>>4 in (1,2) and a[i+2:i+4]==b[i+2:i+4] and a[i+8:i+16]==b[i+8:i+16]
  v=struct.unpack_from('<i',a,i+4)[0];n=struct.unpack_from('<i',b,i+4)[0];assert v not in mapping or mapping[v]==n;mapping[v]=n
 native=Path(q[4]);f=M/'.cache/qemu-arm64-root/artifacts/user/native-bpf/arm64'/app/frozen;assert sha(native)==sha(f)
 nm=subprocess.check_output(['llvm-nm-18','--defined-only',str(native)],stdin=subprocess.DEVNULL,text=True);assert any(l.split()[-1]==q[3] for l in nm.splitlines())
 cmds=[]
 for line in (Path(q[5]).parent/'generated/commands.jsonl').read_text().splitlines():
  try:v=json.loads(line)
  except ValueError:continue
  if 'command' in v:cmds.append(v)
 c=cmds[0];assert c['returncode']==0 and c['command'][c['command'].index('--symbol')+1]==q[3]
 r=r.copy();r[3]=q[3];r[4]=q[4];selected.append(r);key=r[0]+'-'+r[2]
 (R/'inner').mkdir(exist_ok=True);md=json.loads(Path(r[5]).read_text());assert not any(m['map_type'] in (12,13) for m in md['maps']);(R/'inner'/(key+'.json')).write_text('{}\n')
 p=next(Path(r[5]).parents[2].glob('*.post_rejit.log*'));op=gzip.open if p.suffix=='.gz' else open
 with op(p,'rt',errors='replace') as fd:
  last=''
  for i,line in enumerate(fd):
   if 'BPF_PROG_LOAD' in line:last=line.strip();li=i+1
 evidence.append(dict(request=key,matched_request=q[0]+'-'+q[2],entry=q[3],native=str(native),native_sha256=sha(native),identical_frozen_native=str(f),metadata=r[5],source=str(Path(r[5]).parent/'source.bpf.o'),source_sha256=hashlib.sha256(b).hexdigest(),matched_source=str(Path(q[5]).parent/'source.bpf.o'),matched_source_sha256=hashlib.sha256(a).hexdigest(),instruction_count=len(b)//8,differing_instruction_indices=[i//8 for i in diffs],comparison='All instructions equal except first immediate of LD_IMM64 with map-descriptor source kind 1 or 2; register fields, offsets and second immediate preserved; one-to-one descriptor mapping',descriptor_mapping=mapping,matched_native_link=c,shim_log=str(p),last_load_line=li,last_load=last))
(R/'recovery.json').write_text(json.dumps(evidence,indent=2)+'\n');(R/'requests.tsv').write_text(''.join('\t'.join(r)+'\n' for r in selected));(R/'before.json').write_text(json.dumps(dict(selected=[r[0]+'-'+r[2] for r in selected],requests={r[0]+'-'+r[2]:'\t'.join(r) for r in selected}),indent=2)+'\n')
source=subprocess.check_output(['git','-C',str(W),'rev-parse','HEAD'],stdin=subprocess.DEVNULL,text=True);(R/'source-commit.txt').write_text(source);(R/'verify-commit.txt').write_text(source);(R/'jobs.json').write_text('[]\n')
for name in ['driver.py','server.py','load.py']:
 s=(old/name).read_text().replace('aframe165','aframe168').replace('AFRAME165','AFRAME168').replace('20165','20168')
 if name=='driver.py':s=s.replace("subprocess.run(['python3',str(R/'report.py'),'--commit'],stdin=subprocess.DEVNULL,check=True)", "")
 (R/name).write_text(s)
(R/'driver-wrapper.py').write_text("from pathlib import Path\nimport runpy,traceback\ntry:runpy.run_path('/workspaces/kprog-raw/aframe168/driver.py',run_name='__main__')\nexcept BaseException:\n Path('/workspaces/kprog-raw/aframe168/pipeline-error.txt').write_text(traceback.format_exc());raise\n")
for i,r in enumerate(selected):(R/('request-%d.tsv'%i)).write_text('\t'.join(r)+'\n')
print('Recovered entries:',[(x['request'].split('-post-')[-1],x['entry'],len(x['differing_instruction_indices'])) for x in evidence]);print('source',source.strip())
