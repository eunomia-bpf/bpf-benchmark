from pathlib import Path
p=Path('/workspaces/repository/kprog/formal/KProgFormal/ClightRefinement/X86ProducerFirstInput.lean')
s=p.read_text()
anchor='import KProgFormal.ClightRefinement.X86ProducerInitialPrefix\n'
assert s.startswith(anchor) and 'noncomputable section' not in s
p.write_text(s.replace(anchor,anchor+'\nnoncomputable section\n',1))
p=Path('/workspaces/repository/kprog/formal/KProgFormal/ClightRefinement/X86ProducerFirstInputPrefix.lean')
s=p.read_text().replace('kind-6 external Callstate in the imported Clight transition closure, preserving all constructed\nreadbacks, the derived shared tag-word read, current typed inputs/rights and the genuine caller continuation.', 'kind-6 external Callstate in the imported Clight transition closure, preserving\nall constructed readbacks, the derived shared tag-word read, current typed\ninputs/rights and the genuine caller continuation.')
p.write_text(s)
