from pathlib import Path
import sys,json,bisect,re,collections
sys.path.insert(0,'/workspaces/kprog-raw/aframe147')
from btf_rows import rows
R=Path('/workspaces/kprog-raw/aframe149');rr=rows(Path('/workspaces/kprog-raw/aframe148/gen/arm64_qemu_corpus_19700101_000002_713901-post-TNNfTY/trusted_arm64.bpf.o'))
source=Path('/var/tmp/kprog-tmp/aframe149/post-TNNfTY.c').read_text().splitlines()
def mapped(n):
 i=bisect.bisect_right([r['B'] for r in rr],n)-1
 v=dict(rr[i]);v['query_B']=n
 # Locate the exact retained source row before using its native instruction comment.
 matches=[k for k,l in enumerate(source) if l.strip()==v['text'].strip()]
 at=v['line']-1
 if at>=len(source) or source[at].strip()!=v['text'].strip():
  at=min(matches,key=lambda k:abs(k-at)) if matches else -1
 v['rendered_line']=at+1
 v['P']=next((l.strip() for l in reversed(source[max(0,at-100):at+1]) if re.search(r'/\* 0x[0-9a-f]+:',l)),None) if at>=0 else None
 return v
report=json.loads((R/'histogram.json').read_text());out={'retained_B_source_commit':'0c6acf17dbe1f158b5fbe2d86ce688d779928c19','stop':mapped(8043),'hot':[]}
for item in report['top']:
 v=mapped(item['B']);v.update(visits=item['visits'],instruction=item['instruction'],differing=item['differing']);out['hot'].append(v)
(R/'instruction-evidence.json').write_text(json.dumps(out,indent=2)+'\n')
for v in [out['stop']]+out['hot'][:5]: print('B',v['query_B'],'visits',v.get('visits'),v['P'],v['text'].strip()[:110])
