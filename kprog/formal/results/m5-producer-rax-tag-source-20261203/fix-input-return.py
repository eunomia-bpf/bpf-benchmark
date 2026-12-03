from pathlib import Path
p=Path('/workspaces/repository/kprog/formal/KProgFormal/ClightRefinement/X86ProducerInputReturn.lean')
s=p.read_text();assert 'noncomputable section' not in s
s=s.replace('\nnamespace KProgFormal','\nnoncomputable section\n\nnamespace KProgFormal',1)
p.write_text(s)
