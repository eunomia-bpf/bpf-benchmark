# First checker errors by application

Registers and numeric operands are normalized only in group names. Exact errors, B indices and processed-instruction counts are in verdicts.tsv. Each member is identified by request id.

## bcc: 2 — BPF program is too large. Processed N insn

post-12BpXc, post-hrK7nx

## bcc: 2 — R? invalid mem access 'scalar'

post-9830Es, post-U4xewU

## bcc: 1 — dereference of modified ctx ptr R? off=N disallowed

post-AgV8jz

## cilium: 29 — R? invalid mem access 'scalar'

post-1nhecH, post-7bhy3x, post-8UQlcG, post-9SR0WJ, post-EN3R8x, post-H7ZACD, post-IwWAfa, post-JQno3I, post-Jv6IVi, post-MTQxi2, post-PuYq2a, post-PyuQ7G, post-RfQgIX, post-TztHQI, post-UDZwHw, post-ZKqgCu, post-a8QccF, post-cMnunJ, post-dCOhmA, post-dJeNq5, post-e5xyPj, post-ep3Uok, post-ifooDe, post-jh6Quu, post-lDNzGx, post-m1VTfF, post-mUHv5U, post-odVNUI, post-tH0EJj

## cilium: 2 — R? offset is outside of the packet

post-3K6LOf, post-lPt6tY

## otel: 6 — R? invalid mem access 'scalar'

post-4MUfKG, post-Odott1, post-PEKabK, post-kGVjUk, post-p6cqdZ, post-rt7zhn

## otel: 2 — math between map_value pointer and register with unbounded min value is not allowed

post-OFJ1eS, post-PGLO7u

## tetragon: 46 — R? invalid mem access 'scalar'

post-13aOPX, post-1O5BCt, post-4ZAYYD, post-5b4fQ1, post-5eV9O9, post-7Gj4VU, post-CB43LY, post-CVkkMc, post-DHaseo, post-EQ9nmv, post-GIKKxi, post-HYWbzh, post-HqyBGr, post-HuY4Ms, post-JDlmxm, post-JmMrus, post-KzYFSe, post-L6J1al, post-LHaJjH, post-MFDlRY, post-MYRfun, post-Mkj4Dv, post-Ms6uAy, post-PWQsMX, post-SDoTDD, post-VwNP1n, post-WjFOXp, post-X3JuFO, post-YWt9mw, post-bVMZgO, post-bun9db, post-cLhjpw, post-dKWG7V, post-dUggZd, post-dmWd7j, post-dpffCU, post-f3Oqu3, post-fy1hb1, post-hWLTLu, post-iViDqz, post-kFExon, post-mq3flz, post-r0dzsF, post-vFhRi2, post-wpYulz, post-yh4dPf

## tetragon: 1 — R? unbounded memory access, make sure to bounds check any such access

post-zoQSF2

## tetragon: 50 — invalid write to stack R? off=-N size=N

post-0s9h2j, post-5K7kE9, post-6yvtCV, post-7ApPqO, post-8hwEv5, post-8y1jru, post-9QcPeN, post-A3LRBC, post-CRXsh1, post-DNdLhD, post-DuDiAg, post-EFJCpH, post-FSFcR6, post-Gx6qG2, post-JQ9EHS, post-L1KxCk, post-LcbOEZ, post-M2bWTw, post-Ne4c5g, post-PHtzZr, post-RIeJpg, post-S4DLHb, post-S4GUrE, post-TKR3a4, post-TTHgJp, post-TsB3bs, post-TwlW9v, post-V9UXHn, post-VENoHO, post-Vqo72S, post-WduVCC, post-XPJ8Pg, post-ZI3mEr, post-aPcKmW, post-bGvZb9, post-bJ20Ns, post-bcL5ql, post-fg2gAp, post-gX1al3, post-i8rflv, post-ia2FNO, post-l8UXoA, post-lVqhBV, post-lhWYB9, post-mpH6Gv, post-pI6l8d, post-ule59I, post-vGBOlO, post-vH7E0H, post-xKAsAh

## tracee: 127 — R? invalid mem access 'scalar'

post-0Zd0KG, post-0s5bPG, post-1JRXvY, post-1MhRVc, post-1x16of, post-2kO4j3, post-3EJcuD, post-3ICrqq, post-3wg0D2, post-4ZLWnI, post-5SyFnl, post-67SEYn, post-6ZvgvX, post-6lvjBh, post-71y6fh, post-7iPtmN, post-7rwzbs, post-7vL5se, post-8wjan3, post-9DP6tK, post-9DzzgJ, post-9f2nfr, post-9lEFzI, post-APpigy, post-AbkoOn, post-AkiUJ2, post-BCtbho, post-BDFRMt, post-BGAWas, post-BmIydG, post-DEtKbV, post-DRW6bj, post-E1L3Uy, post-E4C8aQ, post-FQ8ons, post-FWJgSO, post-Fd6x8u, post-GZE1UT, post-Gks1Ln, post-GvKABZ, post-Gx7hFK, post-Hj0Glo, post-IJen2h, post-IXETZy, post-JV8ZuE, post-JY7oJH, post-JnbpzZ, post-KItSY6, post-KQGAIV, post-LSEu4v, post-LYc4yz, post-MbcWYu, post-Mi6D90, post-MpoXtp, post-MvJzrl, post-Nl224y, post-Nsh81l, post-O6Ccyo, post-OiT9nK, post-QdfpaU, post-Sx01ES, post-UL37I6, post-Ud1RYD, post-VN1nwA, post-Vbr8q6, post-WUIHro, post-Wywo8J, post-WzkiRt, post-XAdB7Y, post-XmfnDb, post-XxEgoz, post-Y4KGVu, post-YJ8DaN, post-ZnDwkv, post-aLgrdH, post-bPXtWX, post-d0uhYQ, post-dQdoo5, post-dpj1Ba, post-eSaWEt, post-ei9IjK, post-f1QzvV, post-fBBMk9, post-fQC7PG, post-faiGAS, post-fwrGw1, post-g3rXmG, post-gkyVsF, post-gqPAGx, post-gqaCjV, post-gsRvro, post-h9UBfl, post-i1uoaS, post-iXPAA7, post-j33r6k, post-jFjsww, post-jzdLBT, post-kGfF8w, post-kPkTL9, post-l8qdMM, post-lMhRCh, post-nQ2pqw, post-nSmuIH, post-nsrlzF, post-o8cHqn, post-oQtfDS, post-p5bwh4, post-q5UtGl, post-q9evfW, post-qyCXeq, post-r1qK3U, post-rPCXXl, post-rk8fi9, post-rtWGHl, post-t7hfL4, post-tWMlC2, post-ucpjS1, post-vEQ3SG, post-vRoyVr, post-vsTDDo, post-wUO07P, post-wupDSy, post-x5cCW4, post-xphN8u, post-y674rb, post-ymB6y0, post-zfqTcT

## tracee: 3 — R? max value is outside of the allowed memory range

post-2m5FnS, post-FThtYp, post-rgPk8n

## tracee: 1 — R? min value is outside of the allowed memory range

post-ByqAD8

## tracee: 1 — R? type=scalar expected=ctx

post-dn41Tr

## tracee: 4 — R? type=scalar expected=fp, pkt, pkt_meta, map_key, map_value, mem, ringbuf_mem, buf, trusted_ptr_

post-7t9BDI, post-GGEWu5, post-GJJQGA, post-LfbSoQ

## tracee: 2 — access beyond struct (anon) at off N size N

post-Kz5ys3, post-v5OkZx

## tracee: 2 — dereference of modified ctx ptr R? off=N disallowed

post-hA2pHC, post-sx7JR4

## tracee: 9 — invalid write to stack R? off=-N size=N

post-039emL, post-6o79DM, post-FTyIru, post-MtIuQx, post-NJvQpp, post-ZxiWE9, post-cFmuAG, post-fsr1yA, post-iHEGcn

## tracee: 1 — verifier bug: backtracking idx -N

post-lWi6aF
