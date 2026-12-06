For every unsigned 32-bit x, (x >> 2) << 2 equals x & 0xfffffffc. Neither shift overflows a 64-bit register. The result feeds the existing x86 ALU flag calculation and register-width write. The selection requires a 32-bit immediate AND with the exact constant 0xfffffffc; all other operations retain their existing result calculation.

The captured B36534 interval includes 132..1000. B36536 AND -4 gives the checker 0..1000. The shift-pair image of 132..1000 is 132..1000. P0x223c bound checking remains the source branch.
