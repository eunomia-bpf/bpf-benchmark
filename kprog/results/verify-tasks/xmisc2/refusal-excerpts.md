# Cilium finite-offset packet access

## post-3K6LOf

Existing packet range:

```text
125: (bc) w1 = w1                     ; R1=scalar(id=9,smin=0,smax=umax=0xffffffff,var_off=(0x0; 0xffffffff))
126: (61) r2 = *(u32 *)(r5 +76)       ; R2=pkt(r=0) R5=ctx()
127: (7b) *(u64 *)(r10 -280) = r2     ; R2=pkt(r=0) R10=fp0 fp-280=pkt(r=0)
128: (61) r2 = *(u32 *)(r5 +80)       ; R2=pkt_end() R5=ctx()
129: (b7) r6 = 0                      ; R6=0
130: (b4) w3 = 0                      ; R3=0
131: (7b) *(u64 *)(r10 -272) = r3     ; R3=0 R10=fp0 fp-272=0
132: (18) r9 = 0xffffff7a             ; R9=0xffffff7a
134: (7b) *(u64 *)(r10 -264) = r5     ; R5=ctx() R10=fp0 fp-264=ctx()
135: (a6) if w1 < 0x22 goto pc+5973   ; R1=scalar(smin=umin=umin32=34,smax=umax=0xffffffff,var_off=(0x0; 0xffffffff))
136: (79) r1 = *(u64 *)(r10 -280)     ; R1=pkt(r=0) R10=fp0 fp-280=pkt(r=0)
137: (07) r1 += 34                    ; R1=pkt(off=34,r=0)
138: (2d) if r1 > r2 goto pc+5970     ; R1=pkt(off=34,r=34) R2=pkt_end()
139: (7b) *(u64 *)(r10 -288) = r4     ; R4=trusted_ptr_sk_buff(off=112) R10=fp0 fp-288=trusted_ptr_sk_buff(off=112)
140: (61) r1 = *(u32 *)(r5 +76)       ; R1=pkt(r=0) R5=ctx()
141: (71) r1 = *(u8 *)(r5 +64)        ; R1=scalar(smin=smin32=0,smax=umax=smax32=umax32=255,var_off=(0x0; 0xff)) R5=ctx()
142: (71) r2 = *(u8 *)(r5 +65)        ; R2=scalar(smin=smin32=0,smax=umax=smax32=umax32=255,var_off=(0x0; 0xff)) R5=ctx()
```

Refusing operation:

```text
2137: (18) r4 = 0xffff8f2f84bee530    ; R4=map_value(map=.bss.kprog_stac,ks=4,vs=312)
2139: (71) r4 = *(u8 *)(r4 +80)       ; R4=scalar(smin=smin32=0,smax=umax=smax32=umax32=255,var_off=(0x0; 0xff))
2140: (15) if r7 == 0x0 goto pc+9     ; R7=0
2150: (26) if w5 > 0x9 goto pc+1      ; R5=0
2151: (bc) w3 = w4                    ; R3=scalar(id=122,smin=smin32=0,smax=umax=smax32=umax32=255,var_off=(0x0; 0xff)) R4=scalar(id=122,smin=smin32=0,smax=umax=smax32=umax32=255,var_off=(0x0; 0xff))
2152: (a4) w3 ^= -1                   ; R3=scalar(smin=umin=umin32=0xffffff00,smax=umax=0xffffffff,smin32=-256,smax32=-1,var_off=(0xffffff00; 0xff))
2153: (54) w3 &= 1                    ; R3=scalar(smin=smin32=0,smax=umax=smax32=umax32=1,var_off=(0x0; 0x1))
2154: (54) w1 &= 1                    ; R1=0
2155: (16) if w1 == 0x0 goto pc+3     ; R1=0
2159: (18) r1 = 0xffff8f2f84bee530    ; R1=map_value(map=.bss.kprog_stac,ks=4,vs=312)
2161: (71) r2 = *(u8 *)(r1 +160)      ; R1=map_value(map=.bss.kprog_stac,ks=4,vs=312) R2=scalar(smin=smin32=0,smax=umax=smax32=umax32=255,var_off=(0x0; 0xff))
2162: (b4) w1 = 1                     ; R1=1
2163: (56) if w2 != 0x2 goto pc+1     ; R2=2
2164: (b4) w1 = 0                     ; R1=0
2165: (54) w9 &= 255                  ; R9=0
2166: (56) if w9 != 0x4 goto pc+4     ; R9=0
2171: (16) if w9 == 0x0 goto pc+4     ; R9=0
2176: (57) r1 &= 1                    ; R1=0
2177: (4f) r1 |= r3                   ; R1=scalar(smin=smin32=0,smax=umax=smax32=umax32=1,var_off=(0x0; 0x1)) R3=scalar(smin=smin32=0,smax=umax=smax32=umax32=1,var_off=(0x0; 0x1))
2178: (bc) w1 = w1                    ; R1=scalar(id=123,smin=smin32=0,smax=umax=smax32=umax32=1,var_off=(0x0; 0x1))
2179: (67) r1 <<= 2                   ; R1=scalar(smin=smin32=0,smax=umax=smax32=umax32=4,var_off=(0x0; 0x4))
2180: (79) r2 = *(u64 *)(r10 -280)    ; R2=pkt(r=34) R10=fp0 fp-280=pkt(r=34)
2181: (0f) r2 += r1                   ; R1=scalar(smin=smin32=0,smax=umax=smax32=umax32=4,var_off=(0x0; 0x4)) R2=pkt(id=124,r=0,smin=smin32=0,smax=umax=smax32=umax32=4,var_off=(0x0; 0x4))
2182: (07) r2 += 26                   ; R2=pkt(id=124,off=26,r=0,smin=smin32=0,smax=umax=smax32=umax32=4,var_off=(0x0; 0x4))
2183: (61) r1 = *(u32 *)(r2 +0)
invalid access to packet, off=26 size=4, R2(id=124,off=26,r=0)
R2 offset is outside of the packet
verification time 95625 usec
stack depth 408
processed 7308 insns (limit 16777216) max_states_per_insn 0 total_states 722 peak_states 722 mark_read 0
```
## post-lPt6tY

Existing packet range:

```text
125: (bc) w1 = w1                     ; R1=scalar(id=9,smin=0,smax=umax=0xffffffff,var_off=(0x0; 0xffffffff))
126: (61) r2 = *(u32 *)(r5 +76)       ; R2=pkt(r=0) R5=ctx()
127: (7b) *(u64 *)(r10 -280) = r2     ; R2=pkt(r=0) R10=fp0 fp-280=pkt(r=0)
128: (61) r2 = *(u32 *)(r5 +80)       ; R2=pkt_end() R5=ctx()
129: (b7) r6 = 0                      ; R6=0
130: (b4) w3 = 0                      ; R3=0
131: (7b) *(u64 *)(r10 -272) = r3     ; R3=0 R10=fp0 fp-272=0
132: (18) r9 = 0xffffff7a             ; R9=0xffffff7a
134: (7b) *(u64 *)(r10 -264) = r5     ; R5=ctx() R10=fp0 fp-264=ctx()
135: (a6) if w1 < 0x22 goto pc+5973   ; R1=scalar(smin=umin=umin32=34,smax=umax=0xffffffff,var_off=(0x0; 0xffffffff))
136: (79) r1 = *(u64 *)(r10 -280)     ; R1=pkt(r=0) R10=fp0 fp-280=pkt(r=0)
137: (07) r1 += 34                    ; R1=pkt(off=34,r=0)
138: (2d) if r1 > r2 goto pc+5970     ; R1=pkt(off=34,r=34) R2=pkt_end()
139: (7b) *(u64 *)(r10 -288) = r4     ; R4=trusted_ptr_sk_buff(off=112) R10=fp0 fp-288=trusted_ptr_sk_buff(off=112)
140: (61) r1 = *(u32 *)(r5 +76)       ; R1=pkt(r=0) R5=ctx()
141: (71) r1 = *(u8 *)(r5 +64)        ; R1=scalar(smin=smin32=0,smax=umax=smax32=umax32=255,var_off=(0x0; 0xff)) R5=ctx()
142: (71) r2 = *(u8 *)(r5 +65)        ; R2=scalar(smin=smin32=0,smax=umax=smax32=umax32=255,var_off=(0x0; 0xff)) R5=ctx()
```

Refusing operation:

```text
2137: (18) r4 = 0xffff8a6c429b7530    ; R4=map_value(map=.bss.kprog_stac,ks=4,vs=312)
2139: (71) r4 = *(u8 *)(r4 +80)       ; R4=scalar(smin=smin32=0,smax=umax=smax32=umax32=255,var_off=(0x0; 0xff))
2140: (15) if r7 == 0x0 goto pc+9     ; R7=0
2150: (26) if w5 > 0x9 goto pc+1      ; R5=0
2151: (bc) w3 = w4                    ; R3=scalar(id=122,smin=smin32=0,smax=umax=smax32=umax32=255,var_off=(0x0; 0xff)) R4=scalar(id=122,smin=smin32=0,smax=umax=smax32=umax32=255,var_off=(0x0; 0xff))
2152: (a4) w3 ^= -1                   ; R3=scalar(smin=umin=umin32=0xffffff00,smax=umax=0xffffffff,smin32=-256,smax32=-1,var_off=(0xffffff00; 0xff))
2153: (54) w3 &= 1                    ; R3=scalar(smin=smin32=0,smax=umax=smax32=umax32=1,var_off=(0x0; 0x1))
2154: (54) w1 &= 1                    ; R1=0
2155: (16) if w1 == 0x0 goto pc+3     ; R1=0
2159: (18) r1 = 0xffff8a6c429b7530    ; R1=map_value(map=.bss.kprog_stac,ks=4,vs=312)
2161: (71) r2 = *(u8 *)(r1 +160)      ; R1=map_value(map=.bss.kprog_stac,ks=4,vs=312) R2=scalar(smin=smin32=0,smax=umax=smax32=umax32=255,var_off=(0x0; 0xff))
2162: (b4) w1 = 1                     ; R1=1
2163: (56) if w2 != 0x2 goto pc+1     ; R2=2
2164: (b4) w1 = 0                     ; R1=0
2165: (54) w9 &= 255                  ; R9=0
2166: (56) if w9 != 0x4 goto pc+4     ; R9=0
2171: (16) if w9 == 0x0 goto pc+4     ; R9=0
2176: (57) r1 &= 1                    ; R1=0
2177: (4f) r1 |= r3                   ; R1=scalar(smin=smin32=0,smax=umax=smax32=umax32=1,var_off=(0x0; 0x1)) R3=scalar(smin=smin32=0,smax=umax=smax32=umax32=1,var_off=(0x0; 0x1))
2178: (bc) w1 = w1                    ; R1=scalar(id=123,smin=smin32=0,smax=umax=smax32=umax32=1,var_off=(0x0; 0x1))
2179: (67) r1 <<= 2                   ; R1=scalar(smin=smin32=0,smax=umax=smax32=umax32=4,var_off=(0x0; 0x4))
2180: (79) r2 = *(u64 *)(r10 -280)    ; R2=pkt(r=34) R10=fp0 fp-280=pkt(r=34)
2181: (0f) r2 += r1                   ; R1=scalar(smin=smin32=0,smax=umax=smax32=umax32=4,var_off=(0x0; 0x4)) R2=pkt(id=124,r=0,smin=smin32=0,smax=umax=smax32=umax32=4,var_off=(0x0; 0x4))
2182: (07) r2 += 26                   ; R2=pkt(id=124,off=26,r=0,smin=smin32=0,smax=umax=smax32=umax32=4,var_off=(0x0; 0x4))
2183: (61) r1 = *(u32 *)(r2 +0)
invalid access to packet, off=26 size=4, R2(id=124,off=26,r=0)
R2 offset is outside of the packet
verification time 35749 usec
stack depth 408
processed 7308 insns (limit 16777216) max_states_per_insn 0 total_states 722 peak_states 722 mark_read 0
```
