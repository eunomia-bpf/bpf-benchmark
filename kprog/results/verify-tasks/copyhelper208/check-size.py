from pathlib import Path
import ast,functools,sys
from types import SimpleNamespace as N
sys.path.insert(0,'/var/tmp/kprog-worktrees/kprog-copyhelper208/kprog')
import verifier_shaping as v
source=Path('/var/tmp/kprog-worktrees/kprog-copyhelper208/kprog/verifier_shaping.py').read_text()
outer=next(x for x in ast.parse(source).body if isinstance(x,ast.FunctionDef) and x.name=='x86_stack_reload_bounds')
node=next(x for x in outer.body if isinstance(x,ast.FunctionDef) and x.name=='helper_size_bound')
def run(values=(2,16),bad=None):
 isa=N(reg_info=lambda a:('X86_RSI',32,0) if a=='esi' else ('X86_RSI',16,0) if a=='si' else None,is_int=lambda a:a.lstrip('-').isdigit())
 def inst(pc,value):return N(effects=N(writes=(('X86_RSI',32),)),operands=('si' if bad=='partial' and pc==2 else 'esi',str(value)),mnemonic='add' if bad=='clobber' and pc==2 else 'mov')
 ns=dict(cache=functools.cache,predecessors={4:{1,2}},by={1:inst(1,values[0]),2:inst(2,values[1])},isa=isa)
 if bad=='entry':ns['predecessors'][4].add(3);ns['by'][3]=N(effects=N(writes=()),operands=(),mnemonic='nop')
 if bad=='unknown':ns['by'][2].effects=None
 exec(compile(ast.Module(body=[node],type_ignores=[]),'size-proof','exec'),ns)
 return ns['helper_size_bound'](4,'X86_RSI')
assert run()==16
assert run((0,2))==2
for bad in ('partial','clobber','entry','unknown'):assert run(bad=bad) is None,bad
for values in ((-1,16),(2,2**32)):assert run(values) is None,values
print('Reaching-length proof: 2 finite-bound cases and 6 unknown-definition cases pass')
