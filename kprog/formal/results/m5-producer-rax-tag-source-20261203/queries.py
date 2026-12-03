from pathlib import Path
import re
root=Path('/workspaces/repository/kprog/formal')
d=Path(__file__).parent
s=(root/'results/m5-producer-first-input-tagword-20261203/PublicQueries.lean').read_text()
names=['X86ProducerInputReturn','X86ProducerGprLayout','X86ProducerGprAddress']
s=''.join('import KProgFormal.ClightRefinement.'+n+'\n' for n in names)+s
queries=[]
for n in names:
 for th in re.findall(r'^theorem (\w+)',(root/'KProgFormal/ClightRefinement'/(n+'.lean')).read_text(),re.M):
  queries.append('KProgFormal.ClightRefinement.'+n+'.'+th)
s+='\n'+''.join('#print axioms '+q+'\n' for q in queries)
(d/'PublicQueries.lean').write_text(s)
(d/'query-count.txt').write_text(str(27+len(queries))+'\n')
print({'fresh_queries':len(queries),'total_queries':27+len(queries)})
