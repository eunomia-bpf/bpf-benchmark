from pathlib import Path
import re,subprocess
W=Path('/var/tmp/kprog-worktrees/kprog-atetcopy19');R=Path('/workspaces/kprog-raw/atetcopy19');M=Path('/workspaces/repository')
p=W/'kprog/arm64/arm64_sim_local_bpf.h';s=p.read_text()
s=re.sub(r'<<<<<<< ours\n(.*?)=======\n.*?>>>>>>> theirs\n',lambda m:m[1],s,flags=re.S)
a=s.index('#define ARM64_SIM_A64_CMP_BRANCH_AFTER');b=s.index('/* The existing CMP tests',a)
part=s[a:b].replace(') goto LABEL;',') { EFFECT; goto LABEL; }')
for width in ('32','64'):
 duplicate='            } else if ((COND) == ARM64_COND_LT) { \\\n                if ((__s'+width+')__a64_cmp_lhs < (__s'+width+')__a64_cmp_rhs) { EFFECT; goto LABEL; } \\\n'
 assert part.count(duplicate)==2
 start=part.rindex(duplicate);part=part[:start]+part[start:].replace(duplicate,'',1)
s=s[:a]+part+s[b:];p.write_text(s)
p=W/'kprog/arm64/micro-prog/generate_micro_sim_proofs.py';s=p.read_text()
pattern=r'<<<<<<< ours\n(.*?)=======\n(.*?)>>>>>>> theirs\n'
def resolve(m):
 added=m[2].split("            if insn.mnemonic == 'cmp' and index + 1")[0]
 return added+m[1]
s,n=re.subn(pattern,resolve,s,flags=re.S);assert n==1;p.write_text(s)
subprocess.run(['git','add','kprog/arm64/arm64_sim_local_bpf.h','kprog/arm64/micro-prog/generate_micro_sim_proofs.py'],cwd=W,check=True)
subprocess.run(['git','diff','--cached','--check'],cwd=W,check=True)
compile(s,str(p),'exec')
(R/'candidate.patch').write_bytes(subprocess.check_output(['git','diff','HEAD','--','kprog/arm64'],cwd=W))
(R/'requests.tsv').write_bytes((M/'kprog/results/verify-tasks/atetcopy/continuation18-requests.tsv').read_bytes())
for name in ('generate.sh','package.py','spark-load.py','spark-unpack.py'):
 s=(M/'kprog/results/verify-tasks/atetcopy'/('continuation18-'+name)).read_text().replace('atetcopy17','atetcopy19')
 if name=='spark-load.py':s=s.replace("status=WS/'kprog-raw/atetcopy/continuation16/load.status'","status=WS/'kprog-raw/atetcopy19/load.status'")
 (R/name).write_text(s)
