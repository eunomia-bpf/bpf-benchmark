target datalayout = "e-p:64:64-i64:64-n8:16:32:64"
define internal i64 @fixture.native_region(ptr %record) noinline {
 %p = getelementptr {ptr,i64,ptr,i64}, ptr %record, i64 0, i32 0
 %a = load ptr, ptr %p
 %q = getelementptr {ptr,i64,ptr,i64}, ptr %record, i64 0, i32 1
 %b = load i64, ptr %q
 %r = getelementptr {ptr,i64,ptr,i64}, ptr %record, i64 0, i32 2
 %c = load ptr, ptr %r
 %s = getelementptr {ptr,i64,ptr,i64}, ptr %record, i64 0, i32 3
 %d = load i64, ptr %s
 %n = load volatile i64, ptr %a
 %v = xor i64 %n, %b
 store volatile i64 %d, ptr %c
 ret i64 %v
}
define i64 @f(i64 %x) {
 %record = alloca {ptr,i64,ptr,i64}, align 8
 %a = alloca i64, align 8
 %c = alloca i64, align 8
 store i64 %x, ptr %a
 store i64 0, ptr %c
 %p = getelementptr {ptr,i64,ptr,i64}, ptr %record, i64 0, i32 0
 store ptr %a, ptr %p
 %q = getelementptr {ptr,i64,ptr,i64}, ptr %record, i64 0, i32 1
 store i64 32768, ptr %q
 %r = getelementptr {ptr,i64,ptr,i64}, ptr %record, i64 0, i32 2
 store ptr %c, ptr %r
 %s = getelementptr {ptr,i64,ptr,i64}, ptr %record, i64 0, i32 3
 store i64 %x, ptr %s
 
 %v = call i64 @fixture.native_region(ptr %record)
 %n = load i64, ptr %c
 %sum = add i64 %v, %n
 ret i64 %sum
}
