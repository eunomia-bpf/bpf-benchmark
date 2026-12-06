from pathlib import Path
from collections import Counter
from elftools.elf.elffile import ELFFile
import bisect, json, struct, hashlib
R=Path('/workspaces/kprog-raw/atetframe170')
key='arm64_qemu_corpus_19700101_000003_665543-post-BZEDvA'
report={}
for task in ['atetframe159','atetframe169']:
    obj=Path('/workspaces/kprog-raw')/task/'gen'/key/'trusted_arm64.bpf.o'
    with obj.open('rb') as f:
        e=ELFFile(f); b=e.get_section_by_name('.BTF').data();h=struct.unpack_from('<HBBIIIII',b)
        strings=b[h[3]+h[6]:h[3]+h[6]+h[7]]
        def st(i): return strings[i:strings.index(b'\0',i)].decode(errors='replace')
        x=e.get_section_by_name('.BTF.ext').data();h=struct.unpack_from('<HBBIIIIIII',x)
        p=h[3]+h[6];end=p+h[7];size=struct.unpack_from('<I',x,p)[0];p+=4;lines={}
        while p<end:
            name,num=struct.unpack_from('<II',x,p);p+=8;rec=[]
            for _ in range(num):
                off,file,line,col=struct.unpack_from('<IIII',x,p);p+=size
                rec.append(dict(B=off//8,line=col>>10,text=st(line)))
            lines[st(name)]=rec
        sec=e.get_section_by_name('kprobe/trusted');ins=list(struct.iter_unpack('<BBhi',sec.data()))
        accesses=[];recs=lines['kprobe/trusted'];idxs=[r['B'] for r in recs]
        for n,(op,regs,off,imm) in enumerate(ins):
            write=(op&7 in (2,3) and regs&15==10);read=(op&7==1 and regs>>4==10)
            if write or read:
                i=bisect.bisect_right(idxs,n)-1
                accesses.append(dict(B=n,offset=off,access='write' if write else 'read',opcode=hex(op),src=regs>>4,dst=regs&15,source=recs[i] if i>=0 else None))
        overflow=[a for a in accesses if a['offset'] < -512]
        slots={}
        for off in [-520,min(a['offset'] for a in accesses)]:
            aa=[a for a in accesses if a['offset']==off]
            if aa:slots[str(off)]=dict(reads=sum(a['access']=='read' for a in aa),writes=sum(a['access']=='write' for a in aa),first=aa[0],last=aa[-1])
        g=json.loads((obj.parent/'gen.json').read_text())
        report[task]=dict(object=str(obj),sha256=hashlib.sha256(obj.read_bytes()).hexdigest(),source_commit=g['source_commit'],instructions=len(ins),deepest_offset=min(a['offset'] for a in accesses),distinct_direct_offsets=len(set(a['offset'] for a in accesses)),beyond_512_accesses=len(overflow),beyond_512_offsets=len(set(a['offset'] for a in overflow)),first_beyond_512=overflow[0] if overflow else None,selected_slots=slots)
(R/'slot-evidence.json').write_text(json.dumps(report,indent=2)+'\n')
for task,d in report.items():
    print(task,'instructions',d['instructions'],'frame',-d['deepest_offset'],'offsets beyond 512',d['beyond_512_offsets'],'accesses beyond 512',d['beyond_512_accesses'])
    for off,s in d['selected_slots'].items(): print(off,'reads',s['reads'],'writes',s['writes'],'first B'+str(s['first']['B']),'last B'+str(s['last']['B']))
