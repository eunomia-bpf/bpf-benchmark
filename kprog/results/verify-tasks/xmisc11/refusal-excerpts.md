## peeled

```
105919: (05) goto pc+5
105925: (79) r8 = *(u64 *)(r10 -328)          ; R8=1 R10=fp0 fp-328=1
105926: (bc) w8 = w8                  ; R8=1
105927: (16) if w2 == 0x6 goto pc+13          ; R2=6
105941: (bf) r1 = r10                 ; R1=fp0 R10=fp0
105942: (07) r1 += -16                ; R1=fp-16
105943: (b4) w2 = 0                   ; R2=0
105944: (bc) w3 = w8                  ; R3=1 R8=1
105945: (85) call bpf_iter_num_new#70938      ; R0=scalar() fp-16=iter_num(ref_id=1103637,state=active,depth=0) refs=1103637
105946: (b7) r6 = 0                   ; R6=0 refs=1103637
105947: (05) goto pc+11
105959: (bf) r1 = r10                 ; R1=fp0 R10=fp0 refs=1103637
105960: (07) r1 += -16                ; R1=fp-16 refs=1103637
105961: (85) call bpf_iter_num_next#70939 105962: R0=rdonly_mem(id=1103638,ref_obj_id=1103637,sz=4) R6=0 R7=scalar(smax=-1,umin=0x8000000000000000,var_off=(0x8000000000000000; 0x7fffffffffffffff)) R8=1 R9=1 R10=fp0 fp-8=m??????? fp-16=iter_num(ref_id=1103637,state=active,depth=1) fp-24=0xc091060 fp-32=0x99999900006 fp-40=map_value(map=task_info_map,ks=4,vs=200) fp-48=ctx() fp-56=scalar(umin=1) fp-64=0 fp-72=0 fp-80=0 fp-88=0 fp-96=0 fp-104=0 fp-112=0 fp-120=0 fp-128=0 fp-136=map_value(map=proc_info_map,ks=4,vs=368) fp-144=0 fp-152=0 fp-160=scalar() fp-168=scalar() fp-176=scalar() fp-184=scalar() fp-192=scalar() fp-200=scalar() fp-208=scalar(umin=1) fp-216=scalar() fp-224=0 fp-232=map_value(map=bufs,ks=4,vs=32768) fp-240=mmmm0 fp-248=mmmm6 fp-256=map_value(map=task_info_map,ks=4,vs=200) fp-264=mmmm0 fp-272=scalar(smax=-1,umin=0x8000000000000000,var_off=(0x8000000000000000; 0x7fffffffffffffff)) fp-280=1 fp-288=mmmm0 fp-296=0 fp-304=scalar(smin=umin=smin32=umin32=1,smax=umax=smax32=umax32=4094,var_off=(0x0; 0xfff)) fp-312=map_value(map=bufs,ks=4,vs=32768,smin=smin32=0,smax=umax=smax32=umax32=16375,var_off=(0x0; 0x3fff)) fp-320=scalar(id=1103636,umin=1) fp-328=1 fp-336=mmmm0 fp-344=mmmm0 fp-352=mmmm0 fp-360=scalar(smin=umin=smin32=umin32=3,smax=umax=smax32=umax32=16375,var_off=(0x0; 0x3fff)) fp-368=0 fp-376=scalar(smin=umin=smin32=umin32=4,smax=umax=smax32=umax32=16376,var_off=(0x0; 0x3fff)) fp-384=scalar(id=1103636,umin=1) fp-392=????0 fp-400=0 fp-408=scalar(smin=umin=smin32=umin32=2,smax=umax=smax32=umax32=4095,var_off=(0x0; 0xfff)) fp-416=0 refs=1103637
105962: (b4) w1 = 0                   ; R1=0 refs=1103637
105963: (15) if r0 == 0x0 goto pc-15          ; R0=rdonly_mem(id=1103638,ref_obj_id=1103637,sz=4) refs=1103637
105964: (61) r7 = *(u32 *)(r0 +0)     ; R0=rdonly_mem(id=1103638,ref_obj_id=1103637,sz=4) R7=scalar(smin=0,smax=umax=0xffffffff,var_off=(0x0; 0xffffffff)) refs=1103637
105965: (b4) w1 = 1                   ; R1=1 refs=1103637
105966: (b4) w2 = 1                   ; R2=1 refs=1103637
105967: (ae) if w7 < w8 goto pc+1 105969: R0=rdonly_mem(id=1103638,ref_obj_id=1103637,sz=4) R1=1 R2=1 R6=0 R7=0 R8=1 R9=1 R10=fp0 fp-8=m??????? fp-16=iter_num(ref_id=1103637,state=active,depth=1) fp-24=0xc091060 fp-32=0x99999900006 fp-40=map_value(map=task_info_map,ks=4,vs=200) fp-48=ctx() fp-56=scalar(umin=1) fp-64=0 fp-72=0 fp-80=0 fp-88=0 fp-96=0 fp-104=0 fp-112=0 fp-120=0 fp-128=0 fp-136=map_value(map=proc_info_map,ks=4,vs=368) fp-144=0 fp-152=0 fp-160=scalar() fp-168=scalar() fp-176=scalar() fp-184=scalar() fp-192=scalar() fp-200=scalar() fp-208=scalar(umin=1) fp-216=scalar() fp-224=0 fp-232=map_value(map=bufs,ks=4,vs=32768) fp-240=mmmm0 fp-248=mmmm6 fp-256=map_value(map=task_info_map,ks=4,vs=200) fp-264=mmmm0 fp-272=scalar(smax=-1,umin=0x8000000000000000,var_off=(0x8000000000000000; 0x7fffffffffffffff)) fp-280=1 fp-288=mmmm0 fp-296=0 fp-304=scalar(smin=umin=smin32=umin32=1,smax=umax=smax32=umax32=4094,var_off=(0x0; 0xfff)) fp-312=map_value(map=bufs,ks=4,vs=32768,smin=smin32=0,smax=umax=smax32=umax32=16375,var_off=(0x0; 0x3fff)) fp-320=scalar(id=1103636,umin=1) fp-328=1 fp-336=mmmm0 fp-344=mmmm0 fp-352=mmmm0 fp-360=scalar(smin=umin=smin32=umin32=3,smax=umax=smax32=umax32=16375,var_off=(0x0; 0x3fff)) fp-368=0 fp-376=scalar(smin=umin=smin32=umin32=4,smax=umax=smax32=umax32=16376,var_off=(0x0; 0x3fff)) fp-384=scalar(id=1103636,umin=1) fp-392=????0 fp-400=0 fp-408=scalar(smin=umin=smin32=umin32=2,smax=umax=smax32=umax32=4095,var_off=(0x0; 0xfff)) fp-416=0 refs=1103637
105969: (66) if w7 s> 0xffffffff goto pc-22   ; R7=0 refs=1103637
105948: (5c) w1 &= w2                 ; R1=1 R2=1 refs=1103637
105949: (54) w1 &= 1                  ; R1=1 refs=1103637
105950: (56) if w1 != 0x0 goto pc+4   ; R1=1 refs=1103637
105955: (bc) w1 = w7                  ; R1=0 R7=0 refs=1103637
105956: (79) r2 = *(u64 *)(r10 -312)          ; R2=map_value(map=bufs,ks=4,vs=32768,smin=smin32=0,smax=umax=smax32=umax32=16375,var_off=(0x0; 0x3fff)) R10=fp0 fp-312=map_value(map=bufs,ks=4,vs=32768,smin=smin32=0,smax=umax=smax32=umax32=16375,var_off=(0x0; 0x3fff)) refs=1103637
105957: (0f) r1 += r2                 ; R1=map_value(map=bufs,ks=4,vs=32768,smin=smin32=0,smax=umax=smax32=umax32=16375,var_off=(0x0; 0x3fff)) R2=map_value(map=bufs,ks=4,vs=32768,smin=smin32=0,smax=umax=smax32=umax32=16375,var_off=(0x0; 0x3fff)) refs=1103637
105958: (73) *(u8 *)(r1 +0) = r6      ; R1=map_value(map=bufs,ks=4,vs=32768,smin=smin32=0,smax=umax=smax32=umax32=16375,var_off=(0x0; 0x3fff)) R6=0 refs=1103637
105959: (bf) r1 = r10                 ; R1=fp0 R10=fp0 refs=1103637
105960: (07) r1 += -16                ; R1=fp-16 refs=1103637
105961: (85) call bpf_iter_num_next#70939
BPF program is too large. Processed 16777217 insn
verification time 49605007 usec
stack depth 416
processed 16777217 insns (limit 16777216) max_states_per_insn 91 total_states 1484184 peak_states 13887 mark_read 0

```

## simplified

```
77614: (bf) r2 = r7                   ; R2=scalar(id=1341750) R7=scalar(id=1341750)
77615: (56) if w1 != 0x4 goto pc+3    ; R1=0
77619: (b7) r9 = 0                    ; R9=0
77620: (b4) w1 = 0                    ; R1=0
77621: (63) *(u32 *)(r10 -240) = r1   ; R1=0 R10=fp0 fp-240=mmmm0
77622: (b7) r6 = 0                    ; R6=0
77623: (65) if r2 s> 0xffffffff goto pc+791   ; R2=scalar(id=1341750,smax=-1,umin=0x8000000000000000,var_off=(0x8000000000000000; 0x7fffffffffffffff)) R7=scalar(id=1341750,smax=-1,umin=0x8000000000000000,var_off=(0x8000000000000000; 0x7fffffffffffffff))
77624: (79) r6 = *(u64 *)(r10 -400)   ; R6=0 R10=fp0 fp-400=0
77625: (67) r6 <<= 32                 ; R6=0
77626: (77) r6 >>= 32                 ; R6=0
77627: (54) w6 &= 255                 ; R6=0
77628: (56) if w6 != 0x0 goto pc+9    ; R6=0
77629: (7a) *(u64 *)(r10 -16) = 0     ; R10=fp0 fp-16=0
77630: (bf) r1 = r10                  ; R1=fp0 R10=fp0
77631: (07) r1 += -16                 ; R1=fp-16
77632: (b7) r2 = 8                    ; R2=8
77633: (bf) r3 = r7                   ; R3=scalar(id=1341750,smax=-1,umin=0x8000000000000000,var_off=(0x8000000000000000; 0x7fffffffffffffff)) R7=scalar(id=1341750,smax=-1,umin=0x8000000000000000,var_off=(0x8000000000000000; 0x7fffffffffffffff))
77634: (85) call bpf_probe_read_kernel#113    ; R0=scalar() fp-16=mmmmmmmm
77635: (79) r9 = *(u64 *)(r10 -16)    ; R9=scalar() R10=fp0 fp-16=mmmmmmmm
77636: (15) if r0 == 0x0 goto pc+1 77638: R0=0 R6=0 R7=scalar(smax=-1,umin=0x8000000000000000,var_off=(0x8000000000000000; 0x7fffffffffffffff)) R8=0 R9=scalar() R10=fp0 fp-8=m??????? fp-16=mmmmmmmm fp-24=0x9999999c091060 fp-32=0x99999900006 fp-40=map_value(map=task_info_map,ks=4,vs=200) fp-48=ctx() fp-56=0 fp-64=0 fp-72=0 fp-80=0 fp-88=0 fp-96=0 fp-104=0 fp-112=0 fp-120=0 fp-128=0 fp-136=map_value(map=proc_info_map,ks=4,vs=368) fp-144=0 fp-152=0 fp-160=scalar() fp-168=scalar() fp-176=scalar() fp-184=scalar() fp-192=scalar() fp-200=scalar() fp-208=scalar(umin=1) fp-216=scalar() fp-224=0 fp-232=map_value(map=bufs,ks=4,vs=32768) fp-240=mmmm0 fp-248=0 fp-256=mmmm0 fp-264=mmmm0 fp-272=scalar(smax=-1,umin=0x8000000000000000,var_off=(0x8000000000000000; 0x7fffffffffffffff)) fp-280=scalar(smin=umin=smin32=umin32=2,smax=umax=smax32=umax32=4095,var_off=(0x0; 0xfff)) fp-288=mmmm0 fp-296=0 fp-304=scalar(smin=umin=smin32=umin32=1,smax=umax=smax32=umax32=4094,var_off=(0x0; 0xfff)) fp-312=map_value(map=bufs,ks=4,vs=32768,smin=smin32=0,smax=umax=smax32=umax32=16383,var_off=(0x0; 0x3fff)) fp-320=scalar(umin=1) fp-328=mmmm0 fp-336=1 fp-344=mmmm0 fp-352=mmmm0 fp-360=16 fp-368=0 fp-376=scalar(smin=0,smax=umax=0xffffffff,smin32=-20471,smax32=16366,var_off=(0x0; 0xffffffff)) fp-384=scalar(umin=1) fp-392=????0 fp-400=0 fp-408=1
77638: (b4) w1 = 0                    ; R1=0
77639: (63) *(u32 *)(r10 -240) = r1   ; R1=0 R10=fp0 fp-240=mmmm0
77640: (16) if w6 == 0x0 goto pc+420          ; R6=0
78061: (b7) r6 = 0                    ; R6=0
78062: (79) r8 = *(u64 *)(r10 -400)   ; R8=0 R10=fp0 fp-400=0
78063: (67) r8 <<= 32                 ; R8=0
78064: (77) r8 >>= 32                 ; R8=0
78065: (54) w8 &= 255                 ; R8=0
78066: (56) if w8 != 0x0 goto pc+10   ; R8=0
78067: (7a) *(u64 *)(r10 -16) = 0     ; R10=fp0 fp-16=0
78068: (79) r3 = *(u64 *)(r10 -384)
BPF program is too large. Processed 16777217 insn
verification time 94260314 usec
stack depth 416
processed 16777217 insns (limit 16777216) max_states_per_insn 68 total_states 1322509 peak_states 13022 mark_read 0

```

## shared

```
56844: (54) w5 &= 255                 ; R5=0
56845: (79) r4 = *(u64 *)(r10 -448)   ; R4=scalar(id=728,smin=umin=smin32=umin32=4099,smax=umax=smax32=umax32=16378,var_off=(0x0; 0x3fff)) R10=fp0 fp-448=scalar(id=728,smin=umin=smin32=umin32=4099,smax=umax=smax32=umax32=16378,var_off=(0x0; 0x3fff))
56846: (56) if w5 != 0x4 goto pc+3    ; R5=0
56850: (bc) w4 = w4                   ; R4=scalar(id=728,smin=umin=smin32=umin32=4099,smax=umax=smax32=umax32=16378,var_off=(0x0; 0x3fff))
56851: (7b) *(u64 *)(r10 -408) = r3   ; R3=scalar(id=645,umin=1) R10=fp0 fp-408=scalar(id=645,umin=1)
56852: (63) *(u32 *)(r10 -328) = r2   ; R2=0 R10=fp0 fp-328=mmmm0
56853: (79) r2 = *(u64 *)(r10 -440)   ; R2=scalar(id=731,smin=0,smax=umax=0xffffffff,var_off=(0x0; 0xffffffff)) R10=fp0 fp-440=scalar(id=731,smin=0,smax=umax=0xffffffff,var_off=(0x0; 0xffffffff))
56854: (67) r2 <<= 32                 ; R2=scalar(smax=0x7fffffff00000000,umax=0xffffffff00000000,smin32=0,smax32=umax32=0,var_off=(0x0; 0xffffffff00000000))
56855: (77) r2 >>= 32                 ; R2=scalar(smin=0,smax=umax=0xffffffff,var_off=(0x0; 0xffffffff))
56856: (63) *(u32 *)(r10 -280) = r2   ; R2=scalar(id=732,smin=0,smax=umax=0xffffffff,var_off=(0x0; 0xffffffff)) R10=fp0 fp-280=mmmmscalar(id=732,smin=0,smax=umax=0xffffffff,var_off=(0x0; 0xffffffff))
56857: (61) r5 = *(u32 *)(r10 -304)   ; R5=0 R10=fp0 fp-304=mmmm0
56858: (56) if w4 != 0x4000 goto pc+1         ; R4=scalar(id=728,smin=umin=smin32=umin32=4099,smax=umax=smax32=umax32=16378,var_off=(0x0; 0x3fff))
56860: (06) gotol pc+70551
127412: (54) w1 &= 255                ; R1=0
127413: (56) if w1 != 0x4 goto pc+4   ; R1=0
127418: (79) r7 = *(u64 *)(r10 -448)          ; R7=scalar(id=728,smin=umin=smin32=umin32=4099,smax=umax=smax32=umax32=16378,var_off=(0x0; 0x3fff)) R10=fp0 fp-448=scalar(id=728,smin=umin=smin32=umin32=4099,smax=umax=smax32=umax32=16378,var_off=(0x0; 0x3fff))
127419: (04) w7 += -1                 ; R7=scalar(id=728-1,smin=umin=smin32=umin32=4098,smax=umax=smax32=umax32=16377,var_off=(0x0; 0x3fff))
127420: (bc) w7 = w7                  ; R7=scalar(id=733,smin=umin=smin32=umin32=4098,smax=umax=smax32=umax32=16377,var_off=(0x0; 0x3fff))
127421: (54) w7 &= 32767              ; R7=scalar(smin=smin32=0,smax=umax=smax32=umax32=16377,var_off=(0x0; 0x3fff))
127422: (bc) w7 = w7                  ; R7=scalar(id=734,smin=smin32=0,smax=umax=smax32=umax32=16377,var_off=(0x0; 0x3fff))
127423: (79) r2 = *(u64 *)(r10 -440)          ; R2=scalar(id=735,smin=0,smax=umax=0xffffffff,var_off=(0x0; 0xffffffff)) R10=fp0 fp-440=scalar(id=735,smin=0,smax=umax=0xffffffff,var_off=(0x0; 0xffffffff))
127424: (67) r2 <<= 32                ; R2=scalar(smax=0x7fffffff00000000,umax=0xffffffff00000000,smin32=0,smax32=umax32=0,var_off=(0x0; 0xffffffff00000000))
127425: (77) r2 >>= 32                ; R2=scalar(smin=0,smax=umax=0xffffffff,var_off=(0x0; 0xffffffff))
127426: (54) w2 &= 255                ; R2=scalar(smin=smin32=0,smax=umax=smax32=umax32=255,var_off=(0x0; 0xff))
127427: (79) r1 = *(u64 *)(r10 -208)          ; R1=map_value(map=bufs,ks=4,vs=32768) R10=fp0 fp-208=map_value(map=bufs,ks=4,vs=32768)
127428: (61) r4 = *(u32 *)(r10 -240)          ; R4=6 R10=fp0 fp-240=mmmm6
127429: (56) if w2 != 0x4 goto pc+5   ; R2=4
127430: (18) r1 = 0xffff889305fd5930          ; R1=map_value(map=.bss.kprog_stac,ks=4,vs=216)
127432: (07) r1 += 216                ; R1=map_value(map=.bss.kprog_stac,ks=4,vs=216,off=216)
127433: (79) r3 = *(u64 *)(r10 -208)          ; R3=map_value(map=bufs,ks=4,vs=32768) R10=fp0 fp-208=map_value(map=bufs,ks=4,vs=32768)
127434: (0f) r1 += r3
R1 pointer += pointer prohibited
verification time 365981 usec
stack depth 512
processed 16262 insns (limit 16777216) max_states_per_insn 7 total_states 1357 peak_states 1322 mark_read 0

```

## typed-shared

```
121771: (7b) *(u64 *)(r10 -248) = r1          ; R1=map_value(map=bufs,ks=4,vs=32768) R10=fp0 fp-248=map_value(map=bufs,ks=4,vs=32768)
121772: (61) r1 = *(u32 *)(r10 -272)          ; R1=scalar(smin=0,smax=umax=0xffffffff,var_off=(0x0; 0xffffffff)) R10=fp0 fp-272=mmmmscalar()
121773: (79) r0 = *(u64 *)(r10 -384)          ; R0=6 R10=fp0 fp-384=6
121774: (77) r0 >>= 32                ; R0=0
121775: (67) r0 <<= 32                ; R0=0
121776: (bc) w2 = w1                  ; R1=scalar(id=774,smin=0,smax=umax=0xffffffff,var_off=(0x0; 0xffffffff)) R2=scalar(id=774,smin=0,smax=umax=0xffffffff,var_off=(0x0; 0xffffffff))
121777: (4f) r0 |= r2                 ; R0=scalar(smin=0,smax=umax=0xffffffff,var_off=(0x0; 0xffffffff)) R2=scalar(id=774,smin=0,smax=umax=0xffffffff,var_off=(0x0; 0xffffffff))
121778: (7b) *(u64 *)(r10 -384) = r0          ; R0=scalar(id=775,smin=0,smax=umax=0xffffffff,var_off=(0x0; 0xffffffff)) R10=fp0 fp-384=scalar(id=775,smin=0,smax=umax=0xffffffff,var_off=(0x0; 0xffffffff))
121779: (79) r1 = *(u64 *)(r10 -464)          ; R1=0 R10=fp0 fp-464=0
121780: (77) r1 >>= 32                ; R1=0
121781: (79) r0 = *(u64 *)(r10 -352)          ; R0=0x600000000 R10=fp0 fp-352=0x600000000
121782: (77) r0 >>= 32                ; R0=6
121783: (67) r0 <<= 32                ; R0=0x600000000
121784: (bc) w2 = w1                  ; R1=0 R2=0
121785: (4f) r0 |= r2                 ; R0=0x600000000 R2=0
121786: (7b) *(u64 *)(r10 -352) = r0          ; R0=0x600000000 R10=fp0 fp-352=0x600000000
121787: (79) r1 = *(u64 *)(r10 -328)          ; R1=scalar(id=776,smin=umin=smin32=umin32=4,smax=umax=smax32=umax32=16376,var_off=(0x0; 0x3fff)) R10=fp0 fp-328=scalar(id=776,smin=umin=smin32=umin32=4,smax=umax=smax32=umax32=16376,var_off=(0x0; 0x3fff))
121788: (7b) *(u64 *)(r10 -432) = r1          ; R1=scalar(id=776,smin=umin=smin32=umin32=4,smax=umax=smax32=umax32=16376,var_off=(0x0; 0x3fff)) R10=fp0 fp-432=scalar(id=776,smin=umin=smin32=umin32=4,smax=umax=smax32=umax32=16376,var_off=(0x0; 0x3fff))
121789: (79) r1 = *(u64 *)(r10 -464)          ; R1=0 R10=fp0 fp-464=0
121790: (67) r1 <<= 32                ; R1=0
121791: (77) r1 >>= 32                ; R1=0
121792: (63) *(u32 *)(r10 -296) = r1          ; R1=0 R10=fp0 fp-296=mmmm0
121793: (16) if w9 == 0x0 goto pc+1   ; R9=scalar(id=772,smin=umin=smin32=umin32=1,smax=umax=smax32=umax32=255,var_off=(0x0; 0xff)) fp-240=scalar(id=772,smin=umin=smin32=umin32=1,smax=umax=smax32=umax32=255,var_off=(0x0; 0xff))
121794: (06) gotol pc-53636
68159: (79) r2 = *(u64 *)(r10 -352)   ; R2=0x600000000 R10=fp0 fp-352=0x600000000
68160: (77) r2 >>= 32                 ; R2=6
68161: (54) w2 &= 255                 ; R2=6
68162: (79) r1 = *(u64 *)(r10 -288)   ; R1=map_value(map=bufs,ks=4,vs=32768,smin=smin32=0,smax=umax=smax32=umax32=16383,var_off=(0x0; 0x3fff)) R10=fp0 fp-288=map_value(map=bufs,ks=4,vs=32768,smin=smin32=0,smax=umax=smax32=umax32=16383,var_off=(0x0; 0x3fff))
68163: (56) if w2 != 0x4 goto pc+5    ; R2=6
68169: (79) r3 = *(u64 *)(r10 -304)   ; R3=scalar(id=773) R10=fp0 fp-304=scalar(id=773)
68170: (0f) r1 += r3
math between map_value pointer and register with unbounded min value is not allowed
verification time 326082 usec
stack depth 488
processed 18617 insns (limit 16777216) max_states_per_insn 6 total_states 1490 peak_states 1458 mark_read 0

```

## repeated

```
--- stdout
--- stderr
libbpf: elf: skipping unrecognized data section(6) .native_lab.rodata
```

## counted-repeat

```
--- stdout
--- stderr
libbpf: elf: skipping unrecognized data section(6) .native_lab.rodata
```

## original-repeat

```
--- stdout
--- stderr
libbpf: elf: skipping unrecognized data section(6) .native_lab.rodata
```
