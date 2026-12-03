# Sixth-argument copy: instruction evidence

All programs below use the retained generated objects from candidate 9137c6c2a53c43078c82d3ddff2c6c8175a2c56c. No regeneration or load was performed for this investigation.

## Retained first refusal

For post-GZE1UT, post-Gx7hFK, post-ei9IjK, post-fQC7PG and post-i1uoaS, vlog.py reports B112220: R2 min value is outside of the allowed memory range; processed=432492, stack=424. post-y674rb had not completed its final load when this investigation began; its earlier narrow candidate has the same B112220 refusal.

The final post-GZE1UT log states B112212 loads task_info_map (value_size=200) at offset152, B112219 adds R8=48, and B112220 reads one byte at offset200. Debug source maps that access to P0x1e39: movzx ecx,BYTE PTR [rbp+rax].

## Exact immutable table and native copy path

The proof object .native_link_rodata table_10 contains sixteen little-endian u32 values: [0,4,4,8,8,2,1,8,0,8,0,0,0,2,88,0]. Entry14 at byte0x38 is88.

P0x329 reads the events-map result at +8 and P0x32d stores it at event_data+0x7de0. P0x1bda loads that word and P0x1be1 shifts it right40 bits; P0x1be5 reads its sixth type byte. The P0x1be8/1bf3 checks admit type14.

P0x1c0f sets RBP=task_info_map+152. For type14, bit14 of0xa880 is clear, so P0x1c1c/1c20 skip the pointer load at1c22. P0x1c26 reads table14=88 into EBX. Bit14 of0x177e is clear, and type14 differs from11,15,13, so P0x1c2f/1cd7..1cee reach1c35.

The P0x1c35/1c38/1c3b affine cap admits88: (88-111) mod2^32=0xffffffe9, which is at least0xffffff92. With the output cursor within its admitted bound, P0x1c85/1c8e select the signed-negative kernel-address copy.

P0x1c97 initializes the source index to0; P0x1ca2 reads eight bytes at [RBP+RAX]; P0x1cab/1cae/1cb1/1cb3/1cb5 advance the read index by8 and loop while the next eight-byte element fits the88-byte size. Its seventh read has RAX=48 and reads task_info_map+200, past the200-byte map value. This overread is already expressed in frozen P.

## Distinction from the current byte-first refusal

The retained B byte-refusal state has a size interval48..55 followed by low-bit tests selecting an odd size. Exact table values contain no odd size in48..55; the only odd entry is1. Thus that particular byte-first checker path loses the table-value fact in B. Its first refusal is not a concrete execution trace of P. Independently, the exact type14=88 path above contains a native source overread at P0x1ca2. Preserving exact table facts would still require that native path to stay declined.

## Per-program proof excerpts

### post-GZE1UT

trace_ret_process_vm_writev; proof sha256 e5944b642d783fbf8c56858ff3fd4a2409a99daacb187a17adcf7c814fd5d09b

```text
     329:	48 8b 48 08          	mov    rcx,QWORD PTR [rax+0x8]
     32d:	49 89 8e e0 7d 00 00 	mov    QWORD PTR [r14+0x7de0],rcx
    1bda:	49 8b 8e e0 7d 00 00 	mov    rcx,QWORD PTR [r14+0x7de0]
    1be1:	48 c1 e9 28          	shr    rcx,0x28
    1be5:	0f b6 c1             	movzx  eax,cl
    1be8:	83 f8 0f             	cmp    eax,0xf
    1bf3:	0f 84 de 02 00 00    	je     1ed7 <trace_ret_process_vm_writev+0x1ed7>
    1c0f:	49 8d ad 98 00 00 00 	lea    rbp,[r13+0x98]
    1c16:	41 b8 80 a8 00 00    	mov    r8d,0xa880
    1c1c:	49 0f a3 f8          	bt     r8,rdi
    1c20:	73 04                	jae    1c26 <trace_ret_process_vm_writev+0x1c26>
    1c26:	8b 1c 8a             	mov    ebx,DWORD PTR [rdx+rcx*4]
    1c29:	f7 c6 7e 17 00 00    	test   esi,0x177e
    1c2f:	0f 84 a2 00 00 00    	je     1cd7 <trace_ret_process_vm_writev+0x1cd7>
    1c35:	8d 43 91             	lea    eax,[rbx-0x6f]
    1c38:	83 f8 92             	cmp    eax,0xffffff92
    1c3b:	0f 82 96 02 00 00    	jb     1ed7 <trace_ret_process_vm_writev+0x1ed7>
    1ca2:	48 8b 54 05 00       	mov    rdx,QWORD PTR [rbp+rax*1+0x0]
    1cab:	8d 41 08             	lea    eax,[rcx+0x8]
    1cae:	83 c1 10             	add    ecx,0x10
    1cb1:	39 d9                	cmp    ecx,ebx
    1cb3:	89 c1                	mov    ecx,eax
    1cb5:	76 e9                	jbe    1ca0 <trace_ret_process_vm_writev+0x1ca0>
    1cd7:	83 f8 0b             	cmp    eax,0xb
    1cda:	74 40                	je     1d1c <trace_ret_process_vm_writev+0x1d1c>
    1ce2:	83 f8 0f             	cmp    eax,0xf
    1ce5:	0f 84 83 01 00 00    	je     1e6e <trace_ret_process_vm_writev+0x1e6e>
    1ceb:	83 f8 0d             	cmp    eax,0xd
    1cee:	0f 85 41 ff ff ff    	jne    1c35 <trace_ret_process_vm_writev+0x1c35>
    1e39:	0f b6 4c 05 00       	movzx  ecx,BYTE PTR [rbp+rax*1+0x0]
```

```text
/workspaces/kprog-raw/xrange5/final/gen/x86_kvm_corpus_20261201_143829_608812-post-GZE1UT/trusted_x86.proof.o:     file format elf64-x86-64

Contents of section .native_link_rodata:
 0000 00000000 04000000 04000000 08000000  ................
 0010 08000000 02000000 01000000 08000000  ................
 0020 00000000 08000000 00000000 00000000  ................
 0030 00000000 02000000 58000000 00000000  ........X.......
```

### post-Gx7hFK

trace_ret_dup2; proof sha256 13d07ded1823da9862eec9b802e776b3c1b49ed950a3d8300050abeee9ba35f0

```text
     329:	48 8b 48 08          	mov    rcx,QWORD PTR [rax+0x8]
     32d:	49 89 8e e0 7d 00 00 	mov    QWORD PTR [r14+0x7de0],rcx
    1bda:	49 8b 8e e0 7d 00 00 	mov    rcx,QWORD PTR [r14+0x7de0]
    1be1:	48 c1 e9 28          	shr    rcx,0x28
    1be5:	0f b6 c1             	movzx  eax,cl
    1be8:	83 f8 0f             	cmp    eax,0xf
    1bf3:	0f 84 de 02 00 00    	je     1ed7 <trace_ret_dup2+0x1ed7>
    1c0f:	49 8d ad 98 00 00 00 	lea    rbp,[r13+0x98]
    1c16:	41 b8 80 a8 00 00    	mov    r8d,0xa880
    1c1c:	49 0f a3 f8          	bt     r8,rdi
    1c20:	73 04                	jae    1c26 <trace_ret_dup2+0x1c26>
    1c26:	8b 1c 8a             	mov    ebx,DWORD PTR [rdx+rcx*4]
    1c29:	f7 c6 7e 17 00 00    	test   esi,0x177e
    1c2f:	0f 84 a2 00 00 00    	je     1cd7 <trace_ret_dup2+0x1cd7>
    1c35:	8d 43 91             	lea    eax,[rbx-0x6f]
    1c38:	83 f8 92             	cmp    eax,0xffffff92
    1c3b:	0f 82 96 02 00 00    	jb     1ed7 <trace_ret_dup2+0x1ed7>
    1ca2:	48 8b 54 05 00       	mov    rdx,QWORD PTR [rbp+rax*1+0x0]
    1cab:	8d 41 08             	lea    eax,[rcx+0x8]
    1cae:	83 c1 10             	add    ecx,0x10
    1cb1:	39 d9                	cmp    ecx,ebx
    1cb3:	89 c1                	mov    ecx,eax
    1cb5:	76 e9                	jbe    1ca0 <trace_ret_dup2+0x1ca0>
    1cd7:	83 f8 0b             	cmp    eax,0xb
    1cda:	74 40                	je     1d1c <trace_ret_dup2+0x1d1c>
    1ce2:	83 f8 0f             	cmp    eax,0xf
    1ce5:	0f 84 83 01 00 00    	je     1e6e <trace_ret_dup2+0x1e6e>
    1ceb:	83 f8 0d             	cmp    eax,0xd
    1cee:	0f 85 41 ff ff ff    	jne    1c35 <trace_ret_dup2+0x1c35>
    1e39:	0f b6 4c 05 00       	movzx  ecx,BYTE PTR [rbp+rax*1+0x0]
```

```text
/workspaces/kprog-raw/xrange5/final/gen/x86_kvm_corpus_20261201_143829_608812-post-Gx7hFK/trusted_x86.proof.o:     file format elf64-x86-64

Contents of section .native_link_rodata:
 0000 00000000 04000000 04000000 08000000  ................
 0010 08000000 02000000 01000000 08000000  ................
 0020 00000000 08000000 00000000 00000000  ................
 0030 00000000 02000000 58000000 00000000  ........X.......
```

### post-ei9IjK

trace_ret_ptrace; proof sha256 40b2b9640733ffc3259886f64033e0df08009fab97e30126d15f6b27b528db2a

```text
     329:	48 8b 48 08          	mov    rcx,QWORD PTR [rax+0x8]
     32d:	49 89 8e e0 7d 00 00 	mov    QWORD PTR [r14+0x7de0],rcx
    1bda:	49 8b 8e e0 7d 00 00 	mov    rcx,QWORD PTR [r14+0x7de0]
    1be1:	48 c1 e9 28          	shr    rcx,0x28
    1be5:	0f b6 c1             	movzx  eax,cl
    1be8:	83 f8 0f             	cmp    eax,0xf
    1bf3:	0f 84 de 02 00 00    	je     1ed7 <trace_ret_ptrace+0x1ed7>
    1c0f:	49 8d ad 98 00 00 00 	lea    rbp,[r13+0x98]
    1c16:	41 b8 80 a8 00 00    	mov    r8d,0xa880
    1c1c:	49 0f a3 f8          	bt     r8,rdi
    1c20:	73 04                	jae    1c26 <trace_ret_ptrace+0x1c26>
    1c26:	8b 1c 8a             	mov    ebx,DWORD PTR [rdx+rcx*4]
    1c29:	f7 c6 7e 17 00 00    	test   esi,0x177e
    1c2f:	0f 84 a2 00 00 00    	je     1cd7 <trace_ret_ptrace+0x1cd7>
    1c35:	8d 43 91             	lea    eax,[rbx-0x6f]
    1c38:	83 f8 92             	cmp    eax,0xffffff92
    1c3b:	0f 82 96 02 00 00    	jb     1ed7 <trace_ret_ptrace+0x1ed7>
    1ca2:	48 8b 54 05 00       	mov    rdx,QWORD PTR [rbp+rax*1+0x0]
    1cab:	8d 41 08             	lea    eax,[rcx+0x8]
    1cae:	83 c1 10             	add    ecx,0x10
    1cb1:	39 d9                	cmp    ecx,ebx
    1cb3:	89 c1                	mov    ecx,eax
    1cb5:	76 e9                	jbe    1ca0 <trace_ret_ptrace+0x1ca0>
    1cd7:	83 f8 0b             	cmp    eax,0xb
    1cda:	74 40                	je     1d1c <trace_ret_ptrace+0x1d1c>
    1ce2:	83 f8 0f             	cmp    eax,0xf
    1ce5:	0f 84 83 01 00 00    	je     1e6e <trace_ret_ptrace+0x1e6e>
    1ceb:	83 f8 0d             	cmp    eax,0xd
    1cee:	0f 85 41 ff ff ff    	jne    1c35 <trace_ret_ptrace+0x1c35>
    1e39:	0f b6 4c 05 00       	movzx  ecx,BYTE PTR [rbp+rax*1+0x0]
```

```text
/workspaces/kprog-raw/xrange5/final/gen/x86_kvm_corpus_20261201_143829_608812-post-ei9IjK/trusted_x86.proof.o:     file format elf64-x86-64

Contents of section .native_link_rodata:
 0000 00000000 04000000 04000000 08000000  ................
 0010 08000000 02000000 01000000 08000000  ................
 0020 00000000 08000000 00000000 00000000  ................
 0030 00000000 02000000 58000000 00000000  ........X.......
```

### post-fQC7PG

trace_ret_dup3; proof sha256 955cdd75f71a156b5e994c36792a85bf6492fb6b7420cfad7172def07db8d036

```text
     329:	48 8b 48 08          	mov    rcx,QWORD PTR [rax+0x8]
     32d:	49 89 8e e0 7d 00 00 	mov    QWORD PTR [r14+0x7de0],rcx
    1bda:	49 8b 8e e0 7d 00 00 	mov    rcx,QWORD PTR [r14+0x7de0]
    1be1:	48 c1 e9 28          	shr    rcx,0x28
    1be5:	0f b6 c1             	movzx  eax,cl
    1be8:	83 f8 0f             	cmp    eax,0xf
    1bf3:	0f 84 de 02 00 00    	je     1ed7 <trace_ret_dup3+0x1ed7>
    1c0f:	49 8d ad 98 00 00 00 	lea    rbp,[r13+0x98]
    1c16:	41 b8 80 a8 00 00    	mov    r8d,0xa880
    1c1c:	49 0f a3 f8          	bt     r8,rdi
    1c20:	73 04                	jae    1c26 <trace_ret_dup3+0x1c26>
    1c26:	8b 1c 8a             	mov    ebx,DWORD PTR [rdx+rcx*4]
    1c29:	f7 c6 7e 17 00 00    	test   esi,0x177e
    1c2f:	0f 84 a2 00 00 00    	je     1cd7 <trace_ret_dup3+0x1cd7>
    1c35:	8d 43 91             	lea    eax,[rbx-0x6f]
    1c38:	83 f8 92             	cmp    eax,0xffffff92
    1c3b:	0f 82 96 02 00 00    	jb     1ed7 <trace_ret_dup3+0x1ed7>
    1ca2:	48 8b 54 05 00       	mov    rdx,QWORD PTR [rbp+rax*1+0x0]
    1cab:	8d 41 08             	lea    eax,[rcx+0x8]
    1cae:	83 c1 10             	add    ecx,0x10
    1cb1:	39 d9                	cmp    ecx,ebx
    1cb3:	89 c1                	mov    ecx,eax
    1cb5:	76 e9                	jbe    1ca0 <trace_ret_dup3+0x1ca0>
    1cd7:	83 f8 0b             	cmp    eax,0xb
    1cda:	74 40                	je     1d1c <trace_ret_dup3+0x1d1c>
    1ce2:	83 f8 0f             	cmp    eax,0xf
    1ce5:	0f 84 83 01 00 00    	je     1e6e <trace_ret_dup3+0x1e6e>
    1ceb:	83 f8 0d             	cmp    eax,0xd
    1cee:	0f 85 41 ff ff ff    	jne    1c35 <trace_ret_dup3+0x1c35>
    1e39:	0f b6 4c 05 00       	movzx  ecx,BYTE PTR [rbp+rax*1+0x0]
```

```text
/workspaces/kprog-raw/xrange5/final/gen/x86_kvm_corpus_20261201_143829_608812-post-fQC7PG/trusted_x86.proof.o:     file format elf64-x86-64

Contents of section .native_link_rodata:
 0000 00000000 04000000 04000000 08000000  ................
 0010 08000000 02000000 01000000 08000000  ................
 0020 00000000 08000000 00000000 00000000  ................
 0030 00000000 02000000 58000000 00000000  ........X.......
```

### post-i1uoaS

trace_ret_dup; proof sha256 daa4c9ea3b9be4d09713a87fe423c29f44caba87c26d1f97811a7ee5f5aeee78

```text
     329:	48 8b 48 08          	mov    rcx,QWORD PTR [rax+0x8]
     32d:	49 89 8e e0 7d 00 00 	mov    QWORD PTR [r14+0x7de0],rcx
    1bda:	49 8b 8e e0 7d 00 00 	mov    rcx,QWORD PTR [r14+0x7de0]
    1be1:	48 c1 e9 28          	shr    rcx,0x28
    1be5:	0f b6 c1             	movzx  eax,cl
    1be8:	83 f8 0f             	cmp    eax,0xf
    1bf3:	0f 84 de 02 00 00    	je     1ed7 <trace_ret_dup+0x1ed7>
    1c0f:	49 8d ad 98 00 00 00 	lea    rbp,[r13+0x98]
    1c16:	41 b8 80 a8 00 00    	mov    r8d,0xa880
    1c1c:	49 0f a3 f8          	bt     r8,rdi
    1c20:	73 04                	jae    1c26 <trace_ret_dup+0x1c26>
    1c26:	8b 1c 8a             	mov    ebx,DWORD PTR [rdx+rcx*4]
    1c29:	f7 c6 7e 17 00 00    	test   esi,0x177e
    1c2f:	0f 84 a2 00 00 00    	je     1cd7 <trace_ret_dup+0x1cd7>
    1c35:	8d 43 91             	lea    eax,[rbx-0x6f]
    1c38:	83 f8 92             	cmp    eax,0xffffff92
    1c3b:	0f 82 96 02 00 00    	jb     1ed7 <trace_ret_dup+0x1ed7>
    1ca2:	48 8b 54 05 00       	mov    rdx,QWORD PTR [rbp+rax*1+0x0]
    1cab:	8d 41 08             	lea    eax,[rcx+0x8]
    1cae:	83 c1 10             	add    ecx,0x10
    1cb1:	39 d9                	cmp    ecx,ebx
    1cb3:	89 c1                	mov    ecx,eax
    1cb5:	76 e9                	jbe    1ca0 <trace_ret_dup+0x1ca0>
    1cd7:	83 f8 0b             	cmp    eax,0xb
    1cda:	74 40                	je     1d1c <trace_ret_dup+0x1d1c>
    1ce2:	83 f8 0f             	cmp    eax,0xf
    1ce5:	0f 84 83 01 00 00    	je     1e6e <trace_ret_dup+0x1e6e>
    1ceb:	83 f8 0d             	cmp    eax,0xd
    1cee:	0f 85 41 ff ff ff    	jne    1c35 <trace_ret_dup+0x1c35>
    1e39:	0f b6 4c 05 00       	movzx  ecx,BYTE PTR [rbp+rax*1+0x0]
```

```text
/workspaces/kprog-raw/xrange5/final/gen/x86_kvm_corpus_20261201_143829_608812-post-i1uoaS/trusted_x86.proof.o:     file format elf64-x86-64

Contents of section .native_link_rodata:
 0000 00000000 04000000 04000000 08000000  ................
 0010 08000000 02000000 01000000 08000000  ................
 0020 00000000 08000000 00000000 00000000  ................
 0030 00000000 02000000 58000000 00000000  ........X.......
```

### post-y674rb

trace_ret_arch_prctl; proof sha256 5ec0d26435b51f70ff201e4de9a8b29eda32dd92717a5f5347efed45ac72c204

```text
     329:	48 8b 48 08          	mov    rcx,QWORD PTR [rax+0x8]
     32d:	49 89 8e e0 7d 00 00 	mov    QWORD PTR [r14+0x7de0],rcx
    1bda:	49 8b 8e e0 7d 00 00 	mov    rcx,QWORD PTR [r14+0x7de0]
    1be1:	48 c1 e9 28          	shr    rcx,0x28
    1be5:	0f b6 c1             	movzx  eax,cl
    1be8:	83 f8 0f             	cmp    eax,0xf
    1bf3:	0f 84 de 02 00 00    	je     1ed7 <trace_ret_arch_prctl+0x1ed7>
    1c0f:	49 8d ad 98 00 00 00 	lea    rbp,[r13+0x98]
    1c16:	41 b8 80 a8 00 00    	mov    r8d,0xa880
    1c1c:	49 0f a3 f8          	bt     r8,rdi
    1c20:	73 04                	jae    1c26 <trace_ret_arch_prctl+0x1c26>
    1c26:	8b 1c 8a             	mov    ebx,DWORD PTR [rdx+rcx*4]
    1c29:	f7 c6 7e 17 00 00    	test   esi,0x177e
    1c2f:	0f 84 a2 00 00 00    	je     1cd7 <trace_ret_arch_prctl+0x1cd7>
    1c35:	8d 43 91             	lea    eax,[rbx-0x6f]
    1c38:	83 f8 92             	cmp    eax,0xffffff92
    1c3b:	0f 82 96 02 00 00    	jb     1ed7 <trace_ret_arch_prctl+0x1ed7>
    1ca2:	48 8b 54 05 00       	mov    rdx,QWORD PTR [rbp+rax*1+0x0]
    1cab:	8d 41 08             	lea    eax,[rcx+0x8]
    1cae:	83 c1 10             	add    ecx,0x10
    1cb1:	39 d9                	cmp    ecx,ebx
    1cb3:	89 c1                	mov    ecx,eax
    1cb5:	76 e9                	jbe    1ca0 <trace_ret_arch_prctl+0x1ca0>
    1cd7:	83 f8 0b             	cmp    eax,0xb
    1cda:	74 40                	je     1d1c <trace_ret_arch_prctl+0x1d1c>
    1ce2:	83 f8 0f             	cmp    eax,0xf
    1ce5:	0f 84 83 01 00 00    	je     1e6e <trace_ret_arch_prctl+0x1e6e>
    1ceb:	83 f8 0d             	cmp    eax,0xd
    1cee:	0f 85 41 ff ff ff    	jne    1c35 <trace_ret_arch_prctl+0x1c35>
    1e39:	0f b6 4c 05 00       	movzx  ecx,BYTE PTR [rbp+rax*1+0x0]
```

```text
/workspaces/kprog-raw/xrange5/final/gen/x86_kvm_corpus_20261201_143829_608812-post-y674rb/trusted_x86.proof.o:     file format elf64-x86-64

Contents of section .native_link_rodata:
 0000 00000000 04000000 04000000 08000000  ................
 0010 08000000 02000000 01000000 08000000  ................
 0020 00000000 08000000 00000000 00000000  ................
 0030 00000000 02000000 58000000 00000000  ........X.......
```

