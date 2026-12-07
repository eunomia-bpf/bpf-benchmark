typedef unsigned long long u64;
extern void read_value(void *, unsigned long);
u64 two_reads(void) { u64 total; {u64 a; read_value(&a, sizeof(a)); total=a;} {u64 b; read_value(&b,sizeof(b)); total+=b;} return total; }
