# B store instructions at context field offsets

The listed u32 stores have immediate offsets 8 or 44, matching the public mark and tc_index field offsets. Register identities are retained in the instruction text and full checker logs. The target BTF layout is in layout.json.

## tail_nodeport_rev_dnat_ipv4 (post-1gxeTl)

2303:	63 14 08 00 00 00 00 00	*(u32 *)(r4 + 0x8) = r1

## tail_nodeport_nat_ingress_ipv4 (post-FfwBF0)

1967:	63 24 08 00 00 00 00 00	*(u32 *)(r4 + 0x8) = r2
3168:	63 21 2c 00 00 00 00 00	*(u32 *)(r1 + 0x2c) = r2
8544:	63 23 08 00 00 00 00 00	*(u32 *)(r3 + 0x8) = r2

## cil_from_host (post-Jl8bn3)

353:	63 68 2c 00 00 00 00 00	*(u32 *)(r8 + 0x2c) = r6
632:	63 68 2c 00 00 00 00 00	*(u32 *)(r8 + 0x2c) = r6
663:	63 68 08 00 00 00 00 00	*(u32 *)(r8 + 0x8) = r6

## cil_from_netdev (post-JtM20y)

256:	63 14 2c 00 00 00 00 00	*(u32 *)(r4 + 0x2c) = r1

## tail_handle_snat_fwd_ipv4 (post-L40QZp)

7110:	63 37 08 00 00 00 00 00	*(u32 *)(r7 + 0x8) = r3

## cil_to_container (post-PifVKb)

313:	63 68 2c 00 00 00 00 00	*(u32 *)(r8 + 0x2c) = r6
466:	63 68 2c 00 00 00 00 00	*(u32 *)(r8 + 0x2c) = r6
496:	63 12 08 00 00 00 00 00	*(u32 *)(r2 + 0x8) = r1

## tail_handle_ipv4_from_host (post-hpfhLs)

905:	63 12 08 00 00 00 00 00	*(u32 *)(r2 + 0x8) = r1

## tail_nodeport_nat_egress_ipv4 (post-jihsHD)

3825:	63 15 08 00 00 00 00 00	*(u32 *)(r5 + 0x8) = r1

## tail_handle_ipv4_from_netdev (post-nEBXFW)

1070:	63 23 2c 00 00 00 00 00	*(u32 *)(r3 + 0x2c) = r2

## cil_to_netdev (post-nYtus7)

8551:	63 12 08 00 00 00 00 00	*(u32 *)(r2 + 0x8) = r1

## cil_to_host (post-rG9eTP)

2261:	63 71 08 00 00 00 00 00	*(u32 *)(r1 + 0x8) = r7

## cil_to_host (post-trFLgJ)

2261:	63 71 08 00 00 00 00 00	*(u32 *)(r1 + 0x8) = r7
