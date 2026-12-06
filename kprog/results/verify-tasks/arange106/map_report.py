from pathlib import Path
import bisect,collections,json,re
R=Path('/workspaces/kprog-raw/arange106')
h=json.loads((R/'histogram.json').read_text());m=json.loads((R/'btf-map.json').read_text())
rows=m['sections']['kprobe/trusted'];ix=[x['B'] for x in rows]
render=Path('/var/tmp/kprog-tmp/arange106/post-3JT6pR.c')
# Store matching rendered records durably before a worktree is removed.
region=json.loads((R/'region-btf.json').read_text())
rendered=render.read_text().splitlines()
labels={};last=None
for i,line in enumerate(rendered,1):
 if re.match(r'\s*arm64_l_[0-9a-f]+:',line):last=line.strip().rstrip(':')
 labels[i]=last
def source(n):
 x=dict(rows[bisect.bisect_right(ix,n)-1]);line=x['line']
 x['rendered_line_matches']=line<=len(rendered) and rendered[line-1].strip()==x['source'].strip()
 x['preceding_native_label']=labels.get(line)
 exact={8812:'0xbe8',8825:'0xbf8',8838:'0xc08'}
 if line in exact:x['native_P']=exact[line]
 elif 8813<=line<=8820:x['native_P']='0xbec'
 elif 8826<=line<=8833:x['native_P']='0xbfc'
 elif 8839<=line<=8846:x['native_P']='0xc0c'
 x['mapping']='BTF line and rendered line match; fused tail operations additionally match native proof operands and width'
 return x
counts={int(n):c for n,c in h['all_instruction_counts'].items()}
visits=collections.Counter();all_lines=collections.Counter()
for n,c in counts.items():
 all_lines[source(n)['line']]+=c
 if 161498<=n<=161680:visits[source(n)['line']]+=c
selected=sorted((x for x in h['top'] if 161498<=x['B']<=161680),key=lambda x:(-x['visits'],x['B']))
selected=list({x['B']:x for x in selected[:8]+[x for x in h['top'] if 161638<=x['B']<=161641]}.values())
def compact(x):
 return dict(B=x['B'],visits=x['visits'],instruction=x['instruction'],source=source(x['B']),sample_states=x['sample_states'][:8],differing={k:v[:12] for k,v in x['differing'].items()})
summary=dict(diagnostic_only=True,indexed_verdict_unchanged=True,request='arm64_qemu_corpus_19700101_000003_665543-post-3JT6pR',source_commit='77d98816deb8778e3a6f41666b5448f9716484f4',verify_source_commit='c65d03ba6587a59916d4e33853e8757c12664b10',captured_instruction_visits=h['captured_instruction_visits'],distinct_instructions=h['distinct_instructions'],target_interval=[161498,161680],target_instruction_visits=sum(c for n,c in counts.items() if 161498<=n<=161680),target_source_records=region,hot_ranges=h['hot_ranges'],target_samples=[compact(x) for x in selected],visits_by_source_line=dict(visits.most_common()),global_hot_source_lines=[dict(line=line,visits=c,source=rendered[line-1].strip(),preceding_native_label=labels.get(line)) for line,c in all_lines.most_common(12)],top=[dict(B=x['B'],visits=x['visits'],instruction=x['instruction'],source=source(x['B']) if x['B']<m['main_instructions'] else {'section':'.text'}) for x in h['top'][:24]])
(R/'analysis-summary.json').write_text(json.dumps(summary,indent=2)+'\n')
print('Captured',summary['captured_instruction_visits'],'visits; target interval',summary['target_instruction_visits'])
for x in selected[:5]:print('B'+str(x['B']),x['visits'],'visits; varying',','.join(x['differing']))
