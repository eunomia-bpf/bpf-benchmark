"""Record loop and native stack-SP branch visits for the changed B."""
import json,re
from pathlib import Path
R=Path('/workspaces/kprog-raw/xframe166')
j=json.loads((R/'instruction-evidence.json').read_text());loops=json.loads((R/'loop-head-evidence.json').read_text())
btf=json.loads((R/'btf.json').read_text());source=Path(next(v['file'] for v in btf if v['file'].endswith('trusted_x86.bpf.c')))
s=source.read_text().splitlines();a=s.index('x86_l_1577:');line=next(k+1 for k in range(a+1,min(len(s),a+12)) if 'if (X86_SIM_L_STACK_SP()' in s[k])
groups=[g for g in j['source_groups'] if g['line']==line and g['file']==str(source)]
report=dict(request='post-0s9h2j',generating_commit=j['generating_commit'],terminal=j['terminal'],enclosing_loop=loops['loops'][0],branch_source_line=line,branch_groups=groups,prior_task='xframe165',prior_loop_head=573,prior_loop_body_visits=16688448,prior_branch_line=5871,prior_branch_visits=1695408)
(R/'measured-branch.json').write_text(json.dumps(report,indent=2)+'\n')
print('Loop head',report['enclosing_loop']['head_B'],'header',report['enclosing_loop']['header_visits'],'body',report['enclosing_loop']['body_visits'])
print('Stack-SP branch line',line,'visits',sum(g['visits'] for g in groups),'entries',[(v['B'],v['visits']) for g in groups for v in g['top_B'][:3]])
