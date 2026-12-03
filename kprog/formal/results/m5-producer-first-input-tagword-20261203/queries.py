from pathlib import Path
d=Path('/workspaces/.agent-state/kprog-lanes/coordinator/cx/formal41')
old=Path('/workspaces/repository/kprog/formal/results/m5-producer-initial-prefix-tagword-20261203/PublicQueries.lean').read_text()
text='import KProgFormal.ClightRefinement.X86ProducerFirstInputPrefix\n'+old
for name in ['X86ProducerFirstInput.input_binding','X86ProducerFirstInput.enter','X86ProducerFirstInputPrefix.from_call']:
 text+='\n#check KProgFormal.ClightRefinement.'+name+'\n#print axioms KProgFormal.ClightRefinement.'+name+'\n'
(d/'PublicQueries.lean').write_text(text)
