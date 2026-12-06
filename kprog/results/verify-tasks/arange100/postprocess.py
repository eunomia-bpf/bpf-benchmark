from pathlib import Path
import subprocess,json,bisect,datetime
R=Path('/workspaces/kprog-raw/arange100')
with (R/'analysis.log').open('xb') as f:
 subprocess.run(['python3',str(R/'analyze.py')],stdout=f,stderr=subprocess.STDOUT,check=True,stdin=subprocess.DEVNULL)
h=json.loads((R/'histogram.json').read_text());m=json.loads((R/'btf-map.json').read_text());base=m['main_instructions']
def source(n):
 sec=m['main'] if n<base else '.text';i=n if n<base else n-base;rows=m['sections'][sec];j=bisect.bisect_right([x['B'] for x in rows],i)-1
 return dict(rows[j],section=sec) if j>=0 else {'section':sec}
for v in h['top']:
 v['source']=source(v['B'])
 if 153746<=v['B']<=153751:v['native_loop']='P0xb9c-P0xbb0; copy, cursor update, LS backedge'
for rg in h['hot_ranges']:
 top=sorted(((int(n),c) for n,c in h['all_instruction_counts'].items() if rg['first']<=int(n)<=rg['last']),key=lambda v:-v[1])[:3]
 rg['hottest']=[dict(B=n,visits=c,source=source(n)) for n,c in top]
summary={'diagnostic_only':True,'request':'arm64_qemu_corpus_19700101_000003_665543-post-3JT6pR','source_commit':'cc438c7d685f0bdb3aa4e4dbfffa908b5a6c153f','indexed_verdict_unchanged':True,'captured_instruction_visits':h['captured_instruction_visits'],'distinct_instructions':h['distinct_instructions'],'targets':[x for x in h['top'] if 153746<=x['B']<=153751],'hot_ranges':h['hot_ranges'],'top':h['top'][:24]}
(R/'analysis-summary.json').write_text(json.dumps(summary,indent=2)+'\n')
(R/'instruction-evidence.json').write_text(json.dumps(summary['targets'],indent=2)+'\n')
(R/'analysis.done').write_text(datetime.datetime.now(datetime.timezone.utc).isoformat()+'\n')
print('analysis complete; see analysis-summary.json')
