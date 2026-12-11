import hashlib,json,re,subprocess,sys,time
from pathlib import Path
w=Path('/var/tmp/kprog-worktrees/kprog-cxa-spill5')
sys.path[:0]=[str(w/'kprog'),str(w/'kprog/arm64/micro-prog')]
import verifier_shaping as s
from arm64_frame_layout import redirect_zext32_compare
raw=Path('/workspaces/kprog-raw/cxa-spill5');scratch=Path('/var/tmp/kprog-tmp/cxa-spill5')
started=time.monotonic();identity=subprocess.check_output(['git','-C',str(w),'rev-parse','HEAD'],text=True).strip()
base=scratch/'cache/arm64_qemu_corpus_19700101_000003_665543-post-7Jk1zZ/trusted_arm64.bpf.before.mir'
stage=scratch/'byte-load-before-byte.mir'
original=base.read_text();documents=original.split('\n---\n');body=stage.read_text()
previous=(scratch/'byte-load-trial.mir').read_text().split('\n---\n',1)[0]
global_line=re.search(r'^  @__kprog_scalar_spills[^\n]*$',previous,re.M).group(0)
documents[0]=documents[0].replace('  define ',global_line+'\n  define ',1)
name=re.search(r'^name: +([^\n]+)',body,re.M)[1]
for index,doc in enumerate(documents):
    if re.search(r'^name: +'+re.escape(name)+r'$',doc,re.M):
        body,byte=s.narrow_byte_frame_lifetimes(body,full_width=True);print('byte',len(byte),flush=True)
        body,reuse=s.reuse_frame_storage(body,full_width_bytes=True);print('reuse',len(reuse),flush=True)
        documents[index],layout=s.prefer_loop_exit_fallthrough(body);print('layout',len(layout),flush=True)
records=[];out=scratch/'byte-web-resume.mir'
out.write_text(s.compact_mir_debug('\n---\n'.join(documents)))
(raw/'byte-web-stage.json').write_text(json.dumps(dict(source_commit=identity,before=str(base),before_sha256=hashlib.sha256(original.encode()).hexdigest(),stage=str(stage),stage_sha256=hashlib.sha256(stage.read_bytes()).hexdigest(),scalar_declaration=global_line,workers=1),indent=2))
packed,packing=s.automatic(out,records,comparison_spills=True,preserve_access_widths=True,live_byte_ranges=True)
print('packing',len(packing),flush=True);documents=packed.split('\n---\n')
for index,doc in enumerate(documents):
    if 'body:             |'not in doc:continue
    doc,byte=s.narrow_byte_frame_lifetimes(doc,full_width=True)
    doc,pack=s.pack_byte_frame_storage(doc)
    doc,reuse=s.reuse_frame_storage(doc,full_width_bytes=True)
    doc,zext=redirect_zext32_compare(doc);documents[index]=doc
    print('post byte',len(byte),'reuse',len(reuse),'zext',len(zext),flush=True)
out.write_text('\n---\n'.join(documents));frame=scratch/'byte-web-frame.mir'
cmd=['llc-18','-O2','-march=bpf','-mcpu=v4','-bpf-stack-size=4096','-basic-block-sections=labels','-non-global-value-max-name-size=4294967295','-start-before=prologepilog','-stop-after=prologepilog',str(out),'-o',str(frame)]
with(raw/'byte-web-llc.log').open('w')as log:rc=subprocess.run(cmd,stdout=log,stderr=subprocess.STDOUT).returncode
sizes=list(map(int,re.findall(r'^  stackSize: +(\d+)$',frame.read_text(),re.M)))if frame.exists()else[]
result=dict(exit=rc,stack_sizes=sizes,source_commit=identity,stage_sha256=hashlib.sha256(stage.read_bytes()).hexdigest(),seconds=time.monotonic()-started)
(raw/'byte-web-frame.json').write_text(json.dumps(result,indent=2));(raw/'byte-web-records.json').write_text(json.dumps(records));print(json.dumps(result),flush=True)
