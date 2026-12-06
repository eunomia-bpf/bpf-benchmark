from pathlib import Path
import subprocess,json,bisect,datetime,collections
R=Path('/workspaces/kprog-raw/arange103')
with (R/'analysis-repaired.log').open('xb') as f:
 subprocess.run(['python3',str(R/'analyze.py')],stdout=f,stderr=subprocess.STDOUT,check=True,stdin=subprocess.DEVNULL)
h=json.loads((R/'histogram.json').read_text());m=json.loads((R/'btf-map.json').read_text());base=m['main_instructions']
rows={s:[r for r in rr if r['line']] for s,rr in m['sections'].items()}
indices={s:[r['B'] for r in rr] for s,rr in rows.items()}
def source(n):
 sec=m['main'] if n<base else '.text';i=n if n<base else n-base;j=bisect.bisect_right(indices[sec],i)-1
 return dict(rows[sec][j],section=sec) if j>=0 else {'section':sec}
for v in h['top']:v['source']=source(v['B'])
groups=collections.Counter()
for n,c in h['all_instruction_counts'].items():
 s=source(int(n));groups[s.get('preceding_native_label','unmapped')]+=c
for rg in h['hot_ranges']:
 top=sorted(((int(n),c) for n,c in h['all_instruction_counts'].items() if rg['first']<=int(n)<=rg['last']),key=lambda v:-v[1])[:3]
 rg['hottest']=[dict(B=n,visits=c,source=source(n)) for n,c in top]
summary=dict(diagnostic_only=True,request='arm64_qemu_corpus_19700101_000003_665543-post-3JT6pR',source_commit='84721d366601e08249ddd00bd45b8ade4e2fb69f',indexed_verdict_unchanged=True,captured_instruction_visits=h['captured_instruction_visits'],distinct_instructions=h['distinct_instructions'],targets=[v for v in h['top'] if 161896<=v['B']<=161909],hot_ranges=h['hot_ranges'],top=h['top'][:24],visits_by_preceding_native_label=dict(groups.most_common()),mapping_note='Labels identify the preceding source label where the BTF line matches the rendered candidate. Counts describe the rotating captured log.')
(R/'analysis-summary.json').write_text(json.dumps(summary,indent=2)+'\n')
(R/'instruction-evidence.json').write_text(json.dumps(summary['targets'],indent=2)+'\n')
(R/'analysis.done').write_text(datetime.datetime.now(datetime.timezone.utc).isoformat()+'\n')
print('analysis complete; see analysis-summary.json')
