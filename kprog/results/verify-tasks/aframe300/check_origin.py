from pathlib import Path
import re,json
R=Path('/workspaces/kprog-raw/aframe300');S=Path('/var/tmp/kprog-tmp/aframe296')
a=(S/'retained.bpf.c').read_text().splitlines();b=(S/'candidate.bpf.c').read_text().splitlines()
oldlines=[108475,70488,32474];newlines=[108511,70516,32498]
assert all(a[x-1]==b[y-1] for x,y in zip(oldlines,newlines))
checks=[]
for kind,p,label,origin in [('old','/var/tmp/kprog-tmp/aframe294/generated-final.ll','cond.false2920780.i.i',oldlines),('new','/var/tmp/kprog-tmp/aframe300/final.ll','cond.false2900144.i.i',newlines)]:
 s=Path(p).read_text();m=re.search(r'^'+re.escape(label)+r':[^\n]*\n([^\n]*)',s,re.M);assert m
 instruction=m[1];assert re.search(r'= add i64 %[^,]+, 288, !dbg !(\d+)',instruction)
 md=dict(re.findall(r'^!(\d+) = ([^\n]*)',s,re.M));k=re.search(r'!dbg !(\d+)',instruction)[1];lines=[]
 for _ in range(8):
  v=md[k];lines.append(int(re.search(r'line: (\d+)',v)[1]));n=re.search(r'inlinedAt: !(\d+)',v)
  if not n:break
  k=n[1]
 assert lines==origin,(kind,lines,origin)
 checks.append(dict(version=kind,focus=label,source_origin=lines,first_operation='add i64 base, 288'))
(R/'origin-checks.json').write_text(json.dumps(checks,indent=2)+'\n');print('Residual block source-origin correspondence: pass')
