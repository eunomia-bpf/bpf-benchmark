from pathlib import Path
import re,json,hashlib,collections
base=Path('/var/tmp/kprog-tmp/allctime5'); raw=Path('/workspaces/kprog-raw/allctime5')
a=Path('/var/tmp/kprog-tmp/allctime/post-7d0EC6.ordered.mir').read_text(); b=(base/'post-7d0EC6.compact.mir').read_text()
pat=re.compile(r'^  !(\d+) = (.*)$',re.M)
def canonical(s):
 nodes=dict(pat.findall(s)); scope_cache={}; loc_cache={}
 def scope(n):
  if n in scope_cache: return scope_cache[n]
  l=nodes[n]; f=re.search(r'file: !(\d+)',l); parent=re.search(r'scope: !(\d+)',l)
  if '!DISubprogram(' in l: result=(nodes[f[1]], n)
  else:
   ff,sp=scope(parent[1]); result=(nodes[f[1]] if f else ff,sp)
  scope_cache[n]=result; return result
 def location(n):
  if n in loc_cache: return loc_cache[n]
  l=nodes[n]
  if not l.startswith('!DILocation('): return '!'+n
  sc=re.search(r'scope: !(\d+)',l); l=re.sub(r'scope: !\d+',lambda m:'scope: '+repr(scope(sc[1])),l)
  l=re.sub(r'inlinedAt: !(\d+)',lambda m:'inlinedAt: '+location(m[1]),l)
  loc_cache[n]=l; return l
 text=''.join(l for l in s.splitlines(keepends=True) if not pat.fullmatch(l.rstrip('\n')))
 return re.sub(r'!(\d+)',lambda m:location(m[1]) if m[1] in nodes else m[0],text)
ca,cb=canonical(a),canonical(b)
record=dict(source_sha256=hashlib.sha256(a.encode()).hexdigest(),candidate_sha256=hashlib.sha256(b.encode()).hexdigest(),nondefinition_text_with_resolved_locations_identical=ca==cb,asm_goto_target_counts=[s.count('inlineasm-br-indirect-target') for s in [a,b]],blockaddress_counts=[s.count('blockaddress(') for s in [a,b]],machine_bodies_without_debug_location_ids_identical=re.sub(r'debug-location !\d+','debug-location !LOC',a.split('\n...\n',1)[1])==re.sub(r'debug-location !\d+','debug-location !LOC',b.split('\n...\n',1)[1]))
import sys
sys.path.insert(0,'/workspaces/repository/kprog')
from verifier_shaping import compact_mir_debug
record['idempotent'] = compact_mir_debug(b) == b
assert record['nondefinition_text_with_resolved_locations_identical'] and record['machine_bodies_without_debug_location_ids_identical'] and record['idempotent'], record
(raw/'provenance-check.json').write_text(json.dumps(record,indent=2)); print(json.dumps(record,indent=2))
