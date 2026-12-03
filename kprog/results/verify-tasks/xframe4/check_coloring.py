import importlib.util, json, sys
from pathlib import Path
w=Path('/var/tmp/kprog-worktrees/kprog-xframe4')
sys.path.insert(0,str(w/'kprog/x86/micro-prog'))
sys.path.insert(0,str(w/'kprog'))
from x86_abi import color_stack_words
def node(reads=(), writes=(), kills=(), successors=()):
    return dict(reads=set(reads),writes=set(writes),kills=set(kills),successors=set(successors))
cases={}
a={0:node(writes=(-8,),kills=(-8,),successors=(1,)),1:node(reads=(-8,),successors=(2,)),2:node(writes=(-16,),kills=(-16,),successors=(3,)),3:node(reads=(-16,))}
c=color_stack_words(a,[-8,-16]); assert len(set(c.values()))==1
cases['disjoint_lifetimes']=c
a[1]['successors']={2}; a[3]['reads']={-8,-16}
c=color_stack_words(a,[-8,-16]); assert len(set(c.values()))==2
cases['overlapping_lifetimes']=c
a={0:node(writes=(-16,),successors=(1,)),1:node(reads=(None,))}
c=color_stack_words(a,[-8,-16]); assert len(set(c.values()))==2
cases['unknown_alias']=c
a={0:node(writes=(-16,),successors=(1,)),1:node(reads=(-8,))}
c=color_stack_words(a,[-8,-16]); assert len(set(c.values()))==2
cases['dead_write_conflicts_with_live_value']=c
print(json.dumps(cases,indent=2))
