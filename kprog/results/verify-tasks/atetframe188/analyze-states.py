from pathlib import Path
from elftools.elf.elffile import ELFFile
import collections,re,gzip,json,struct,bisect
R=Path("/workspaces/kprog-raw/atetframe188");old=Path("/workspaces/kprog-raw/atetframe185")
key="arm64_qemu_corpus_19700101_000003_665543-post-JJoagQ"
B=old/"candidate-gen"/key/"trusted_arm64.bpf.o"
anchors=json.loads((old/'generated-line-map.json').read_text())['anchors'];anchors=sorted((int(k),int(v,16)) for k,v in anchors.items());al=[x[0] for x in anchors]
with B.open('rb') as f:
 e=ELFFile(f);btf=e.get_section_by_name('.BTF').data();_,_,_,h,_,_,so,sl=struct.unpack_from('<HBBIIIII',btf);strings=btf[h+so:h+so+sl]
 def name(offset):return strings[offset:strings.index(b'\0',offset)].decode(errors='replace')
 ext=bytearray(e.get_section_by_name('.BTF.ext').data());symbols=e.get_section_by_name('.symtab');rel=e.get_section_by_name('.rel.BTF.ext')
 if rel:
  for r in rel.iter_relocations():
   off=r['r_offset'];v=struct.unpack_from('<I',ext,off)[0];struct.pack_into('<I',ext,off,v+symbols.get_symbol(r['r_info_sym'])['st_value'])
 _,_,_,h,_,_,lo,ll=struct.unpack_from('<HBBIIIII',ext);at=h+lo;end=at+ll;size=struct.unpack_from('<I',ext,at)[0];at+=4;records=[]
 while at<end:
  sec,count=struct.unpack_from('<II',ext,at);at+=8
  for _ in range(count):
   offset,file,line,col=struct.unpack_from('<IIII',ext,at);at+=size
   if name(sec)=='.text':continue
   lineno=col>>10;i=bisect.bisect_right(al,lineno)-1;pc=anchors[i][1] if i>=0 else None
   records.append(dict(B=offset//8,line=lineno,pc=pc,source=name(line)))
records.sort(key=lambda x:x['B']);indices=[x['B'] for x in records]
def source(n):
 i=bisect.bisect_right(indices,n)-1;return records[i] if i>=0 else {}
counts=collections.Counter(); by_pc=collections.Counter(); fields=collections.defaultdict(collections.Counter); instructions={}
pat=re.compile(r'^(\d+): \(([a-f0-9]{2})\) (.*)'); tokens=re.compile(r'(R\d+(?:_w)?|fp-\d+(?:_w)?)=')
with gzip.open('/workspaces/kprog-raw/atetframe187/diagnostic/full-state.log.gz','rt',errors='replace') as f:
 for line in f:
  m=pat.match(line)
  if not m:continue
  n=int(m[1]);pc=source(n).get('pc')
  if pc not in (0x1918,0x191c,0x1920,0x1924):continue
  counts[n]+=1;by_pc[pc]+=1;instructions.setdefault(n,line.split(';',1)[0].strip())
  if ';' in line:
   state=line.split(';',1)[1].strip();ms=list(tokens.finditer(state))
   for i,t in enumerate(ms):
    value=state[t.end():ms[i+1].start() if i+1<len(ms) else len(state)].strip()
    if len(fields[n,t[1]])<64:fields[n,t[1]][value]+=1
report=dict(source_commit='8fbcedb05c57564f4429ced59f1fa094930704cd',request='post-JJoagQ',captured_focus_visits=sum(counts.values()),visits_by_native_pc={hex(k):v for k,v in by_pc.items()},instructions=[dict(B=n,visits=counts[n],instruction=instructions[n],native_pc=hex(source(n)['pc']),fields={k:dict(v) for (b,k),v in fields.items() if b==n}) for n in sorted(counts) ])
(R/'state-class-evidence.json').write_text(json.dumps(report,indent=2)+'\n')
print('Focus visits',sum(counts.values()),'per PC',report['visits_by_native_pc'])
print('Captured pointer selector states',sum(1 for n in counts if 116548<=n<=116560))
