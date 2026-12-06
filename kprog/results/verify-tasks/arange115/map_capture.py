from pathlib import Path
import bisect,json,struct,datetime
from elftools.elf.elffile import ELFFile
R=Path('/workspaces/kprog-raw/arange115')
key='arm64_qemu_corpus_19700101_000003_665543-post-3JT6pR'
B=Path('/workspaces/kprog-raw/arange113/gen')/key/'trusted_arm64.bpf.o'
N=json.loads(Path('/workspaces/kprog-raw/arange112/native-source-map.json').read_text())
with B.open('rb') as f:
 e=ELFFile(f);btf=e.get_section_by_name('.BTF').data();ext=e.get_section_by_name('.BTF.ext').data()
 h=struct.unpack_from('<HBBIIIII',btf);strings=btf[h[3]+h[6]:h[3]+h[6]+h[7]]
 def s(o):return strings[o:strings.index(b'\0',o)].decode(errors='replace')
 hx=struct.unpack_from('<HBBIIIII',ext);pos=hx[3]+hx[6];end=pos+hx[7];size=struct.unpack_from('<I',ext,pos)[0];pos+=4;sections={}
 while pos<end:
  sec,n=struct.unpack_from('<II',ext,pos);pos+=8;rows=[]
  for _ in range(n):
   off,file,line,num=struct.unpack_from('<IIII',ext,pos);pos+=size
   rows.append(dict(B=off//8,line=s(line),line_number=num>>10,file=s(file)))
  sections[s(sec)]=rows
 base=e.get_section_by_name('kprobe/trusted').data_size//8
 def mapping(n):
  sec='.text' if n>=base else 'kprobe/trusted';index=n-base if sec=='.text' else n
  rows=sections[sec];i=bisect.bisect_right([r['B'] for r in rows],index)-1
  row=dict(rows[i]);row.update(B=n,source_B=rows[i]['B'],section=sec,native_candidates=N.get(row['line'].strip(),[]))
  row['nearby_native_rows']=[dict(source_B=r['B'],line_number=r['line_number'],native_candidates=N[r['line'].strip()]) for r in rows[max(0,i-3):i+4] if r['line'].strip() in N]
  return row
 endpoint=mapping(165635)
 assert endpoint['source_B']==165561 and endpoint['line_number']==8832
 assert any(v['P']=='0xbf8' for v in endpoint['native_candidates'])
 if not (R/'histogram.json').exists():
  (R/'mapping-check.json').write_text(json.dumps(endpoint,indent=2)+'\n');print('mapping check: B165635 -> generated line 8832 -> P0xbf8')
 else:
  histogram=json.loads((R/'histogram.json').read_text())
  mapped=[]
  for item in histogram['top']:
   v={k:x for k,x in item.items() if k!='sample_states'};v['mapping']=mapping(item['B']);mapped.append(v)
  report=dict(diagnostic_only=True,indexed_verdict_unchanged=True,source_commit='9fc9765c33ca89d2139013baddb64037c1319e9e',request=key,captured_instruction_visits=histogram['captured_instruction_visits'],distinct_instructions=histogram['distinct_instructions'],target_B_interval=[165561,165640],region_counts=histogram['region_counts'],hotspots=mapped)
  (R/'instruction-evidence.json').write_text(json.dumps(report,indent=2)+'\n')
  (R/'analysis.done').write_text(datetime.datetime.now(datetime.timezone.utc).isoformat()+'\n')
  region=sorted((v for v in mapped if 165561<=v['B']<=165640),key=lambda v:-v['visits'])
  for v in region[:5]:print('B'+str(v['B']),'visits',v['visits'],'native',[x['P'] for x in v['mapping']['native_candidates']],'differing',','.join(v['differing']))
