typedef unsigned char __u8; typedef unsigned int __u32; typedef unsigned long long __u64;
static __attribute__((always_inline)) inline __u8 x86_sim_bpf_zero_flag32(__u32 value)
{
    __u64 bits = value;
    __asm__("%0 -= 1\n\t%0 >>= 63" : "+r"(bits));
    return bits;
}
__u8 word_cmp(__u32 a,__u32 b) {return x86_sim_bpf_zero_flag32((__u32)((__u64)a-(__u64)b));}
