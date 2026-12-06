from pathlib import Path
import json,bisect,collections
R=Path('/workspaces/kprog-raw/agenerr99')
h=json.loads((R/'histogram.json').read_text());m=json.loads(Path('/workspaces/kprog-raw/agenerr98/mapping-index.json').read_text())
rows=m['sections'][m['main']];positions=[r['B'] for r in rows]
labels=sorted(m['labels'],key=lambda r:r['line']);lines=[r['line'] for r in labels]
for r in h['top']:
 i=bisect.bisect_right(positions,r['B'])-1
 if i<0:continue
 loc=rows[i];j=bisect.bisect_right(lines,loc['line'])-1
 r['source']=loc
 if j>=0:
  r['native_label']=labels[j];r['P']=labels[j]['P'];r['native']=m['native'].get(hex(int(r['P'],16)))
summary={'request':'arm64_qemu_corpus_19700101_000002_713901-post-xKDiTz','source_commit':'5f6dbc66afc50392a7d6376efe89dfafee7173a3','verification_commit':'5f6dbc66afc50392a7d6376efe89dfafee7173a3','diagnostic_only':True,'retained_verdict':'refused','captured_instruction_visits':h['captured_instruction_visits'],'distinct_instructions':h['distinct_instructions'],'top':[ {k:v for k,v in r.items() if k not in ('sample_states','differing')} for r in h['top']]}
(R/'instruction-evidence.json').write_text(json.dumps(summary,indent=2)+'\n');(R/'histogram-mapped.json').write_text(json.dumps(h,indent=2)+'\n')
print('captured visits',h['captured_instruction_visits'],'distinct instructions',h['distinct_instructions'])
for r in h['top'][:8]:print('B',r['B'],'visits',r['visits'],'P',r.get('P'),'native',r.get('native'))
