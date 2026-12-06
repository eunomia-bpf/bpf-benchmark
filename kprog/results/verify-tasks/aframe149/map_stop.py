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
(R/'stop-source-map.json').write_text(json.dumps(mapped(8043),indent=2)+'\n')
print(json.dumps(mapped(8043)))
