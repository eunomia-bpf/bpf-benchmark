import sys,importlib.util
sys.path[:0]=['kprog','kprog/arm64/micro-prog']
spec=importlib.util.spec_from_file_location('check_copy21','kprog/arm64/micro-prog/generate_micro_sim_proofs.py');m=importlib.util.module_from_spec(spec);sys.modules[spec.name]=m;spec.loader.exec_module(m)
body=[('mov',('x9','xzr')),('mov',('x25','x28')),('cmp',('x9','#0xfff')),('b.eq',('f64',)),('ldrb',('w10','[x8, x9]')),('strb',('w10','[x0, x9]')),('add',('x9','x9','#0x1')),('tst',('w10','#0xff')),('b.ne',('da4',))]
def check(body,incoming=()):
 ins=[m.NativeInsn(0xd9c+4*i,op,args,'') for i,(op,args) in enumerate(body)]
 lines=[];m.append_bounded_copy(lines,2,set(),isa=m,insns=ins,incoming=set(incoming),headlen_incoming={0xda4:{0xdbc}},all_addrs={0xdc0,0xf64,*[x.addr for x in ins]})
 return any('COPY_READONLY8_INTO' in x for x in lines)
assert check(body)
assert not check(body,{0xda0})
for reg in ['x9','w9']:
 b=body.copy();b[1]=('mov',(reg,'x28'))
 assert not check(b)
assert not check(body,{0xdb0})
print('copy matcher: independent move accepted; counter overwrite and entered prefix/body declined')
