# First checker refusal groups

All 134 refused arm64 requests are listed below by application and checker message. Six ENOSPC attempts without checker verdicts have their first accepted verdicts in new-verdicts.tsv.

## cilium: refused; 1 requests

R1 invalid mem access 'scalar'

post-nYtus7

## cilium: refused; 1 requests

R2 min value is outside of the allowed memory range

post-tPFH2B

## cilium: refused; 1 requests

invalid func unknown#-1

post-PifVKb

## otel: refused; 1 requests

R1 unbounded memory access, make sure to bounds check any such access

post-BxGDlf

## tetragon: refused; 13 requests

R2 min value is outside of the allowed memory range

post-BvRFVA, post-HijY2g, post-PsCMSM, post-TofgWw, post-VtbHX0, post-fYJ9Ta, post-faIN0u, post-jY0w1V, post-lLjUcR, post-lTvuuK, post-pjaR8g, post-rQWpZm, post-xDQ20b

## tetragon: refused; 1 requests

R2 unbounded memory access, make sure to bounds check any such access

post-5sOQk2

## tetragon: refused; 1 requests

The sequence of 65537 jumps is too complex.

post-EeZd6b

## tetragon: refused; 7 requests

invalid write to stack R10 off=-1096 size=8

post-VnsJ8I, post-ZLRCvz, post-j41zMw, post-jiR089, post-kVC4l0, post-ranU2v, post-tPnquf

## tetragon: refused; 1 requests

invalid write to stack R10 off=-528 size=4

post-jOBI7f

## tetragon: refused; 2 requests

invalid write to stack R10 off=-528 size=8

post-RfB57S, post-TQL3Oj

## tetragon: refused; 1 requests

invalid write to stack R10 off=-568 size=8

post-vSeBHs

## tetragon: refused; 2 requests

invalid write to stack R10 off=-600 size=8

post-3JT6pR, post-7d0EC6

## tetragon: refused; 5 requests

invalid write to stack R10 off=-624 size=8

post-JROV3Z, post-LULx8B, post-RzbJXI, post-Zdq1Uy, post-bKtm7L

## tetragon: refused; 2 requests

invalid write to stack R10 off=-720 size=8

post-fSeJSO, post-pzCbRM

## tetragon: refused; 9 requests

invalid write to stack R10 off=-744 size=8

post-Jh04m2, post-N5wXKA, post-X2sfqM, post-ZNotq8, post-dB6QVx, post-l3ObNt, post-vMzTvN, post-vQ5kS4, post-z2sCGR

## tetragon: refused; 1 requests

invalid write to stack R10 off=-800 size=8

post-JJoagQ

## tetragon: refused; 1 requests

invalid write to stack R10 off=-816 size=8

post-HE6rjy

## tetragon: refused; 2 requests

invalid write to stack R10 off=-824 size=8

post-7Jk1zZ, post-BZEDvA

## tetragon: refused; 1 requests

number of funcs in func_info doesn't match number of subprogs

post-Z9ztjU

## tracee: refused; 17 requests

BPF program is too large. Processed 16777217 insn

post-3Uazo3, post-BYpc61, post-DdXTqg, post-JKA8lH, post-MK9IhI, post-TnsNgx, post-VOLYpk, post-XJuVim, post-Zu6W0y, post-djjiwy, post-r9Lp3W, post-t69qvy, post-tOqwks, post-xKDiTz, post-xWXhAA, post-zL9Ezm, post-zxoS6w

## tracee: refused; 1 requests

R1 max value is outside of the allowed memory range

post-7wxpvs

## tracee: refused; 6 requests

R1 tried to subtract pointer from scalar

post-5BycZy, post-7Qnv2s, post-Fa3tiZ, post-NgKbN3, post-XNsb6b, post-hy9rXv

## tracee: refused; 3 requests

R2 max value is outside of the allowed memory range

post-nlZ2UW, post-rBe7PB, post-tEHD9B

## tracee: refused; 7 requests

R2 min value is outside of the allowed memory range

post-FAehEo, post-HH7346, post-HV0meE, post-Ln0D3L, post-PdgJV5, post-RuA1jG, post-leyAZW

## tracee: refused; 1 requests

R2 type=scalar expected=fp, pkt, pkt_meta, map_key, map_value, mem, ringbuf_mem, buf, trusted_ptr_

post-H1lcV9

## tracee: refused; 3 requests

R3 min value is outside of the allowed memory range

post-bTxmEa, post-j1Jnx6, post-lsxIbJ

## tracee: refused; 2 requests

R5 min value is outside of the allowed memory range

post-QxXP3m, post-TbY8k0

## tracee: refused; 1 requests

R6 min value is outside of the allowed memory range

post-LZV15h

## tracee: refused; 2 requests

access beyond struct (anon) at off 0 size 8

post-Xpuai5, post-l4q9XW

## tracee: refused; 3 requests

invalid func unknown#-1

post-HtW7P2, post-RWetOk, post-T5EMM4

## tracee: refused; 3 requests

invalid write to stack R10 off=-520 size=4

post-jJaGUV, post-pG39bL, post-pweIsT

## tracee: refused; 7 requests

invalid write to stack R10 off=-520 size=8

post-32eXpP, post-3rjXmg, post-HjFXMH, post-NKrkzP, post-RMTm3H, post-ReGUEB, post-dO0ERA

## tracee: refused; 2 requests

invalid write to stack R10 off=-528 size=8

post-rLjXt6, post-zxouP5

## tracee: refused; 2 requests

invalid write to stack R10 off=-536 size=4

post-X3m69G, post-bdmdyi

## tracee: refused; 2 requests

invalid write to stack R10 off=-544 size=8

post-Z0EyHT, post-bVURI0

## tracee: refused; 2 requests

invalid write to stack R10 off=-552 size=8

post-B0KoCB, post-DVhNxO

## tracee: refused; 1 requests

invalid write to stack R10 off=-584 size=8

post-B8AtyB

## tracee: refused; 4 requests

invalid write to stack R10 off=-592 size=8

post-BCcnzN, post-TNNfTY, post-X3O2c5, post-dAr0f5

## tracee: refused; 1 requests

invalid write to stack R10 off=-616 size=8

post-3EoiYE

## tracee: refused; 2 requests

invalid write to stack R10 off=-640 size=8

post-BaOvv0, post-DtnFwf

## tracee: refused; 1 requests

invalid write to stack R10 off=-648 size=8

post-1P8iCQ

## tracee: refused; 1 requests

invalid write to stack R10 off=-664 size=8

post-FALQqL

## tracee: refused; 1 requests

invalid write to stack R10 off=-672 size=8

post-7M3lwH

## tracee: refused; 1 requests

invalid write to stack R10 off=-680 size=8

post-3almT5

## tracee: refused; 1 requests

invalid write to stack R10 off=-704 size=8

post-3mXO9a

## tracee: refused; 1 requests

invalid write to stack R10 off=-712 size=8

post-7iw23e

## tracee: refused; 1 requests

invalid write to stack R10 off=-752 size=8

post-BiOXhs

## tracee: refused; 1 requests

invalid write to stack R10 off=-760 size=8

post-Rs1pDZ

## tracee: refused; 1 requests

invalid write to stack R10 off=-880 size=8

post-BGQq50
