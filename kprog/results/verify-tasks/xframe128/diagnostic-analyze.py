from pathlib import Path
from elftools.elf.elffile import ELFFile
import struct,bisect,re,collections,json,gzip
R=Path('/workspaces/kprog-raw/xframe128');D=R/'diagnostic'
G=Path('/workspaces/kprog-raw/xframe127/next/gen/x86_kvm_corpus_20261201_164031_677736-post-0s9h2j')
a=json.loads((G/'artifacts.json').read_text());src=Path('/var/tmp/kprog-tmp/xframe128/rendered.c').read_text().splitlines();native={};pc=None;mnemonic=None
for line,text in enumerate(src,1):
 m=re.search(r'/\* 0x([0-9a-f]+):\s*(.*?)\s*\*/',text)
 if m:pc=int(m[1],16);mnemonic=m[2]
 native[line]=(pc,mnemonic)
with (G/'trusted_x86.bpf.o').open('rb') as f:
 e=ELFFile(f);b=e.get_section_by_name('.BTF').data();ext=e.get_section_by_name('.BTF.ext').data();base=e.get_section_by_name('kprobe/trusted')['sh_size']//8
h=struct.unpack_from('<I',b,4)[0];so,sl=struct.unpack_from('<II',b,16);strings=b[h+so:h+so+sl]
def string(off):return strings[off:strings.index(b'\0',off)].decode(errors='replace')
h=struct.unpack_from('<I',ext,4)[0];lo,ll=struct.unpack_from('<II',ext,16);buf=ext[h+lo:h+lo+ll];size=struct.unpack_from('<I',buf)[0];pos=4;rows=[]
while pos<len(buf):
 sec,count=struct.unpack_from('<II',buf,pos);pos+=8;section=string(sec)
 for i in range(count):
  off,file,line,lc=struct.unpack_from('<IIII',buf,pos);pos+=size
  if section not in ('kprobe/trusted','.text'):continue
  name=string(file);ln=lc>>10;p,m=native.get(ln,(None,None)) if name.endswith('trusted_x86.bpf.c') else (None,None)
  rows.append(dict(B=off//8+(base if section=='.text' else 0),section=section,file=name,text=string(line),line=ln,P=hex(p) if p is not None else None,native=m))
rows.sort(key=lambda x:x['B']);keys=[r['B'] for r in rows];(R/'btf-source-records.json').write_text(json.dumps(rows,indent=2)+'\n')
checks=[dict(line=r['line'],expected=r['text'],actual=src[r['line']-1] if 0<r['line']<=len(src) else None) for r in rows if r['file'].endswith('trusted_x86.bpf.c') and r['line'] and r['text']]
mismatches=[c for c in checks if c['expected'].strip()!=str(c['actual']).strip()]
validation=dict(checked_line_records=len(checks),mismatches=mismatches)
(R/'source-map-validation.json').write_text(json.dumps(validation,indent=2)+'\n')
resolved=0;ambiguous=[]
for r in rows:
 if not r['file'].endswith('trusted_x86.bpf.c') or not r['text'] or not r['line']:continue
 if src[r['line']-1].strip()==r['text'].strip():continue
 matches=[i for i,line in enumerate(src,1) if abs(i-r['line'])<=80 and line.strip()==r['text'].strip()]
 pcs={native.get(i,(None,None))[0] for i in matches}
 if len(pcs)==1 and None not in pcs:
  n=min(matches,key=lambda i:abs(i-r['line']));pc,mnemonic=native[n];r.update(P=hex(pc),native=mnemonic,resolved_line=n);resolved+=1
 else:r.update(P=None,native=None);ambiguous.append(dict(B=r['B'],line=r['line'],text=r['text'],candidate_lines=matches))
validation.update(resolved_shifted_records=resolved,unattributed_records=ambiguous)
(R/'source-map-validation.json').write_text(json.dumps(validation,indent=2)+'\n')
(R/'btf-source-records.json').write_text(json.dumps(rows,indent=2)+'\n')
counts=collections.Counter();inst={};pat=re.compile(r'^(\d+): \(([a-f0-9]{2})\) (.*)');summary=[]
logpath=D/'full-state.log';compressed=not logpath.exists();logpath=logpath if not compressed else D/'full-state.log.gz'
with (gzip.open(logpath,'rt',errors='replace') if compressed else logpath.open('rt',errors='replace')) as f:
 for text in f:
  m=pat.match(text)
  if m:
   n=int(m[1]);counts[n]+=1;inst.setdefault(n,text.strip().split(';')[0])
  elif any(s in text for s in ['processed 167','stack depth','BPF program is too large','verification time']):summary.append(text.strip())
by_pc=collections.Counter();unmapped=0;helper=0;hot=[]
for n,c in counts.items():
 i=bisect.bisect_right(keys,n)-1;r=rows[i] if i>=0 else {};p=r.get('P')
 if p is not None:by_pc[p]+=c
 elif r.get('section')=='.text':helper+=c
 else:unmapped+=c
for n,c in counts.most_common(24):
 i=bisect.bisect_right(keys,n)-1;hot.append(dict(B=n,visits=c,instruction=inst[n],source=rows[i] if i>=0 else {}))
region=[dict(P=p,visits=c) for p,c in by_pc.most_common() if 0x1400<=int(p,16)<=0x1640]
report=dict(diagnostic_only=True,indexed_verdict_unchanged=True,request='post-0s9h2j',source_commit='0d9a8cf0b7638dea903e5a277610cc95119bb9c6',log_storage_bytes=logpath.stat().st_size,log_compressed=compressed,capture_scope='retained rotating log; visit sums cover captured instruction records only',captured_instruction_visits=sum(counts.values()),distinct_instructions=len(counts),region_visits=sum(x['visits'] for x in region),helper_visits=helper,other_unmapped_visits=unmapped,region_native_sites=region,all_native_sites=[dict(P=p,visits=c) for p,c in by_pc.most_common()],hotspots=hot,checker_summary=summary)
(R/'diagnostic-summary.json').write_text(json.dumps(report,indent=2)+'\n');print('captured',report['captured_instruction_visits'],'region',report['region_visits'],'helper',helper)
for r in region[:10]:print(r['P'],r['visits'])
