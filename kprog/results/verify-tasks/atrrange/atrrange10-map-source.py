from pathlib import Path
import sys,json,re,hashlib
W=Path('/var/tmp/kprog-worktrees/kprog-atrrange10');D=Path('/workspaces/kprog-raw/atrrange/atrrange10')
sys.path.insert(0,str(W/'kprog'));import trusted_service;sys.path.insert(0,str(W/'kprog/arm64'));import trusted_specializer as s
row=(D/'probe.tsv').read_text().strip().split('\t');meta=trusted_service.normalize(json.loads(Path(row[5]).read_text()))
proof=Path('/workspaces/kprog-raw/atrrange/atrrange6/gen-v5')/(row[0]+'-'+row[2])
functions,rodata=s.gen.parse_native_linked_program(s.gen.Bench('trusted_arm64',row[3],'raw'),proof)
text=s.gen.render_program('trusted_arm64',row[3],functions,s.context_kind(meta['prog_type']),rodata16=rodata,linked_exit=True,program_section=meta['section'],trusted_map_bindings=[dict(native_symbol=m['name'],value_offset=m.get('value_offset')) for m in meta['maps']])
text=text.replace('#include "../arm64_sim_local_bpf.h"','#include '+json.dumps(str(W/'kprog/arm64/arm64_sim_local_bpf.h')))
lines=text.splitlines();md5=hashlib.md5(text.encode()).hexdigest();(Path('/var/tmp/kprog-tmp/atrrange10')/'reconstructed.bpf.c').write_text(text)
r=json.loads((D/'branch-diagnostic.json').read_text());expected=re.search(r'md5 0x([0-9a-f]+)',r['source_files']['3'])[1]
assert md5==expected,(md5,expected)
r['generated_source_md5']=md5
for e in r['out_of_range_short_edges']:
 n=e['source_location']['line'];prev=next((x for x in reversed(lines[:n]) if re.match(r'arm64_l_[0-9a-f]+:',x)),None)
 e['P_label']=prev;e['generated_C_line']=lines[n-1].strip()
n=420;r['target_source']={'line':n,'P_label':next((x for x in reversed(lines[:n]) if re.match(r'arm64_l_[0-9a-f]+:',x)),None),'generated_C_line':lines[n-1].strip()}
(D/'branch-diagnostic.json').write_text(json.dumps(r,indent=2)+'\n')
print('post-RWetOk: mapped %d long edges; generated-source MD5 matches diagnostic'%len(r['out_of_range_short_edges']))
