"""Retain conservative reaching frame-store definitions for the measured slot."""
import bisect, collections, json, struct
from pathlib import Path
from elftools.elf.elffile import ELFFile
R=Path('/workspaces/kprog-raw/xframe165')
B=Path('/workspaces/kprog-raw/xframe163/rdi/gen/x86_kvm_corpus_20261201_164031_677736-post-0s9h2j/trusted_x86.bpf.o')
with B.open('rb') as stream:
    elf=ELFFile(stream)
    code=list(struct.iter_unpack('<BBhi',elf.get_section_by_name('kprobe/trusted').data()))
records=json.loads((R/'btf.json').read_text());indices=[q['B'] for q in records]
def source(b):
    k=bisect.bisect_right(indices,b)-1
    exact=records[k]
    while k>=0 and not records[k]['line']:k-=1
    return dict(closest=exact,preceding_nonzero=records[k] if k>=0 else None)
pred=collections.defaultdict(list)
for b,(op,regs,off,imm) in enumerate(code):
    successors=[b+1] if b+1<len(code) else []
    if op&7 in (5,6) and op&0xf0 not in (0x80,0x90):
        target=b+1+(imm if op==0x06 else off)
        successors=[target]+([] if op&0xf0==0 else successors)
    elif op==0x95:successors=[]
    for z in successors:pred[z].append(b)
start=331592;slot=-360;pending=list(pred[start]);seen=set();definitions=[];calls=[]
while pending:
    b=pending.pop()
    if b in seen:continue
    seen.add(b);op,regs,off,imm=code[b]
    if op==0x85:calls.append(b)
    if op&7 in (2,3) and regs&15==10:
        width={0:4,8:2,16:1,24:8}[op&24]
        if max(off,slot)<min(off+width,slot+8):
            full=off<=slot and off+width>=slot+8
            definitions.append(dict(B=b,opcode=hex(op),source_register=regs>>4,offset=off,
                                    immediate=imm,width=width,full=full,source=source(b)))
            if full:continue
    pending.extend(pred[b])
result=dict(request='post-0s9h2j',generating_commit='ff1588f7e232fe40690d056c4f926d21a91fa17b',
    target_B=start,slot='fp-360',forms=67,visited=len(seen),reaching_stores=definitions,
    calls_on_reverse_paths=calls,
    scope='Syntactic intra-function CFG. Full frame stores stop a reverse path; partial stores continue. Calls are retained as unresolved effects. Reaching stores and matching intervals alone do not establish native liveness or permit a lowering change.')
(R/'slot-origin-evidence.json').write_text(json.dumps(result,indent=2)+'\n')
print('visited',len(seen),'stores',len(definitions),'call sites',len(calls))
for x in definitions[:8]:
    q=x['source']['preceding_nonzero'];print(x['B'],x['width'],q['line'],q['text'][:100])
