# First refusals and generation errors by application

## bcc: refused; 1 requests

dereference of modified ctx ptr R2 off=30 disallowed

post-AgV8jz

## cilium: refused; 5 requests

R1 invalid mem access 'scalar'

post-PyuQ7G, post-RfQgIX, post-TztHQI, post-ZKqgCu, post-cMnunJ

## cilium: refused; 12 requests

R1 type=scalar expected=map_ptr

post-3K6LOf, post-8UQlcG, post-H7ZACD, post-Jv6IVi, post-PuYq2a, post-UDZwHw, post-a8QccF, post-e5xyPj, post-jh6Quu, post-lPt6tY, post-m1VTfF, post-odVNUI

## cilium: refused; 3 requests

R2 invalid mem access 'scalar'

post-7bhy3x, post-JQno3I, post-lDNzGx

## cilium: refused; 2 requests

R3 type=scalar expected=fp, pkt, pkt_meta, map_key, map_value, mem, ringbuf_mem, buf, trusted_ptr_

post-1nhecH, post-9SR0WJ

## cilium: refused; 4 requests

R6 invalid mem access 'scalar'

post-EN3R8x, post-IwWAfa, post-MTQxi2, post-ep3Uok

## katran: refused; 1 requests

R1 offset is outside of the packet

post-nviD7W

## otel: refused; 5 requests

R1 type=scalar expected=ctx

post-4MUfKG, post-Odott1, post-PGLO7u, post-dvpaJS, post-xJn0TD

## otel: refused; 1 requests

R1 type=scalar expected=fp, pkt, pkt_meta, map_key, map_value, mem, ringbuf_mem, buf, trusted_ptr_

post-VDKo39

## otel: refused; 2 requests

R2 invalid mem access 'scalar'

post-p6cqdZ, post-zTl1tu

## otel: refused; 1 requests

R8 unbounded memory access, make sure to bounds check any such access

post-OFJ1eS

## tetragon: refused; 2 requests

R1 type=scalar expected=fp, pkt, pkt_meta, map_key, map_value, mem, ringbuf_mem, buf, trusted_ptr_

post-13aOPX, post-1O5BCt

## tetragon: refused; 1 requests

invalid write to stack R10 off=-632 size=8

post-6yvtCV

## tetragon: refused; 1 requests

invalid write to stack R10 off=-648 size=8

post-0s9h2j
