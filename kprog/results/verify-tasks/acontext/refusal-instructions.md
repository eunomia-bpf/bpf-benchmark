# Refusal instructions

## tail_handle_ipv4_cont (post-1L7O9v)

250: (79) r1 = *(u64 *)(r1 +0)        ; R1=scalar()
251: (55) if r1 != 0x0 goto pc+4      ; R1=0
252: (79) r1 = *(u64 *)(r10 -96)      ; R1=pkt(r=0) R10=fp0 fp-96=pkt(r=0)
253: (61) r6 = *(u32 *)(r1 +30)
invalid access to packet, off=30 size=4, R1(id=0,off=30,r=0)
R1 offset is outside of the packet
verification time 1196 usec
stack depth 152+0
processed 239 insns (limit 16777216) max_states_per_insn 0 total_states 3 peak_states 3 mark_read 0


## tail_handle_ipv4 (post-5OzNAT)

3148: (69) r6 = *(u16 *)(r8 +6)       ; R6=scalar(smin=smin32=0,smax=umax=smax32=umax32=0xffff,var_off=(0x0; 0xffff)) R8=map_value(map=cilium_lb4_serv,ks=12,vs=12)
3149: (57) r6 &= 65535                ; R6=scalar(smin=smin32=0,smax=umax=smax32=umax32=0xffff,var_off=(0x0; 0xffff))
3150: (18) r2 = 0xffff000005c93130    ; R2=map_value(map=.bss.kprog_stac,ks=4,vs=240)
3152: (bf) r1 = r3                    ; R1=map_ptr(map=cilium_ct_any4_,ks=14,vs=56) R3=map_ptr(map=cilium_ct_any4_,ks=14,vs=56)
3153: (0f) r1 += r2
R1 pointer += pointer prohibited
verification time 1396 usec
stack depth 144
processed 903 insns (limit 16777216) max_states_per_insn 0 total_states 50 peak_states 50 mark_read 0


## tail_ipv4_to_endpoint (post-BBum6c)

321: (79) r4 = *(u64 *)(r4 +0)        ; R4=scalar()
322: (55) if r4 != 0x0 goto pc+4      ; R4=0
323: (79) r3 = *(u64 *)(r10 -80)      ; R3=pkt(r=0) R10=fp0 fp-80=pkt(r=0)
324: (61) r3 = *(u32 *)(r3 +26)
invalid access to packet, off=26 size=4, R3(id=0,off=26,r=0)
R3 offset is outside of the packet
verification time 2214 usec
stack depth 144+0
processed 1122 insns (limit 16777216) max_states_per_insn 0 total_states 14 peak_states 14 mark_read 0


## cil_from_host (post-Jl8bn3)

262: (18) r2 = 0xffff000005308d30     ; R2=map_value(map=kprog_unspec,ks=4,vs=8)
264: (79) r2 = *(u64 *)(r2 +0)        ; R2=scalar()
265: (55) if r2 != 0x0 goto pc+2      ; R2=0
266: (69) r4 = *(u16 *)(r1 +12)
invalid access to packet, off=12 size=2, R1(id=0,off=12,r=0)
R1 offset is outside of the packet
verification time 6229 usec
stack depth 144+0
processed 5211 insns (limit 16777216) max_states_per_insn 4 total_states 195 peak_states 194 mark_read 0


## cil_from_netdev (post-JtM20y)

549: (18) r2 = 0xffff00000620e930     ; R2=map_value(map=kprog_unspec,ks=4,vs=8)
551: (79) r2 = *(u64 *)(r2 +0)        ; R2=scalar()
552: (55) if r2 != 0x0 goto pc+2      ; R2=0
553: (69) r3 = *(u16 *)(r1 +12)
invalid access to packet, off=12 size=2, R1(id=0,off=12,r=0)
R1 offset is outside of the packet
verification time 2008 usec
stack depth 128+0
processed 904 insns (limit 16777216) max_states_per_insn 0 total_states 19 peak_states 19 mark_read 0


## tail_handle_snat_fwd_ipv4 (post-L40QZp)

4830: (57) r1 &= -16711681            ; R1=0
4831: (7b) *(u64 *)(r10 -32) = r1     ; R1=0 R10=fp0 fp-32=0
4832: (18) r3 = 0xffff000005baf530    ; R3=map_value(map=.bss.kprog_stac,ks=4,vs=304)
4834: (bf) r1 = r2                    ; R1=map_ptr(map=cilium_ct_any4_,ks=14,vs=56) R2=map_ptr(map=cilium_ct_any4_,ks=14,vs=56)
4835: (0f) r1 += r3
R1 pointer += pointer prohibited
verification time 9164 usec
stack depth 208
processed 6678 insns (limit 16777216) max_states_per_insn 4 total_states 247 peak_states 245 mark_read 0


## tail_handle_ipv4_from_netdev (post-nEBXFW)

7963: (69) r6 = *(u16 *)(r1 +6)       ; R1=map_value(map=cilium_lb4_serv,ks=12,vs=12) R6=scalar(smin=smin32=0,smax=umax=smax32=umax32=0xffff,var_off=(0x0; 0xffff))
7964: (57) r6 &= 65535                ; R6=scalar(smin=smin32=0,smax=umax=smax32=umax32=0xffff,var_off=(0x0; 0xffff))
7965: (18) r7 = 0xffff00000547c130    ; R7=map_value(map=.bss.kprog_stac,ks=4,vs=272)
7967: (bf) r1 = r2                    ; R1=map_ptr(map=cilium_ct_any4_,ks=14,vs=56) R2=map_ptr(map=cilium_ct_any4_,ks=14,vs=56)
7968: (0f) r1 += r7
R1 pointer += pointer prohibited
verification time 3367 usec
stack depth 208+0
processed 2187 insns (limit 16777216) max_states_per_insn 0 total_states 97 peak_states 97 mark_read 0


## cil_to_netdev (post-nYtus7)

126: (18) r2 = 0xffff000004592730     ; R2=map_value(map=kprog_unspec,ks=4,vs=8)
128: (79) r2 = *(u64 *)(r2 +0)        ; R2=scalar()
129: (55) if r2 != 0x0 goto pc+4      ; R2=0
130: (69) r7 = *(u16 *)(r1 +12)
invalid access to packet, off=12 size=2, R1(id=0,off=12,r=0)
R1 offset is outside of the packet
verification time 24129 usec
stack depth 176+0
processed 18719 insns (limit 16777216) max_states_per_insn 8 total_states 1076 peak_states 891 mark_read 0


## tail_no_service_ipv4 (post-p6yvsV)

143: (79) r2 = *(u64 *)(r1 +0)        ; R1=map_value(map=kprog_unspec,ks=4,vs=8) R2=scalar()
144: (b7) r4 = 0                      ; R4=0
145: (55) if r2 != 0x0 goto pc+3      ; R2=0
146: (61) r4 = *(u32 *)(r8 +26)
invalid access to packet, off=26 size=4, R8(id=0,off=26,r=0)
R8 offset is outside of the packet
verification time 346 usec
stack depth 80+0
processed 133 insns (limit 16777216) max_states_per_insn 0 total_states 3 peak_states 3 mark_read 0


## tail_ipv4_policy (post-tPFH2B)

207: (18) r1 = 0xffff0000045a5130     ; R1=map_value(map=kprog_unspec,ks=4,vs=8)
209: (79) r2 = *(u64 *)(r1 +0)        ; R1=map_value(map=kprog_unspec,ks=4,vs=8) R2=scalar()
210: (55) if r2 != 0x0 goto pc+2      ; R2=0
211: (69) r4 = *(u16 *)(r7 +20)
invalid access to packet, off=20 size=2, R7(id=0,off=20,r=0)
R7 offset is outside of the packet
verification time 1015 usec
stack depth 136+0
processed 200 insns (limit 16777216) max_states_per_insn 0 total_states 2 peak_states 2 mark_read 0

