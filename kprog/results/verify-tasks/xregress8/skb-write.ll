target triple = "bpf"
declare ptr @bpf_cast_to_kern_ctx(ptr) section ".ksyms"
define i64 @entry(ptr %ctx) section "classifier" {
 %skb = call ptr @bpf_cast_to_kern_ctx(ptr %ctx)
 %lp = getelementptr i8, ptr %skb, i64 112
 %len = load i32, ptr %lp
 %dp = getelementptr i8, ptr %skb, i64 116
 %nonlinear = load i32, ptr %dp
 %span = sub i32 %len, %nonlinear
 %mask = call i64 asm sideeffect "$0 &= $2", "=r,0,i"(i64 14, i64 255)
 store i32 0, ptr %lp
 %threshold = trunc i64 %mask to i32
 %cmp = icmp ult i32 %span, %threshold
 %result = zext i1 %cmp to i64
 ret i64 %result
}
