from pathlib import Path
import subprocess, tempfile, json
w = Path(__file__).resolve().parents[4]
s = (w / 'kprog/arm64/arm64_sim_local_bpf.h').read_text()
a = s.index('        __u32 __a64_srt_distinct =')
b = s.index('\n\t} while (0)', a)
body = s[a:b].replace(chr(92), '').replace('(OUTPUT)', 'output')
source = '#include <stdint.h>\ntypedef uint32_t __u32;\ntypedef uint8_t __u8;\n'
source += '__u8 normalize(__u8 __a64_srt_tag) { __u8 output;\n' + body + '\nreturn output; }\n'
source += '#ifndef __BPF__\nint main(void) { for (unsigned tag=0; tag<256; ++tag) { unsigned expected=(tag==ARM64_SIM_STACK_SAVED_SCALAR || tag==ARM64_SIM_STACK_SAVED_SCALAR32) ? 0 : tag; if (normalize(tag)!=expected) return 1; } return 0; }\n#endif\n'
with tempfile.TemporaryDirectory() as tmp:
 p=Path(tmp);(p/'tag.c').write_text(source)
 for a,b in [(11,12),(0,0)]:
  subprocess.run(['gcc','-O2','-fsanitize=undefined,address',f'-DARM64_SIM_STACK_SAVED_SCALAR={a}',f'-DARM64_SIM_STACK_SAVED_SCALAR32={b}',str(p/'tag.c'),'-o',str(p/'tag')],check=True,stdin=subprocess.DEVNULL)
  subprocess.run([str(p/'tag')],check=True,stdin=subprocess.DEVNULL)
print(json.dumps({'status':'passed','cases':512,'checks':['all byte tags','packed and scalar metadata modes','address and undefined-behavior sanitizers']}))
