#define uint64_t unsigned long long
#define uint8_t unsigned char
#define UINT64_C(X) X##ULL

static inline uint8_t zero(uint64_t v) {
 uint64_t bits=v | (UINT64_C(0)-v);
 __asm__("" : "+r"(bits));
 return (bits >> 63) ^ 1;
}
unsigned long long condition(unsigned long long a,unsigned long long b) { return zero(a^b); }
