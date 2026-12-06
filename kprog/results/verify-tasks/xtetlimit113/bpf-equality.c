typedef unsigned long long __u64; typedef unsigned char __u8;
static __attribute__((always_inline)) inline __u8 x86_sim_bpf_zero_flag(__u64 value)
{
    __u64 sign_bits = value | (0ULL - value);
    __asm__("%0 >>= 63\n\t%0 ^= 1" : "+r"(sign_bits));
    return sign_bits;
}
__u64 equality(__u64 a, __u64 b) { return x86_sim_bpf_zero_flag(a ^ b); }
