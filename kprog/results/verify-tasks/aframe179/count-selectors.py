import runpy,re,subprocess,json
from pathlib import Path
s=runpy.run_path('/workspaces/kprog-raw/aframe179/check-selectors.py');out={}
body=r'''
__u64 constant_read(union cell **__a64_cells, __u8 **__a64_tag_cells, __s64 __a64_sp) {
 unsigned releases=0;__u64 value; ARM64_SIM_L_READ_REG_RAW_INTO(value,3U);return value;
}
'''
for name,text in [('baseline',s['base']),('candidate',s['candidate'])]:
 start=text.index('#define ARM64_SIM_L_READ_REG_RAW_INTO') if name=='baseline' else text.index('/* Keep decoded register constants')
 src=s['scratch']/(name+'-ir.c');src.write_text(s['prefix']+text[start:text.index('#define ARM64_SIM_L_WRITE_REG_MAP_PTR')]+body)
 ir=s['scratch']/(name+'.ll')
 subprocess.run(['clang-18','-O2','-Xclang','-disable-llvm-passes','-emit-llvm','-S',str(src),'-o',str(ir)],stdin=subprocess.DEVNULL,check=True,capture_output=True)
 ops=re.findall(r'^  (?:%[^=]+ = )?([a-z]+) ',ir.read_text(),re.M)
 from collections import Counter
 out[name]=dict(instructions=len(ops),opcodes=dict(Counter(ops)))
(s['raw']/'selector-ir.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
