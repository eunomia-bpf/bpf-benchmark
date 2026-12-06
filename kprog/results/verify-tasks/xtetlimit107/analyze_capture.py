from pathlib import Path
import collections,gzip,hashlib,json,re,struct
from elftools.elf.elffile import ELFFile
R=Path('/workspaces/kprog-raw/xtetlimit107')
obj=Path('/workspaces/kprog-raw/xtetlimit105/gen/x86_kvm_corpus_20261201_164031_677736-post-13aOPX/trusted_x86.bpf.o')
with obj.open('rb') as f:
 e=ELFFile(f); code=e.get_section_by_name('kprobe/trusted').data()
conditional={}
for b in range(38091,38512):
 op,regs,off,imm=struct.unpack_from('<BBhi',code,b*8)
 if op&7 in (5,6) and op&0xf0 not in (0x00,0x80,0x90):conditional[b]={'opcode':hex(op),'fallthrough':b+1,'taken':b+1+off}
counts=collections.Counter();edges=collections.Counter();raw=collections.defaultdict(set);norm=collections.defaultdict(set);sig=collections.defaultdict(collections.Counter)
pat=re.compile(r'^(\d+): \(([a-f0-9]{2})\) (.*)');idpat=re.compile(r'\b(?:id|ref_obj_id)=\d+,?');last=None;wanted={30338,38291,38292,38294,38298,38299,38305,38317,38322,*conditional};line_count=0
with gzip.open('/workspaces/kprog-raw/xtetlimit106/diagnostic/full-state.log.gz','rt',errors='replace') as f:
 for line in f:
  line_count+=1;m=pat.match(line)
  if not m:continue
  b=int(m[1]);counts[b]+=1
  if last in conditional:edges[(last,b)]+=1
  last=b
  if b not in wanted:continue
  state=line.split(';',1)[1].strip() if ';' in line else ''
  raw[b].add(hashlib.sha256(state.encode()).hexdigest());ns=idpat.sub('',state);norm[b].add(hashlib.sha256(ns.encode()).hexdigest());sig[b][ns]+=1
report={'source_commit':'abb55f21ab00ed3ea657a3442da935de519d00d2','object_sha256':hashlib.sha256(obj.read_bytes()).hexdigest(),'capture':'/workspaces/kprog-raw/xtetlimit106/diagnostic/full-state.log.gz','capture_sha256':hashlib.sha256(Path('/workspaces/kprog-raw/xtetlimit106/diagnostic/full-state.log.gz').read_bytes()).hexdigest(),'lines':line_count,'captured_instruction_visits':sum(counts.values()),'distinct_instructions':len(counts),'hotspots':counts.most_common(30),'conditional_instructions':conditional,'record_adjacencies':[{'B':b,'next_B':n,'count':c} for (b,n),c in sorted(edges.items())],'selected_states':[{'B':b,'visits':counts[b],'distinct_raw_states':len(raw[b]),'distinct_states_without_scalar_ids':len(norm[b]),'normalized_signatures':sig[b].most_common(12)} for b in sorted(wanted)]}
(R/'capture-analysis.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps({'visits':sum(counts.values()),'conditional_instructions':len(conditional),'selected_states':len(wanted),'analysis':'capture-analysis.json'}))
