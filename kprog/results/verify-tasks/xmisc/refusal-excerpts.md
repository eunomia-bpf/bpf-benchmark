# Checker log excerpts

## post-MbcWYu

```text
43374: (7b) *(u64 *)(r10 -24) = r0    ; R0=0 R10=fp0 fp-24=0
43375: (7a) *(u64 *)(r10 -144) = 0    ; R10=fp0 fp-144=0
43376: (79) r0 = *(u64 *)(r10 -24)    ; R0=0 R10=fp0 fp-24=0
43377: (57) r0 &= -983041             ; R0=0
43378: (7b) *(u64 *)(r10 -24) = r0    ; R0=0 R10=fp0 fp-24=0
43379: (7a) *(u64 *)(r10 -152) = 0    ; R10=fp0 fp-152=0
43380: (79) r0 = *(u64 *)(r10 -24)    ; R0=0 R10=fp0 fp-24=0
43381: (57) r0 &= -251658241          ; R0=0
43382: (7b) *(u64 *)(r10 -24) = r0    ; R0=0 R10=fp0 fp-24=0
43383: (7a) *(u64 *)(r10 -160) = 0    ; R10=fp0 fp-160=0
43384: (79) r0 = *(u64 *)(r10 -24)    ; R0=0 R10=fp0 fp-24=0
43385: (5f) r0 &= r8                  ; R0=0 R8=0xffffffff0fffffff
43386: (7b) *(u64 *)(r10 -24) = r0    ; R0=0 R10=fp0 fp-24=0
43387: (7a) *(u64 *)(r10 -168) = 0    ; R10=fp0 fp-168=0
43388: (79) r0 = *(u64 *)(r10 -24)    ; R0=0 R10=fp0 fp-24=0
43389: (18) r2 = 0xfffffff0ffffffff   ; R2=0xfffffff0ffffffff
43391: (5f) r0 &= r2                  ; R0=0 R2=0xfffffff0ffffffff
43392: (7b) *(u64 *)(r10 -24) = r0    ; R0=0 R10=fp0 fp-24=0
43393: (7a) *(u64 *)(r10 -176) = 0    ; R10=fp0 fp-176=0
43394: (79) r0 = *(u64 *)(r10 -24)    ; R0=0 R10=fp0 fp-24=0
43395: (18) r2 = 0xffffff0fffffffff   ; R2=0xffffff0fffffffff
43397: (5f) r0 &= r2                  ; R0=0 R2=0xffffff0fffffffff
43398: (7b) *(u64 *)(r10 -24) = r0    ; R0=0 R10=fp0 fp-24=0
43399: (7a) *(u64 *)(r10 -184) = 0    ; R10=fp0 fp-184=0
43400: (79) r0 = *(u64 *)(r10 -24)    ; R0=0 R10=fp0 fp-24=0
43401: (18) r2 = 0xfffff0ffffffffff   ; R2=0xfffff0ffffffffff
43403: (5f) r0 &= r2                  ; R0=0 R2=0xfffff0ffffffffff
43404: (7b) *(u64 *)(r10 -24) = r0    ; R0=0 R10=fp0 fp-24=0
43405: (7a) *(u64 *)(r10 -192) = 0    ; R10=fp0 fp-192=0
43406: (79) r0 = *(u64 *)(r10 -24)    ; R0=0 R10=fp0 fp-24=0
43407: (18) r2 = 0xffff0fffffffffff   ; R2=0xffff0fffffffffff
43409: (5f) r0 &= r2                  ; R0=0 R2=0xffff0fffffffffff
43410: (7b) *(u64 *)(r10 -24) = r0    ; R0=0 R10=fp0 fp-24=0
43411: (7a) *(u64 *)(r10 -200) = 0    ; R10=fp0 fp-200=0
43412: (79) r0 = *(u64 *)(r10 -24)    ; R0=0 R10=fp0 fp-24=0
43413: (18) r2 = 0xfff0ffffffffffff   ; R2=0xfff0ffffffffffff
43415: (5f) r0 &= r2                  ; R0=0 R2=0xfff0ffffffffffff
43416: (7b) *(u64 *)(r10 -24) = r0    ; R0=0 R10=fp0 fp-24=0
43417: (7a) *(u64 *)(r10 -208) = 0    ; R10=fp0 fp-208=0
43418: (7b) *(u64 *)(r3 +0) = r5
R3 invalid mem access 'scalar'
verification time 27231 usec
stack depth 384
processed 8046 insns (limit 16777216) max_states_per_insn 1 total_states 676 peak_states 676 mark_read 0

```

## post-xphN8u

```text
96641: (16) if w6 == 0x0 goto pc+338          ; R6=0
96980: (61) r1 = *(u32 *)(r10 -224)   ; R1=0 R10=fp0 fp-224=mmmm0
96981: (54) w1 &= 255                 ; R1=0
96982: (56) if w1 != 0x4 goto pc+11   ; R1=0
96994: (79) r1 = *(u64 *)(r10 -304)   ; R1=map_value(map=bufs,ks=4,vs=32768,smin=smin32=0,smax=umax=smax32=umax32=16383,var_off=(0x0; 0x3fff)) R10=fp0 fp-304=map_value(map=bufs,ks=4,vs=32768,smin=smin32=0,smax=umax=smax32=umax32=16383,var_off=(0x0; 0x3fff))
96995: (79) r2 = *(u64 *)(r10 -312)   ; R2=2258 R10=fp0 fp-312=2258
96996: (0f) r1 += r2                  ; R1=map_value(map=bufs,ks=4,vs=32768,off=2258,smin=smin32=0,smax=umax=smax32=umax32=16383,var_off=(0x0; 0x3fff)) R2=2258
96997: (79) r2 = *(u64 *)(r10 -248)   ; R2=scalar(id=790193,smin=0,smax=umax=0xffffffff,var_off=(0x0; 0xffffffff)) R10=fp0 fp-248=scalar(id=790193,smin=0,smax=umax=0xffffffff,var_off=(0x0; 0xffffffff))
96998: (73) *(u8 *)(r1 +0) = r2       ; R1=map_value(map=bufs,ks=4,vs=32768,off=2258,smin=smin32=0,smax=umax=smax32=umax32=16383,var_off=(0x0; 0x3fff)) R2=scalar(id=790193,smin=0,smax=umax=0xffffffff,var_off=(0x0; 0xffffffff))
96999: (bf) r1 = r2                   ; R1=scalar(id=790193,smin=0,smax=umax=0xffffffff,var_off=(0x0; 0xffffffff)) R2=scalar(id=790193,smin=0,smax=umax=0xffffffff,var_off=(0x0; 0xffffffff))
97000: (79) r2 = *(u64 *)(r10 -312)   ; R2=2258 R10=fp0 fp-312=2258
97001: (07) r2 += 1                   ; R2=2259
97002: (7b) *(u64 *)(r10 -312) = r2   ; R2=2259 R10=fp0 fp-312=2259
97003: (57) r1 &= 255                 ; R1=scalar(smin=smin32=0,smax=umax=smax32=umax32=255,var_off=(0x0; 0xff))
97004: (55) if r1 != 0x0 goto pc-386 96619: R0=0 R1=scalar(smin=umin=smin32=umin32=1,smax=umax=smax32=umax32=255,var_off=(0x0; 0xff)) R2=2259 R6=0 R7=map_value(map=.bss.kprog_stac,ks=4,vs=216,off=216) R8=scalar(smin=umin=smin32=umin32=2259,smax=umax=smax32=umax32=4094,var_off=(0x800; 0x7ff)) R9=scalar(smax=-1,umin=0x8000000000000000,var_off=(0x8000000000000000; 0x7fffffffffffffff)) R10=fp0 fp-8=mmmmmmmm fp-16=0x900000000c091060 fp-24=0x99999999006 fp-32=map_value(map=task_info_map,ks=4,vs=200) fp-40=ctx() fp-48=0 fp-56=0 fp-64=0 fp-72=0 fp-80=0 fp-88=0 fp-96=0 fp-104=0 fp-112=0 fp-120=scalar() fp-128=map_value(map=proc_info_map,ks=4,vs=368) fp-136=scalar() fp-144=scalar() fp-152=scalar() fp-160=scalar() fp-168=scalar() fp-176=scalar() fp-184=scalar() fp-192=scalar() fp-200=mmmm0 fp-208=scalar() fp-216=scalar(umin=1) fp-224=mmmm0 fp-232=mmmm0 fp-240=mmmm0 fp-248=scalar(id=790193,smin=0,smax=umax=0xffffffff,var_off=(0x0; 0xffffffff)) fp-256=scalar(smax=-1,umin=0x8000000000000000,var_off=(0x8000000000000000; 0x7fffffffffffffff)) fp-264=mmmm0 fp-272=scalar(id=776374,umin=1) fp-280=map_value(map=bufs,ks=4,vs=32768) fp-288=mmmm0 fp-296=0 fp-304=map_value(map=bufs,ks=4,vs=32768,smin=smin32=0,smax=umax=smax32=umax32=16383,var_off=(0x0; 0x3fff)) fp-312=2259 fp-320=0 fp-328=16 fp-336=mmmm0 fp-344=0 fp-352=scalar(smin=umin=smin32=umin32=1,smax=umax=smax32=umax32=4095,var_off=(0x0; 0xfff)) fp-360=scalar(smin=0,smax=umax=0xffffffff,smin32=0xffff4010,smax32=16352,var_off=(0x0; 0xffffffff)) fp-368=scalar(id=776374,umin=1) fp-376=mmmm0 fp-384=scalar(id=776374,umin=1) fp-392=????0 fp-400=0 fp-408=0
96619: (79) r1 = *(u64 *)(r10 -312)   ; R1=2259 R10=fp0 fp-312=2259
96620: (5d) if r8 != r1 goto pc+1 96622: R0=0 R1=2259 R2=2259 R6=0 R7=map_value(map=.bss.kprog_stac,ks=4,vs=216,off=216) R8=scalar(smin=umin=smin32=umin32=2260,smax=umax=smax32=umax32=4094,var_off=(0x800; 0x7ff)) R9=scalar(smax=-1,umin=0x8000000000000000,var_off=(0x8000000000000000; 0x7fffffffffffffff)) R10=fp0 fp-8=mmmmmmmm fp-16=0x900000000c091060 fp-24=0x99999999006 fp-32=map_value(map=task_info_map,ks=4,vs=200) fp-40=ctx() fp-48=0 fp-56=0 fp-64=0 fp-72=0 fp-80=0 fp-88=0 fp-96=0 fp-104=0 fp-112=0 fp-120=scalar() fp-128=map_value(map=proc_info_map,ks=4,vs=368) fp-136=scalar() fp-144=scalar() fp-152=scalar() fp-160=scalar() fp-168=scalar() fp-176=scalar() fp-184=scalar() fp-192=scalar() fp-200=mmmm0 fp-208=scalar() fp-216=scalar(umin=1) fp-224=mmmm0 fp-232=mmmm0 fp-240=mmmm0 fp-248=scalar(id=790193,smin=0,smax=umax=0xffffffff,var_off=(0x0; 0xffffffff)) fp-256=scalar(smax=-1,umin=0x8000000000000000,var_off=(0x8000000000000000; 0x7fffffffffffffff)) fp-264=mmmm0 fp-272=scalar(id=776374,umin=1) fp-280=map_value(map=bufs,ks=4,vs=32768) fp-288=mmmm0 fp-296=0 fp-304=map_value(map=bufs,ks=4,vs=32768,smin=smin32=0,smax=umax=smax32=umax32=16383,var_off=(0x0; 0x3fff)) fp-312=2259 fp-320=0 fp-328=16 fp-336=mmmm0 fp-344=0 fp-352=scalar(smin=umin=smin32=umin32=1,smax=umax=smax32=umax32=4095,var_off=(0x0; 0xfff)) fp-360=scalar(smin=0,smax=umax=0xffffffff,smin32=0xffff4010,smax32=16352,var_off=(0x0; 0xffffffff)) fp-368=scalar(id=776374,umin=1) fp-376=mmmm0 fp-384=scalar(id=776374,umin=1) fp-392=????0 fp-400=0 fp-408=0
96622: (79) r6 = *(u64 *)(r10 -408)   ; R6=0 R10=fp0 fp-408=0
96623: (77) r6 >>= 32                 ; R6=0
96624: (54) w6 &= 255                 ; R6=0
96625: (56) if w6 != 0x0 goto pc+15   ; R6=0
96626: (79) r3 = *(u64 *)(r10 -312)   ; R3=2259 R10=fp0 fp-312=2259
96627: (0f) r3 += r9                  ; R3=scalar(smin=0x80000000000008d3,smax=2258) R9=scalar(smax=-1,umin=0x8000000000000000,var_off=(0x8000000000000000; 0x7fffffffffffffff))
96628: (7a) *(u64 *)(r10 -8) = 0      ; R10=fp0 fp-8=0
96629: (bf) r1 = r10                  ; R1=fp0 R10=fp0
96630: (07) r1 += -8                  ; R1=fp-8
96631: (b7) r2 = 1                    ; R2=1
96632: (85) call bpf_probe_read_kernel#113    ; R0=scalar() fp-8=mmmmmmmm
96633: (b7) r1 = 0                    ; R1=0
96634: (7b) *(u64 *)(r10 -248) = r1   ; R1=0 R10=fp0 fp-248=0
96635: (55) if r0 != 0x0 goto pc+3    ; R0=0
96636: (79) r1 = *(u64 *)(r10 -8)     ; R1=scalar() R10=fp0 fp-8=mmmmmmmm
96637: (bc) w1 = w1                   ; R1=scalar(smin=0,smax=umax=0xffffffff,var_off=(0x0; 0xffffffff))
96638: (7b) *(u64 *)(r10 -248) = r1   ; R1=scalar(id=790199,smin=0,smax=umax=0xffffffff,var_off=(0x0; 0xffffffff)) R10=fp0 fp-248=scalar(id=790199,smin=0,smax=umax=0xffffffff,var_off=(0x0; 0xffffffff))
96639: (b4) w1 = 0                    ; R1=0
96640: (63) *(u32 *)(r10 -224) = r1   ; R1=0 R10=fp0 fp-224=mmmm0
96641: (16) if w6 == 0x0 goto pc+338          ; R6=0
96980: (61) r1 = *(u32 *)(r10 -224)   ; R1=0 R10=fp0 fp-224=mmmm0
96981: (54) w1 &= 255                 ; R1=0
96982: (56) if w1 != 0x4 goto pc+11   ; R1=0
BPF program is too large. Processed 16777217 insn
verification time 23072593 usec
stack depth 408
processed 16777217 insns (limit 16777216) max_states_per_insn 18 total_states 430715 peak_states 7045 mark_read 0

```
