from pathlib import Path
import re,json,subprocess,sys,hashlib
R=Path('/workspaces/kprog-raw/atetframe358')
S=Path('/var/tmp/kprog-tmp/atetframe358/gen')
key=(R/'requests.tsv').read_text().splitlines()[0].split('\t');key=key[0]+'-'+key[2]
G=S/key/'generated'
mir=G/'trusted_arm64.bpf.ordered.mir'
if not mir.exists():
    (R/'mapping-status.json').write_text(json.dumps(dict(status='ordered MIR missing',available=[p.name for p in G.glob('*.mir')]))+'\n')
    sys.exit(0)
layout=mir.with_name('frame-layout.mir')
cmd=['llc-18','-O2','-march=bpf','-mcpu=v4','-bpf-stack-size=4096','-basic-block-sections=labels','-non-global-value-max-name-size=4294967295','-start-before=prologepilog','-stop-after=prologepilog',str(mir),'-o',str(layout)]
with (R/'frame-layout.log').open('w') as log:
    p=subprocess.run(cmd,stdin=subprocess.DEVNULL,stdout=log,stderr=log)
if p.returncode:
    (R/'mapping-status.json').write_text(json.dumps(dict(status='frame layout command failed',returncode=p.returncode,command=cmd))+'\n');sys.exit(0)
original=mir.read_text();assigned=layout.read_text()
declaration=re.compile(r'^  - \{ id: (\d+),[^\n]*\n(?:[^\n]*\n)*?[^\n]*\}\n',re.M)
objects=[]
for docindex,doc in enumerate(assigned.split('\n---\n')):
    if 'body:             |' not in doc:continue
    header=doc.split('body:             |',1)[0]
    for match in declaration.finditer(header):
        off=re.search(r'offset: (-?\d+)',match[0]);size=re.search(r'size: (\d+)',match[0])
        if off and size and int(off[1])<=-264<int(off[1])+int(size[1]):
            objects.append(dict(document=docindex,slot=int(match[1]),offset=int(off[1]),size=int(size[1]),declaration=match[0]))
for obj in objects:
    doc=original.split('\n---\n')[obj['document']];header,body=doc.split('body:             |',1)
    entries=list(declaration.finditer(header))
    entry=entries[obj['slot']] if obj['slot'] < len(entries) else None
    obj['original_declaration']=entry[0] if entry else None
    obj['original_slot']=int(entry[1]) if entry else None
    obj['mapping_basis']='LLVM serializes existing frame objects densely in declaration order; assigned slot indexes that order'
    obj['address_taken_references']=[]
    refs=[];block=None
    for lineno,line in enumerate(body.splitlines(),1):
        label=re.match(r'  bb\.(\d+)',line)
        if label:block=int(label[1])
        if re.search(r'%stack\.'+str(obj['original_slot'])+r'\b',line):refs.append(dict(block=block,line=lineno,instruction=line.strip()))
    obj['references']=refs
    obj['reference_count']=len(refs)
    access=re.compile(r'\s*(?:(STD|STW32) (?:killed )?\$[rw]\d+, %stack\.(\d+), ([04])|(ST[DW])_imm -?\d+, %stack\.(\d+), ([04])|(?:dead )?\$[rw]\d+ = (LDD|LDW32) %stack\.(\d+), ([04]))(?:, debug-location !\d+)?(?: :: .*)?')
    obj['existing_lifetime_exclusions']=[x for x in refs if not access.fullmatch(x['instruction']) or re.search(r'\b(?:volatile|atomic|undef)\b',x['instruction'])]
    obj['existing_size_eligible']=bool(obj['original_declaration'] and re.search(r'type: (?:default|spill-slot), offset: 0, size: ([48]), alignment: [48],',obj['original_declaration']))
    obj['address_taken_references']=[x for x in refs if not access.fullmatch(x['instruction'])]
report=dict(request='post-JJoagQ',target_fp_offset=-264,mir=str(mir),mir_sha256=hashlib.sha256(mir.read_bytes()).hexdigest(),frame_layout=str(layout),objects=objects)
(R/'frame-object-evidence.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(dict(objects=[{k:o[k] for k in ['slot','offset','size','reference_count','existing_size_eligible']}|dict(exclusions=len(o['existing_lifetime_exclusions'])) for o in objects])))
