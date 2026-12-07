"""Read retained candidate metadata and its one recorded checker verdict."""
from pathlib import Path
from collections import defaultdict
from elftools.elf.elffile import ELFFile
import bisect, gzip, hashlib, json, re, struct
RAW = Path('/workspaces/kprog-raw/xtetlimit183')
PRIOR = Path('/workspaces/kprog-raw/xtetlimit182')
REQUEST = 'x86_kvm_corpus_20261201_164031_677736-post-13aOPX'
obj = PRIOR/'gen'/REQUEST/'trusted_x86.bpf.o'
render = Path('/var/tmp/kprog-tmp/xtetlimit183/render.c').read_text().splitlines()
labels = [(n,int(m[1],16)) for n,l in enumerate(render,1) if (m:=re.fullmatch(r'x86_l_([0-9a-f]+):',l))]
label_lines = [n for n,_ in labels]
occurrences = defaultdict(list)
for n,l in enumerate(render,1): occurrences[l].append(n)
with obj.open('rb') as f:
    elf=ELFFile(f)
    bt=elf.get_section_by_name('.BTF').data()
    h=struct.unpack_from('<HBBIIIII',bt)
    strings=bt[h[3]+h[6]:h[3]+h[6]+h[7]]
    def st(n): return strings[n:strings.find(b'\0',n)].decode(errors='replace')
    ext=elf.get_section_by_name('.BTF.ext').data()
    h=struct.unpack_from('<HBBIIIIIII',ext)
    at=h[3]+h[6]; end=at+h[7]
    size=struct.unpack_from('<I',ext,at)[0]; at+=4
    mappings=[]
    while at<end:
        name,n=struct.unpack_from('<II',ext,at); at+=8
        for _ in range(n):
            off,file,line,lc=struct.unpack_from('<IIII',ext,at); at+=size
            if st(name)=='kprobe/trusted' and st(file).endswith('.bpf.c') and lc>>10:
                mappings.append(dict(B=off//8,file=st(file),line=lc>>10,source=st(line)))
    instructions=[dict(B=n,op=op,dst=ds&15,src=ds>>4,off=off,imm=imm)
        for n,(op,ds,off,imm) in enumerate(struct.iter_unpack('<BBhi',elf.get_section_by_name('kprobe/trusted').data()))]
bs=[m['B'] for m in mappings]
anchors=sorted({(m['line'],occurrences[m['source']][0]) for m in mappings if len(occurrences[m['source']])==1})
anchor_lines=[a[0] for a in anchors]
def mapping(b):
    idx=bisect.bisect_right(bs,b)-1
    if idx<0: return dict(P=None)
    m=mappings[idx]
    if len(occurrences[m['source']])==1:
        line=occurrences[m['source']][0]; method='unique retained source text'
    else:
        a=anchors[max(0,bisect.bisect_right(anchor_lines,m['line'])-1)]
        line=m['line']-(a[0]-a[1]); method='line displacement from unique source anchor'
    j=bisect.bisect_right(label_lines,line)-1
    return dict(P=hex(labels[j][1]) if j>=0 else None,source=m['source'],original_line=m['line'],render_line=line,method=method)
wanted={0xb70,0xccb,0xce4}
selected_instructions=[]
for inst in instructions:
    m=mapping(inst['B'])
    if m['P'] and int(m['P'],16) in wanted:
        selected_instructions.append(dict(inst,**m))
load=json.loads((PRIOR/'load-results.json').read_text())
log=Path(load[0]['log'])
observations=[];tail=[];processed=None;refusal=None
with gzip.open(log,'rt',errors='replace') as stream:
    for line in stream:
        line=line.rstrip()
        tail=(tail+[line])[-18:]
        z=re.match(r'(\d+):',line)
        if z:
            b=int(z[1]);m=mapping(b)
            if m.get('P') and int(m['P'],16) in wanted:
                observations.append(dict(B=b,**m,text=line))
        if 'min value is negative' in line:
            refusal=dict(reason=line,window=list(tail))
        z=re.search(r'processed (\d+) insns',line)
        if z:processed=int(z[1])
result=dict(candidate_commit='f22aad30ed1d1521ec6f3eb1e2bded5c6d8b60c3',request='post-13aOPX',
    object=str(obj),sha256=hashlib.sha256(obj.read_bytes()).hexdigest(),log=str(log),
    log_sha256=hashlib.sha256(log.read_bytes()).hexdigest(),
    first_refusal=dict(B=12368,**mapping(12368),processed=processed,**(refusal or {})),
    prior_refusal=dict(commit='f6687ceabd0568705f4ccec49a22733044058215',B=17563,P='0xce4',processed=1805502),
    endpoint_mapping_instructions=selected_instructions,observations=observations,
    loads=load,new_generation=0,new_loads=0)
(RAW/'instruction-evidence.json').write_text(json.dumps(result,indent=2)+'\n')
print('refusal',json.dumps({k:result['first_refusal'][k] for k in ('B','P','processed')}))
for pc in sorted(wanted):
    ins=[x for x in selected_instructions if x['P']==hex(pc)]
    obs=[x for x in observations if x['P']==hex(pc)]
    print(hex(pc),'B range',min((x['B'] for x in ins),default=None),max((x['B'] for x in ins),default=None),'observations',len(obs))
