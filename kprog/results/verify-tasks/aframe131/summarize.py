from pathlib import Path
import bisect,collections,json,re
R=Path('/workspaces/kprog-raw/aframe131')
native_rows=json.loads((R/'native-source-locations.json').read_text())
native_lines=[n['line'] for n in native_rows]
sections=json.loads((R/'btf-source-ranges.json').read_text())
from elftools.elf.elffile import ELFFile
obj=Path('/workspaces/kprog-raw/aframe129/gen-specialized/arm64_qemu_corpus_19700101_000002_713901-post-TNNfTY/trusted_arm64.bpf.o')
with obj.open('rb') as f:base=ELFFile(f).get_section_by_name('kprobe/trusted').data_size//8
counts={int(a):int(b) for a,b in (line.split('\t') for line in (R/'instruction-visits.tsv').read_text().splitlines()[1:])}
by_native=collections.Counter();ranges=collections.defaultdict(list)
for B,c in counts.items():
 sec='.text' if B>=base else 'kprobe/trusted';idx=B-base if B>=base else B
 rows=sections[sec];q=bisect.bisect_right([r['B'] for r in rows],idx)-1
 if q<0:continue
 r=rows[q]
 if not r['file'].endswith('trusted_arm64.bpf.c'):continue
 at=bisect.bisect_right(native_lines,r['line'])-1
 n=native_rows[at] if at>=0 else None
 if n:by_native[n['P']]+=c;ranges[n['P']].append((B,c))
summary={'diagnostic_only':True,'candidate_commit':'1a379a3ce081b0a13fb99e560e83b1e1b8ab7971','captured_instruction_visits':sum(counts.values()),'distinct_instructions':len(counts),'leading_native_ranges':[],'selected_native_ranges':[]}
for dest,keys in [('leading_native_ranges',[n for n,c in by_native.most_common(12)]),('selected_native_ranges',['0x21d0','0x3318','0x332c'])]:
 for p in keys:
  rows=ranges[p];summary[dest].append({'P':p,'visits':by_native[p],'captured_B_count':len(rows),'top_B':sorted(rows,key=lambda x:-x[1])[:6]})
(R/'analysis-summary.json').write_text(json.dumps(summary,indent=2)+'\n')
print('Captured instruction visits',sum(counts.values()),'distinct',len(counts))
for r in summary['leading_native_ranges'][:6]+summary['selected_native_ranges']:print(r['P'],'visits',r['visits'],'top B',r['top_B'][:2])
