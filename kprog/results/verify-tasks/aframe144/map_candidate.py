import bisect,collections,hashlib,json,struct
from pathlib import Path
from elftools.elf.elffile import ELFFile
R=Path('/workspaces/kprog-raw/aframe144')
obj=Path('/workspaces/kprog-raw/aframe142/gen/arm64_qemu_corpus_19700101_000002_713901-post-TNNfTY/trusted_arm64.bpf.o')
with obj.open('rb') as f:
    elf=ELFFile(f)
    b=elf.get_section_by_name('.BTF').data()
    hdr=struct.unpack_from('<HBBIIIII',b)
    strings=b[hdr[3]+hdr[6]:hdr[3]+hdr[6]+hdr[7]]
    def st(i): return strings[i:strings.index(b'\0',i)].decode(errors='replace')
    ext=elf.get_section_by_name('.BTF.ext').data()
    hdr=struct.unpack_from('<HBBIIIIIII',ext)
    p=hdr[3]+hdr[6];end=p+hdr[7]
    size=struct.unpack_from('<I',ext,p)[0];p+=4
    sections={}
    while p<end:
        name,n=struct.unpack_from('<II',ext,p);p+=8;rows=[]
        for _ in range(n):
            off,fil,txt,loc=struct.unpack_from('<IIII',ext,p);p+=size
            rows.append(dict(B=off//8,file=st(fil),text=st(txt),line=loc>>10,col=loc&1023))
        sections[st(name)]=rows
    rows=sections['kprobe/trusted']

old=json.loads(Path('/workspaces/kprog-raw/aframe141/B-source-map.json').read_text())['rows']
old=[x for x in old if x['section']=='kprobe/trusted']
contexts=collections.defaultdict(list);single=collections.defaultdict(set)
for i,row in enumerate(old):
 single[row['text']].add(row['P'])
 if 2<=i<len(old)-3:contexts[tuple(x['text'] for x in old[i-2:i+4])].append(i)
for i,row in enumerate(rows):
 matches=contexts.get(tuple(x['text'] for x in rows[i-2:i+4]),[]) if 2<=i<len(rows)-3 else []
 if len(matches)==1:row.update(P=old[matches[0]]['P'],method='unique six-record neighborhood',reference_B=old[matches[0]]['B'])
 elif len(single[row['text']])==1:row.update(P=next(iter(single[row['text']])),method='unique native location for source text')
 else:row.update(P=None,method='unresolved')
with obj.with_name('trusted_arm64.proof.o').open('rb') as f:proof_hash=hashlib.sha256(ELFFile(f).get_section_by_name('.text').data()).hexdigest()
with Path('/workspaces/kprog-raw/aframe139/gen/arm64_qemu_corpus_19700101_000002_713901-post-TNNfTY/trusted_arm64.proof.o').open('rb') as f:assert proof_hash==hashlib.sha256(ELFFile(f).get_section_by_name('.text').data()).hexdigest()
result=dict(object=str(obj),native_text_sha256=proof_hash,reference='/workspaces/kprog-raw/aframe141/B-source-map.json',rows=rows)
(R/'B-source-map.json').write_text(json.dumps(result,indent=2)+'\n')
stop=rows[bisect.bisect_right([x['B'] for x in rows],25656)-1];assert stop['P']=='0x35f4'
print('BTF records',len(rows),'resolved native locations',sum(x['P'] is not None for x in rows),'stop',stop['P'])
