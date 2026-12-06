from pathlib import Path
import shutil
R=Path('/workspaces/kprog-raw/atetframe158');T=Path('/workspaces/repository/kprog/results/verify-tasks/agenerr21')
s=(T/'diagnose.py').read_text().replace('/agenerr21','/atetframe158').replace('agenerr21','atetframe158').replace('10.42.1.18:19421','10.42.1.21:20158').replace('/agenerr19/ws','/atetframe156/ws').replace('agenerr19/agenerr19-000.tsv','atetframe156/atetframe156-001.tsv').replace('arm64_qemu_corpus_19700101_000002_713901-post-BYpc61','arm64_qemu_corpus_19700101_000003_665543-post-BZEDvA').replace('kprog-raw/agenerr19/candidate','kprog-raw/atetframe156/gen').replace("'-m','4G'","'-m','16G'").replace('2e91a00da0c256d7d1c9e43529d625f60cca0c08','be19082bf02d7673f3166349c5208fc8a11206cc')
s=s.replace("with (R/'full-state.log').open('rb')", "with (R/'full-state.log').open('rb')")
s=s.replace("(R/'done').write_text('uploaded\\n')", "(R/'full-state.log').unlink()\n(R/'done').write_text('uploaded\\n')")
(R/'diagnose.py').write_text(s);shutil.copyfile(T/'state_log.c',R/'state_log.c')
s=(T/'server.py').read_text().replace('agenerr21','atetframe158').replace('19421','20158');(R/'server.py').write_text(s)
s=(T/'analyze.py').read_text().replace('agenerr21','atetframe158');(R/'analyze.py').write_text(s)
