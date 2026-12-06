from pathlib import Path
import bisect, gzip, json, re, struct
from elftools.elf.elffile import ELFFile
ROOT=Path('/workspaces/kprog-raw/xtetlimit56')
OUT=Path('/workspaces/kprog-raw/xtetlimit57')
KEY='x86_kvm_corpus_20261201_164031_677736-post-13aOPX'
GEN=ROOT/'gen'/KEY
artifact=json.loads((GEN/'artifacts.json').read_text())
source=Path(artifact['simulator_source']).read_text().splitlines()
with (GEN/'trusted_x86.bpf.o').open('rb') as stream:
    elf=ELFFile(stream)
    btf=elf.get_section_by_name('.BTF').data()
    header=struct.unpack_from('<HBBIIIII',btf)
    strings=btf[header[3]+header[6]:header[3]+header[6]+header[7]]
    def string(offset): return strings[offset:strings.index(b'\0',offset)].decode(errors='replace')
    ext=elf.get_section_by_name('.BTF.ext').data()
    hdr=struct.unpack_from('<HBBIIIIIII',ext)
    pos=hdr[3]+hdr[6]; end=pos+hdr[7]
    size=struct.unpack_from('<I',ext,pos)[0];pos+=4
    sections={}
    while pos<end:
        name,count=struct.unpack_from('<II',ext,pos);pos+=8
        records=[]
        for _ in range(count):
            offset,file,line,column=struct.unpack_from('<IIII',ext,pos);pos+=size
            records.append(dict(B=offset//8,file=string(file),text=string(line),line=column>>10))
        sections[string(name)]=records
    main=next(name for name in sections if name!='.text')
    base=elf.get_section_by_name(main).data_size//8
    def mapping(index):
        section='.text' if index>=base else main
        local=index-base if index>=base else index
        rows=sections[section]
        row=dict(rows[bisect.bisect_right([r['B'] for r in rows],local)-1])
        row.update(B=index,section=section)
        at=min(row['line'],len(source))
        matches=[(i+1,text.strip()) for i,text in enumerate(source[:at]) if re.search(r'/\* 0x[0-9a-f]+:',text)]
        if not matches: raise ValueError('missing native source marker')
        row['P_line'],row['P']=matches[-1]
        row['source_excerpt']=[dict(line=i+1,text=source[i]) for i in range(max(row['P_line']-1,at-5), min(len(source),at+3))]
        return row
    rows=[mapping(index) for index in range(38035,38040)]
log=ROOT/'load'/(KEY+'.log.gz')
with gzip.open(log,'rt',errors='replace') as stream:
    lines=stream.readlines()
refusal=next(i for i,line in enumerate(lines) if 'BPF program is too large' in line)
record=dict(request=KEY,source_commit='21fa46ce4a935b831d8d7f92bf1d59d97e58191e',verify_commit='c65d03ba6587a59916d4e33853e8757c12664b10',verdict='refused',processed=16777217,first_refusal_B=38037,stack_bytes=504,rounded_stack_bytes=512,log=str(log),refusal_excerpt=lines[max(0,refusal-2):refusal+3],mapping=rows)
(OUT/'instruction-evidence.json').write_text(json.dumps(record,indent=2)+'\n')
print(json.dumps({k:record[k] for k in ['verdict','processed','first_refusal_B','stack_bytes']}))
print(json.dumps({k:rows[2][k] for k in ['B','P','line','text']}))
