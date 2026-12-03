from pathlib import Path
root=Path('/workspaces/repository/kprog/formal/KProgFormal/ClightRefinement')
for name in ['X86ProducerGprLayout','X86ProducerGprAddress','X86ProducerGprStore','X86ProducerRaxReturn','X86ProducerRaxPrefix']:
 p=root/(name+'.lean');s=p.read_text();assert 'noncomputable section' not in s
 s=s.replace('\nnamespace KProgFormal','\nnoncomputable section\n\nnamespace KProgFormal',1)
 s=s.replace('Fin 24','Fin 19')
 p.write_text(s)
for name in ['X86ProducerGprStore','X86ProducerRaxReturn','X86ProducerRaxPrefix']:
 p=Path('/var/tmp/kprog-tmp/formal42/lean/KProgFormal/ClightRefinement')/(name+'.olean')
 if p.is_symlink():p.unlink()
