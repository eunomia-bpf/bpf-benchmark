from pathlib import Path
from elftools.elf.elffile import ELFFile
import json,struct,sys,re,bisect
W=Path('/var/tmp/kprog-worktrees/kprog-xlsframe99');sys.path.insert(0,str(W/'kprog/x86'))
import trusted_specializer as t
B=Path(sys.argv[1]);summary=Path(sys.argv[2]);dest=Path(sys.argv[3]);old=len(sys.argv)>4
if old:
 import x86_word_copy
 x86_word_copy.lower_word_copies=lambda text,*a,**kw:text
ins,functions,end,rodata=t.gen.parse_native_linked_program('trusted_x86',B.parent)
ctx=json.loads(Path('/workspaces/kprog-raw/xlsframe93/context.json').read_text())
s=t.gen.render_program('trusted_x86',ins,functions,kind=t.context_kind(2),exit_addr=end,rodata16=rodata,program_section='kprobe/trusted',trusted_map_bindings=[dict(native_symbol=m['name'],value_offset=m.get('value_offset')) for m in ctx['maps']])
s=t.x86_affine_ranges(s,[ins,*functions.values()],isa=t.gen)
s=s.replace('\nx86_l_','\n'+'\n'.join(t.x86_range_identity_declarations())+'x86_l_',1)
lines=s.splitlines();native='';P={}
for n,l in enumerate(lines,1):
 if '/* 0x' in l:native=l.strip()
 P[n]=native

import gzip,collections
R=Path('/workspaces/kprog-raw/xlsframe99')
sys.path.insert(0,'/workspaces/kprog-raw/xlsframe98/diagnostic')
from btf_lines import records
rows=records['kprobe/trusted'];indices=[r[0] for r in rows]
pat=re.compile(r'^(\d+): \(([a-f0-9]{2})\) (.*)')
counts=collections.Counter();insns={};tail=collections.deque(maxlen=8)
with gzip.open('/workspaces/kprog-raw/xlsframe98/diagnostic/full-state.log.gz','rt',errors='replace') as f:
 for line in f:
  tail.append(line[:300].rstrip('\n\0'))
  m=pat.match(line)
  if m:
   n=int(m[1]);counts[n]+=1;insns.setdefault(n,line.split(';')[0].strip())
with B.open('rb') as f:
 e=ELFFile(f);section=e.get_section_by_name('kprobe/trusted');slots=section.data_size//8
 groups=collections.defaultdict(list)
 for n,count in counts.items():
  pos=bisect.bisect_right(indices,n)-1
  if pos>=0:groups[pos].append((n,count))
 sites=[]
 for pos,items in groups.items():
  at,line,source=rows[pos];match=0<line<=len(lines) and lines[line-1].strip()==source.strip()
  candidates=[j for j,text in enumerate(lines,1) if text.strip()==source.strip()] if not match else [line]
  resolved=candidates[0] if len(candidates)==1 else (line if match else None)
  sites.append(dict(BTF_B=at,line=line,source=source,P=P.get(resolved) if resolved else None,source_line_matches=match,resolved_line=resolved,mapping_basis='same line and source' if match else ('unique source match' if resolved else 'unresolved'),peak_visits=max(c for n,c in items),captured_visits=sum(c for n,c in items),B_first=min(n for n,c in items),B_last=max(n for n,c in items)))
 sites.sort(key=lambda x:(-x['peak_visits'],-x['captured_visits']))
 evidence=dict(request='post-LSEu4v',source_commit='f47f805798580cb374e8725aeba0450e66f299af',restored_commit='841e8b2e09',diagnostic_only=True,indexed_verdict_unchanged=True,capture_path='/workspaces/kprog-raw/xlsframe98/diagnostic/full-state.log.gz',capture_bytes=1073741823,processed=16777217,first_stopping_B=202006,rounded_chain=512,captured_instruction_records=sum(counts.values()),distinct_captured_B=len(counts),section_slots=slots,coverage='Retained rotating buffer only; counts outside this buffer are unavailable.',all_captured_counts='captured-counts.tsv',top_sites=sites[:20],final_report=list(tail))
 (R/'instruction-evidence.json').write_text(json.dumps(evidence,indent=2)+'\n')
 with (R/'captured-counts.tsv').open('w') as out:
  out.write('B\tcaptured_visits\n')
  for n,c in sorted(counts.items()):out.write(f'{n}\t{c}\n')
 (R/'captured-sites.json').write_text(json.dumps(sites,indent=2)+'\n')
 print('records',sum(counts.values()),'distinct',len(counts),'section_slots',slots)
 for site in sites[:6]:print('B',site['BTF_B'],'peak',site['peak_visits'],'captured',site['captured_visits'],'native',site['P'],'source_match',site['source_line_matches'])
