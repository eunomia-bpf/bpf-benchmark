
/workspaces/kprog-raw/aframe132/after.o:	file format elf64-bpf

Disassembly of section .text:

0000000000000000 <sample>:
       0:	bf 20 00 00 00 00 00 00	r0 = r2
       1:	a7 00 00 00 03 00 00 00	r0 ^= 0x3
       2:	bf 02 00 00 00 00 00 00	r2 = r0
       3:	87 02 00 00 00 00 00 00	r2 = -r2
       4:	4f 20 00 00 00 00 00 00	r0 |= r2
       5:	77 00 00 00 3f 00 00 00	r0 >>= 0x3f
       6:	07 00 00 00 ff ff ff ff	r0 += -0x1
       7:	5f 30 00 00 00 00 00 00	r0 &= r3
       8:	a7 00 00 00 ff ff ff ff	r0 ^= -0x1
       9:	5f 10 00 00 00 00 00 00	r0 &= r1
      10:	95 00 00 00 00 00 00 00	exit
