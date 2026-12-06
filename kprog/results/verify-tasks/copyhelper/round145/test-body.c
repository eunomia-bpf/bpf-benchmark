	do {
		__u64 lhs = X86_SIM_L_STACK_READ(-264, X86_WIDTH_8);
		__u64 rhs = x86_store_imm_value(137438953476ULL, X86_WIDTH_8);
		X86_SIM_L_SET_LOGIC_FLAGS(lhs & rhs, X86_WIDTH_8);
	} while (0);
