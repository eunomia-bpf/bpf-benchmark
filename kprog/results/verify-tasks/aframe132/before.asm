
/workspaces/kprog-raw/aframe132/before.o:	file format elf64-bpf

Disassembly of section .text:

0000000000000000 <sample>:
       0:	bf 30 00 00 00 00 00 00	r0 = r3
       1:	a7 02 00 00 03 00 00 00	r2 ^= 0x3
       2:	bf 23 00 00 00 00 00 00	r3 = r2
       3:	87 03 00 00 00 00 00 00	r3 = -r3
       4:	4f 32 00 00 00 00 00 00	r2 |= r3
       5:	a7 00 00 00 ff ff ff ff	r0 ^= -0x1
       6:	65 02 01 00 ff ff ff ff	if r2 s> -0x1 goto +0x1 <LBB0_2>
       7:	b7 00 00 00 ff ff ff ff	r0 = -0x1

0000000000000040 <LBB0_2>:
       8:	5f 10 00 00 00 00 00 00	r0 &= r1
       9:	95 00 00 00 00 00 00 00	exit
