from pathlib import Path
import re,subprocess,json
r=Path('/workspaces/kprog-raw/arange141');scratch=Path('/var/tmp/kprog-tmp/arange141')
s=(scratch/'post-fSeJSO.focused.c').read_text()
expressions=re.findall(r'__u32 __a64_copy_trips = (.*);',s)
expr=next(x for x in expressions if 'ARM64_X25' in x)
assert expr.startswith('(__u32)ARM64_SIM_L_READ_REG(')
code="""#include <stdint.h>
#include <stdio.h>
typedef uint32_t __u32;
#define ARM64_SIM_L_READ_REG(r) raw
int main(void) {
 uint64_t high[] = {0,1,7,8,0xffffffffULL};
 for (unsigned h=0;h<5;h++) for (unsigned n=0;n<4096;n++) {
  uint64_t raw=(high[h]<<32)|n;
  uint32_t trips = EXPRESSION;
  if (!trips) trips=1;
  uint32_t expected=n/8; if(!expected)expected=1;
  if(trips!=expected)return 1;
 }
 puts("20480 native W operand-width cases passed");
}
""".replace('EXPRESSION',expr)
source=scratch/'operand-width.c';binary=scratch/'operand-width';source.write_text(code)
subprocess.run(['cc','-O2','-Wall','-Werror',str(source),'-o',str(binary)],check=True,stdin=subprocess.DEVNULL)
x=subprocess.run([str(binary)],capture_output=True,text=True,check=True,stdin=subprocess.DEVNULL)
(r/'operand-width-tests.json').write_text(json.dumps(dict(status='passed',cases=20480,expression=expr,output=x.stdout.strip()),indent=2)+'\n')
print(x.stdout.strip());binary.unlink();source.unlink()
