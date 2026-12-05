exec(open('/workspaces/kprog-raw/xtetfilter14/trace.py').read().split('s=t.gen.render_program')[0])
import verifier_shaping as v
fn=v.x86_loop_length_bound(ins,isa=t.gen)
for n,i in enumerate(ins):
 if 0x2200<=i.addr<=0x2224:print(hex(i.addr),i.mnemonic,i.operands,'rdx',fn(n,'X86_RDX'),'rax',fn(n,'X86_RAX'))
print('lea parsed',t.gen.parse_mem_terms('[rax*4+0x4]'))
