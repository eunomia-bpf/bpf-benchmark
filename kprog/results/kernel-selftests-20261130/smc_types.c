/* Compile-only kernel-source types; this object is never linked or loaded. */
#include <linux/module.h>
#include <net/smc.h>
#include <net/net_namespace.h>
struct net kprog_test_net_header;
struct smc_hs_ctrl kprog_test_smc_header;
MODULE_LICENSE("GPL");
