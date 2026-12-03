[5%] LR(wl)-LRU range +0.37..+1.16 pp | S3-FIFO-LR range +5.21..+9.56 pp | S3-FIFO-LRU +5.59..+10.14
[5%] CI half-widths max (LR-LRU) = 0.03 pp
[5%] S3-FIFO - LFU on static workloads: +0.80, -1.24, +0.63, +0.98
[5%] OPT - S3-FIFO: zipf:10.6, zipf_scan:7.6, db_scan:12.7, shift_hotset:9.0, two_tenant:10.8
[10%] LR(wl)-LRU range +0.11..+0.62 pp | S3-FIFO-LR range +2.62..+8.04 pp | S3-FIFO-LRU +2.72..+8.65
[10%] CI half-widths max (LR-LRU) = 0.03 pp
[10%] S3-FIFO - LFU on static workloads: +0.56, +0.95, +0.50, +0.95
[10%] OPT - S3-FIFO: zipf:10.9, zipf_scan:7.3, db_scan:15.7, shift_hotset:8.6, two_tenant:11.9

G1 (second half, after shift), worst/best paired diff vs LRU, pp:
  lrr_frozen       worst -0.14 (shift_hotset,5%), best +1.11 (shift_loop,5%)
  lrr_frozen_abst  worst -0.01 (shift_pattern,10%), best +1.12 (shift_tenant,5%)
  lrr_window       worst -0.01 (shift_hotset,10%), best +1.10 (shift_tenant,5%)
  lrr_oracleB      worst -0.14 (shift_hotset,5%), best +1.15 (shift_tenant,5%)
  lrr_pooled       worst -0.14 (shift_hotset,5%), best +1.19 (shift_tenant,5%)
  s3fifo           worst +0.74 (shift_hotset,10%), best +15.86 (shift_loop,10%)
  lfu              worst -39.08 (shift_hotset,5%), best +10.44 (shift_tenant,5%)

S3-FIFO minus frozen LR after shift, pp range: 5%: 3.8..14.6, 10%: 0.8..15.3
Frozen LR vs oracle-B retrain, after shift, pp (positive = frozen better): shift_hotset/5%:+0.00, shift_hotset/10%:-0.03, shift_pattern/5%:-0.03, shift_pattern/10%:-0.10, shift_tenant/5%:-0.06, shift_tenant/10%:-0.10, shift_loop/5%:+0.47, shift_loop/10%:+0.15, shift_reverse/5%:+0.04, shift_reverse/10%:-0.04

Abstention: override rate range / retained gain range (std workloads)
  5%: override 70..99% ; retained gain 92..141%
  10%: override 70..99% ; retained gain 84..147%

AUC (frozen A) range over all rows 0.367..0.956; excluding shift_loop second half 0.607..0.956
  scenario cache   half  auc_frozenA  auc_oracleB  auc_single
shift_loop    5% second        0.367        0.815       0.364
shift_loop   10% second        0.546        0.756       0.347

Measured per-candidate cost, K=8 (ns, median of 7 runs): hot integer 7.6, hot float 20.8, cold-indexed integer 73.3, cold-indexed integer+prefetch 44.2, cold-chain integer 128.6, cold float 171.0

| Workload / cache | c* @100us (vs LRU) | pass hot-int | pass hot-float | pass cold-chain-int | c* @10us | pass hot-int | pass cold-chain-int | c* vs best simple baseline |
|---|---|---|---|---|---|---|---|---|
| zipf / 5% | 246 ns | yes | yes | yes | 24.6 ns | yes | NO | none (dm<0) |
| zipf_scan / 5% | 92 ns | yes | yes | NO | 9.2 ns | yes | NO | none (dm<0) |
| db_scan / 5% | 190 ns | yes | yes | yes | 19.0 ns | yes | NO | none (dm<0) |
| shift_hotset / 5% | 132 ns | yes | yes | yes | 13.2 ns | yes | NO | none (dm<0) |
| two_tenant / 5% | 248 ns | yes | yes | yes | 24.8 ns | yes | NO | none (dm<0) |
| zipf / 10% | 117 ns | yes | yes | NO | 11.7 ns | yes | NO | none (dm<0) |
| zipf_scan / 10% | 105 ns | yes | yes | NO | 10.5 ns | yes | NO | none (dm<0) |
| db_scan / 10% | 122 ns | yes | yes | NO | 12.2 ns | yes | NO | none (dm<0) |
| shift_hotset / 10% | 51 ns | yes | yes | NO | 5.1 ns | NO | NO | none (dm<0) |
| two_tenant / 10% | 142 ns | yes | yes | yes | 14.2 ns | yes | NO | none (dm<0) |