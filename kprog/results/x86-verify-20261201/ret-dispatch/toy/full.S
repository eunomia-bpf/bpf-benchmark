	.text
	.globl neg_entry
	.type neg_entry,@function
neg_entry:
	sub $8,%rsp
	call sub1
	call sub1
	xor %eax,%eax
	add $8,%rsp
	ret
	.size neg_entry, .-neg_entry
	.type sub1,@function
sub1:
	movq $0x1234,(%rsp)
	mov 112(%rdi),%rax
	ret
	.size sub1, .-sub1
