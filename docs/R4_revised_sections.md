# R4 revised wording (every figure below is computed in results/verification.md and results/tables.md)

## Research questions
Delete RQ5. Keep RQ1–RQ4. Student feasibility stays only in Section 10.3.

## Abstract: replace the experiment sentences with
In a pilot trace-driven simulation (5 workloads, 2 cache sizes, 10 traces each) a lightweight logistic-regression re-ranker improves on LRU by +0.11 to +1.16 percentage points (95% CI half-width at most 0.03). S3-FIFO, which uses no model, is 2.6 to 9.6 points better than the re-ranker, and LFU is within about 1.2 points of S3-FIFO on static workloads but loses 39 points to LRU in the post-shift half at a 5% cache after a hot-set shift. In five mid-run workload shifts a frozen offline model never fell more than 0.14 points below LRU; retraining did not reliably help, and prediction quality can invert (AUC 0.37 after a loop shift) while hit ratio is unaffected. A user-space microbenchmark measures 7.6 ns (integer) and 20.8 ns (float) per candidate with cache-resident metadata, but 73 to 129 ns (integer) and 171 ns (float) when metadata is cold, which exceeds the break-even budget in 5 of 10 workload/cache combinations at a 100 µs miss cost and in all 10 at 10 µs. Against S3-FIFO the break-even budget is negative in every case. Neither experiment is a kernel measurement.

## Sec. 1 and 3.2: MGLRU
Replace "default-class" with: "MGLRU is an alternative LRU implementation in mainline Linux that groups folios into generations, uses refault feedback (a PID-style controller) to choose between page types and tiers, and adds fast paths [13]. Whether it is active depends on build and runtime configuration, so every experiment records the active policy and compares against both the default active/inactive LRU and MGLRU." Cite cache_ext [11] for the observation that MGLRU can perform worse than the default LRU on some workloads.

## Sec. 5.4 and Table 4 row: LearnedCache
Cite arXiv:2605.26168 **v2** (30 Jul 2026; title "...Eviction Policies for the Linux Page Cache") and name v1 (25 May 2026) separately. Row content is in R4_evidence_update.md section 3 (filled from the v2 full text).

## Sec. 9 findings (replace F1–F6)
- **F1.** Over LRU the re-ranker gains +0.37 to +1.16 points at a 5% cache and +0.11 to +0.62 points at 10% (Table 8r). The gain is limited because candidates come only from the LRU tail.
- **F2.** S3-FIFO exceeds the re-ranker by 5.2 to 9.6 points at 5% and 2.6 to 8.0 points at 10%. LFU, added in R4, is also far above the re-ranker (5.8 to 10.8 points on the four static workloads) but is not robust to shifts (F7).
- **F3.** At 5% S3-FIFO is still 7.6 to 12.7 points below OPT across the five workloads, so predictor headroom remains even though this model does not capture it.
- **F4.** A model trained only on Zipf+scan is within 0.14 points of the per-workload models on every workload and cache size (the single model is slightly higher in some cases, for example Zipf and shift_hotset at 10%). Features are generic recency and frequency signals; this does not show transfer to real traces.
- **F5 (replaces R3 F5).** With a 0.15 margin the re-ranker overrides LRU in 70% to 99% of evictions and keeps 84% to 147% of the gain. R3's 45%–85% / 15%–45% was not reproduced; values above 100% occur on shift_hotset, where abstention improves on the unconstrained model.
- **F6 (corrected).** Raising K from 2 to 32 raises the gain from +0.08 to +2.39 points (Zipf+scan), +0.22 to +2.88 (DB-scan) and +0.23 to +2.66 (Zipf), while scored candidates per reference rise about 15×. Gain per scored candidate is flat for Zipf+scan (0.05 to 0.10) and peaks near K = 4 to 8 for DB-scan and Zipf, so returns diminish at high K. Do not describe the relation as proportional.
- **F7 (new, G1).** After a mid-run shift (Table G1b) the frozen advisor is between −0.14 and +1.11 points of LRU, the same range as the clairvoyant oracle-B model (−0.14 to +1.15) and the pooled model (−0.14 to +1.19). Window retraining was worse than the frozen model on shift_loop (+0.48 vs +1.11 at 5%). S3-FIFO exceeds the frozen advisor by 3.8 to 14.6 points at 5% and 0.8 to 15.3 at 10%. Reuse-prediction AUC fell to 0.37 (5%) and 0.55 (10%) after the loop shift, versus 0.82 and 0.76 for the model trained on that phase, with no loss in hit ratio. AUC is therefore not a proxy for benefit.

## Sec. 9.4 break-even (replace)
State the baseline explicitly. Against LRU, c* = dm·Cmiss/(m·K) at K = 8 and Cmiss = 100 µs is 51 to 248 ns per candidate (10 µs: 5.1 to 24.8 ns; Table BE). Against the best of S3-FIFO and LFU, dm is negative in all ten workload/cache cases, so no scoring cost is affordable. Treat Cmiss as a stall on the critical path and cinf as CPU time; overlap of I/O with other work is not modelled.

## Sec. 9.5 measured cost (replace)
K = 8, median of 7 runs, ns per candidate: hot integer 7.6, hot float 20.8; cold table (2 GB, larger than the 260 MiB L3) integer 73.3, with prefetch 44.2, float 171.0; pointer-chased (linked-list) integer 128.6, float 162–183. At 100 µs the cold pointer-chased integer scorer is above budget in 5 of 10 cases (all at 10 µs). R3's 3 ns/16 ns were not reproduced on this machine. Conclusion: memory locality, not arithmetic, decides viability; list-based candidate walks in the kernel behave like the pointer-chased case.

## Gap table row G1 (replace)
G1 (re-scoped, provisional): No published evaluation runs a frozen, offline-trained learned eviction policy inside the Linux page cache across a mid-run phase change or co-located tenants with MGLRU as baseline. Evidence: LearnedCache v2 trains and tests per workload and lists continuous-workload generalisation as its main open question [12]; cache_ext reports that no single policy wins and evaluates per-workload policies [11]; PageFlex tests a phase change with a heuristic switch, not a learned model; user-space learned caches do address drift (S4-FIFO, SCION, LHR) so the gap is specific to the page cache. Type: gap in the literature, supported by a logged but non-exhaustive search (S1–S5). Confidence: moderate. Simulation evidence (F7) shows a bounded LRU-tail advisor is robust in a safety sense, so the open question is the kernel cost and benefit, not catastrophic degradation.

## Conclusion (replace the break-even sentence)
"A lightweight re-ranker gains at most about 1.2 points over LRU in simulation and trails S3-FIFO by up to 9.6 points; frozen models were not harmed by workload shifts in this bounded design, but also gained nothing from retraining. Scoring is cheap only on cache-resident metadata; with cold or pointer-chased metadata the measured cost reaches the break-even budget, and against S3-FIFO no budget exists."

## R3 claims withdrawn or changed
| R3 claim | R4 status |
|---|---|
| S3-FIFO 6 to 10 points above the re-ranker | 2.6 to 9.6 points |
| Re-ranker gain 0.2 to 1.1 points | +0.11 to +1.16 |
| Abstention keeps 45–85% (5%) and 15–45% (10%) of gain | Not reproduced; 84%–147% |
| Gain scales "in proportion" to compute | Withdrawn; diminishing returns at high K |
| Integer 3 ns, float 16 ns | 7.6 ns, 20.8 ns hot (different machine); 73–171 ns cold |
| Integer scorer passes at Cmiss = 10 µs | Fails with cold metadata in all 10 cases |
| AUC 0.70–0.95 | 0.61–0.96 (0.37 after the loop shift) |
| Break-even only vs LRU | Added vs S3-FIFO/LFU: negative |
| MGLRU "default-class" | Removed |
