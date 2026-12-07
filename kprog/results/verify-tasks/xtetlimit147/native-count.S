.text
.globl native_count
.type native_count,@function
native_count:
 mov %edi,%r10d
 mov %esi,%r11d
 xor %esi,%esi
 mov %r10d,%ecx
 mov %r11d,%eax
 sub %r11d,%ecx
 mov $0,%edi
 cmovb %edi,%ecx
 setb %dil
 ja 1f
 mov %r10d,%eax
1:
 xor %r8d,%r8d
 sub %r8,%r8
 mov %dil,%sil
 add %eax,%esi
 mov %r11d,%edi
 sub %esi,%edi
 pushfq
 pop %rdx
 mov %edi,%eax
 ret
.section .note.GNU-stack,"",@progbits
