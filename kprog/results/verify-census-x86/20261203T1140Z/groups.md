# First refusal and error groups

Every request is listed by its first checker message. Loader errors and generation errors retain their separate status.

## bcc: refused; 1 requests

dereference of modified ctx ptr R2 off=30 disallowed

post-AgV8jz

## cilium: refused; 5 requests

R0 invalid mem access 'scalar'

post-PuYq2a, post-a8QccF, post-e5xyPj, post-jh6Quu, post-m1VTfF

## cilium: refused; 2 requests

R2 offset is outside of the packet

post-3K6LOf, post-lPt6tY

## otel: refused; 1 requests

R0 invalid mem access 'scalar'

post-Odott1

## otel: refused; 1 requests

R2 invalid mem access 'scalar'

post-p6cqdZ

## tetragon: generation-error; 1 requests

timeout 7200 s

post-JnVyYp

## tetragon: refused; 1 requests

R0 invalid mem access 'scalar'

post-HqyBGr

## tetragon: refused; 2 requests

R1 max value is outside of the allowed memory range

post-fg2gAp, post-vGBOlO

## tetragon: refused; 14 requests

R2 invalid mem access 'scalar'

post-13aOPX, post-1O5BCt, post-CVkkMc, post-GIKKxi, post-HYWbzh, post-KzYFSe, post-PWQsMX, post-SDoTDD, post-WjFOXp, post-dUggZd, post-f3Oqu3, post-iViDqz, post-kFExon, post-yh4dPf

## tetragon: refused; 1 requests

R4 unbounded memory access, make sure to bounds check any such access

post-zoQSF2

## tetragon: refused; 31 requests

invalid write to stack R10 off=-520 size=8

post-5K7kE9, post-7ApPqO, post-8hwEv5, post-8y1jru, post-9QcPeN, post-CRXsh1, post-EFJCpH, post-Gx6qG2, post-L1KxCk, post-M2bWTw, post-Ne4c5g, post-RIeJpg, post-S4DLHb, post-S4GUrE, post-TKR3a4, post-TTHgJp, post-TsB3bs, post-VENoHO, post-Vqo72S, post-WduVCC, post-XPJ8Pg, post-aPcKmW, post-bGvZb9, post-bJ20Ns, post-gX1al3, post-i8rflv, post-ia2FNO, post-l8UXoA, post-mpH6Gv, post-pI6l8d, post-xKAsAh

## tetragon: refused; 14 requests

invalid write to stack R10 off=-552 size=8

post-6yvtCV, post-A3LRBC, post-DNdLhD, post-DuDiAg, post-FSFcR6, post-JQ9EHS, post-LcbOEZ, post-PHtzZr, post-TwlW9v, post-V9UXHn, post-ZI3mEr, post-bcL5ql, post-lVqhBV, post-lhWYB9

## tetragon: refused; 3 requests

invalid write to stack R10 off=-656 size=8

post-0s9h2j, post-ule59I, post-vH7E0H

## tracee: load-error; 2 requests

loader rc=-9; no checker verdict or refusal message

post-MbcWYu, post-xphN8u

## tracee: refused; 1 requests

BPF program is too large. Processed 16777217 insn

post-rPCXXl

## tracee: refused; 4 requests

R0 invalid mem access 'scalar'

post-0Zd0KG, post-AkiUJ2, post-LYc4yz, post-XxEgoz

## tracee: refused; 7 requests

R1 invalid mem access 'scalar'

post-9DzzgJ, post-AbkoOn, post-E1L3Uy, post-KItSY6, post-MvJzrl, post-Ud1RYD, post-jFjsww

## tracee: refused; 4 requests

R1 type=scalar expected=ctx

post-3EJcuD, post-71y6fh, post-dn41Tr, post-oQtfDS

## tracee: refused; 6 requests

R1 type=scalar expected=fp, pkt, pkt_meta, map_key, map_value, mem, ringbuf_mem, buf, trusted_ptr_

post-7t9BDI, post-GGEWu5, post-GJJQGA, post-LfbSoQ, post-O6Ccyo, post-q5UtGl

## tracee: refused; 1 requests

R1 type=scalar expected=map_ptr

post-l8qdMM

## tracee: refused; 34 requests

R2 invalid mem access 'scalar'

post-0s5bPG, post-1JRXvY, post-6ZvgvX, post-6lvjBh, post-7iPtmN, post-7rwzbs, post-9DP6tK, post-BCtbho, post-DRW6bj, post-E4C8aQ, post-FQ8ons, post-JY7oJH, post-LSEu4v, post-Mi6D90, post-Nl224y, post-QdfpaU, post-VN1nwA, post-Wywo8J, post-Y4KGVu, post-aLgrdH, post-fwrGw1, post-g3rXmG, post-gqPAGx, post-jzdLBT, post-nQ2pqw, post-nSmuIH, post-nsrlzF, post-o8cHqn, post-p5bwh4, post-qyCXeq, post-r1qK3U, post-rk8fi9, post-wUO07P, post-wupDSy

## tracee: refused; 2 requests

R2 max value is outside of the allowed memory range

post-8wjan3, post-rgPk8n

## tracee: refused; 7 requests

R2 type=scalar expected=fp, pkt, pkt_meta, map_key, map_value, mem, ringbuf_mem, buf, trusted_ptr_

post-BmIydG, post-IJen2h, post-UL37I6, post-d0uhYQ, post-gkyVsF, post-lMhRCh, post-tWMlC2

## tracee: refused; 12 requests

R3 invalid mem access 'scalar'

post-1MhRVc, post-4ZLWnI, post-DEtKbV, post-Hj0Glo, post-KQGAIV, post-MpoXtp, post-WUIHro, post-YJ8DaN, post-dQdoo5, post-f1QzvV, post-gsRvro, post-t7hfL4

## tracee: refused; 7 requests

R3 max value is outside of the allowed memory range

post-FThtYp, post-GZE1UT, post-Gx7hFK, post-ei9IjK, post-fQC7PG, post-i1uoaS, post-y674rb

## tracee: refused; 4 requests

R4 invalid mem access 'scalar'

post-2kO4j3, post-XmfnDb, post-bPXtWX, post-faiGAS

## tracee: refused; 1 requests

R4 max value is outside of the allowed memory range

post-2m5FnS

## tracee: refused; 4 requests

R4 min value is outside of the allowed memory range

post-ByqAD8, post-ZnDwkv, post-q9evfW, post-ymB6y0

## tracee: refused; 4 requests

R5 invalid mem access 'scalar'

post-3wg0D2, post-JnbpzZ, post-eSaWEt, post-iXPAA7

## tracee: refused; 1 requests

R5 min value is outside of the allowed memory range

post-BGAWas

## tracee: refused; 1 requests

R9 invalid mem access 'scalar'

post-vEQ3SG

## tracee: refused; 2 requests

The sequence of 65537 jumps is too complex.

post-Fd6x8u, post-JV8ZuE

## tracee: refused; 2 requests

access beyond struct (anon) at off 0 size 8

post-Kz5ys3, post-v5OkZx

## tracee: refused; 6 requests

dereference of modified ctx ptr R1 off=40 disallowed

post-9f2nfr, post-OiT9nK, post-Vbr8q6, post-WzkiRt, post-j33r6k, post-zfqTcT

## tracee: refused; 1 requests

dereference of modified ctx ptr R3 off=112 disallowed

post-sx7JR4

## tracee: refused; 1 requests

dereference of modified ctx ptr R3 off=96 disallowed

post-hA2pHC

## tracee: refused; 4 requests

invalid write to stack R10 off=-520 size=4

post-FTyIru, post-MtIuQx, post-NJvQpp, post-x5cCW4

## tracee: refused; 4 requests

invalid write to stack R10 off=-520 size=8

post-6o79DM, post-cFmuAG, post-fBBMk9, post-fsr1yA

## tracee: refused; 1 requests

invalid write to stack R10 off=-528 size=8

post-7vL5se

## tracee: refused; 1 requests

invalid write to stack R10 off=-568 size=8

post-039emL

## tracee: refused; 1 requests

invalid write to stack R10 off=-592 size=8

post-iHEGcn

## tracee: refused; 1 requests

invalid write to stack R10 off=-600 size=8

post-Sx01ES

## tracee: refused; 1 requests

invalid write to stack R10 off=-624 size=8

post-ZxiWE9

## tracee: refused; 1 requests

verifier bug: backtracking idx -1

post-lWi6aF
