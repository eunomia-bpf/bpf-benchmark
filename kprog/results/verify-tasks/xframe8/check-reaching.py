import sys
from pathlib import Path
root=Path(sys.argv[1]).resolve()
sys.path[:0]=[str(root/'kprog'),str(root/'kprog/x86/micro-prog')]
from x86_abi import refine_stack_reads, color_stack_words

def node(reads=(),writes=(),kills=(),successors=()):
    return dict(reads={p for p,w in reads},writes={p for p,w in writes},
                read_widths=set(reads),write_widths=set(writes),kills=set(kills),successors=set(successors))
# A byte load retains a byte save and excludes a reaching qword save.
a={0:node(writes=[(-8,64),(-16,8)],successors=[1]),1:node(reads=[(None,8)])}
assert refine_stack_reads(a,[-8,-16])==set()
assert a[1]['reads']=={-16}
# A later incompatible read makes an indexed byte save dead; native tag
# erasure still kills the earlier full-width representative.
a={0:node(writes=[(-8,64)],successors=[1]),1:node(writes=[(None,8)],successors=[2]),2:node(reads=[(None,64)])}
assert refine_stack_reads(a,[-8])=={1}
assert a[1]['writes']==set() and a[2]['reads']=={-8}
# Definite partial writes kill every saved width of the touched word.
a={0:node(writes=[(-8,8)],successors=[1]),1:node(kills=[-8],successors=[2]),2:node(reads=[(-8,8)])}
assert refine_stack_reads(a,[-8])=={0} and a[2]['reads']==set()
# Join and backedge union retains a save reached only from the loop body.
a={0:node(successors=[1]),1:node(reads=[(None,8)],successors=[2,3]),2:node(writes=[(-8,8)],successors=[1]),3:node()}
assert refine_stack_reads(a,[-8])==set() and a[1]['reads']=={-8}
# Unknown-width consumers retain both saved widths at a control-flow join.
a={0:node(successors=[1,2]),1:node(writes=[(-8,8)],successors=[3]),2:node(writes=[(-16,64)],successors=[3]),3:node(reads=[(None,None)])}
assert refine_stack_reads(a,[-8,-16])==set() and a[3]['reads']=={-8,-16}
print('5 reaching-width cases passed')
