struct smc_hs_ctrl {
	struct list_head list;
	struct module *owner;
	char name[16];
	int flags;
	int (*syn_option)(struct tcp_sock *);
	int (*synack_option)(const struct tcp_sock *, struct inet_request_sock *);
};

struct netns_smc {
	struct smc_stats *smc_stats;
	struct mutex mutex_fback_rsn;
	struct smc_stats_rsn *fback_rsn;
	bool limit_smc_hs;
	struct ctl_table_header *smc_hdr;
	struct smc_hs_ctrl *hs_ctrl;
	unsigned int sysctl_autocorking_size;
	unsigned int sysctl_smcr_buf_type;
	int sysctl_smcr_testlink_time;
	int sysctl_wmem;
	int sysctl_rmem;
	int sysctl_max_links_per_lgr;
	int sysctl_max_conns_per_lgr;
	unsigned int sysctl_smcr_max_send_wr;
	unsigned int sysctl_smcr_max_recv_wr;
};
