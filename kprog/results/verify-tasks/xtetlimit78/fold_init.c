typedef unsigned long long __u64; typedef unsigned int __u32; typedef unsigned char __u8;
static __attribute__((always_inline)) inline __u8 x86_sim_bpf_zero_flag32(__u32 value)
{
    __u64 bits = value;
    __asm__("%0 -= 1\n\t%0 >>= 63" : "+r"(bits));
    return bits;
}
unsigned check(__u32 input) { return (unsigned)x86_sim_bpf_zero_flag32(input ^ 6U) << 1; }
