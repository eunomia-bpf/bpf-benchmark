import hashlib,json,re,subprocess,sys,time
from pathlib import Path
w=Path('/var/tmp/kprog-worktrees/kprog-cxa-spill5');sys.path[:0]=[str(w/'kprog'),str(w/'kprog/arm64/micro-prog')]
import verifier_shaping as s
from scalar_payload_layout import layout_scalar_payloads
from arm64_frame_layout import redirect_zext32_compare
raw=Path('/workspaces/kprog-raw/cxa-spill5');scratch=Path('/var/tmp/kprog-tmp/cxa-spill5');source=Path(sys.argv[1])
identity=subprocess.check_output(['git','-C',str(w),'rev-parse','HEAD'],text=True).strip();started=time.monotonic()
docs,payloads=layout_scalar_payloads(source.read_text().split('\n---\n'),s.machine_blocks,s.register_effects,preserve_ordered_comparisons=False,include_private_cells=True,preserve_discriminator_widths=True)
(raw/'byte-load-payloads.json').write_text(json.dumps(payloads,indent=2));print('payloads',len(payloads),flush=True)
records=[dict(scalar_payloads=payloads)]
for index,doc in enumerate(docs):
    if 'body:             |'not in doc:continue
    for name,fn in [('zero',s.fold_zero_frame_storage),('narrow',s.narrow_scalar_storage),('fixed',s.rematerialize_fixed_frame_values),('remat',lambda d:s.rematerialize_frame_values(d,sparse_root_walk=True)),('constants',s.rematerialize_frame_constants),('byte64',lambda d:s.narrow_byte_frame_lifetimes(d,full_width=True)),('reuse',lambda d:s.reuse_frame_storage(d,full_width_bytes=True)),('layout',s.prefer_loop_exit_fallthrough)]:
        doc,rec=fn(doc);print(name,len(rec),flush=True)
        if name=='constants':(scratch/'byte-load-before-byte.mir').write_text(doc)
    docs[index]=doc
out=scratch/'byte-load-trial.mir';out.write_text(s.compact_mir_debug('\n---\n'.join(docs)))
packed,packing=s.automatic(out,records,comparison_spills=True,preserve_access_widths=True,live_byte_ranges=True)
print('packing',len(packing),flush=True);docs=packed.split('\n---\n')
for index,doc in enumerate(docs):
    if 'body:             |'not in doc:continue
    doc,byte=s.narrow_byte_frame_lifetimes(doc,full_width=True)
    doc,pack=s.pack_byte_frame_storage(doc)
    doc,reuse=s.reuse_frame_storage(doc,full_width_bytes=True)
    doc,zext=redirect_zext32_compare(doc);docs[index]=doc
    records.append(dict(document=index,byte_lifetimes=byte,byte_packing=pack,reused_storage=reuse,zext_comparisons=zext))
    print('byte',len(byte),'reuse',len(reuse),'zext',len(zext),flush=True)
out.write_text('\n---\n'.join(docs));frame=scratch/'byte-load-frame.mir'
cmd=['llc-18','-O2','-march=bpf','-mcpu=v4','-bpf-stack-size=4096','-basic-block-sections=labels','-non-global-value-max-name-size=4294967295','-start-before=prologepilog','-stop-after=prologepilog',str(out),'-o',str(frame)]
with(raw/'byte-load-llc.log').open('w')as log:rc=subprocess.run(cmd,stdout=log,stderr=subprocess.STDOUT).returncode
sizes=list(map(int,re.findall(r'^  stackSize: +(\d+)$',frame.read_text(),re.M)))if frame.exists()else[]
result=dict(exit=rc,stack_sizes=sizes,source_commit=identity,input_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),seconds=time.monotonic()-started)
(raw/'byte-load-frame.json').write_text(json.dumps(result,indent=2));(raw/'byte-load-records.json').write_text(json.dumps(records));print(json.dumps(result),flush=True)
