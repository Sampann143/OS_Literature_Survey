# R4 Evidence Update (18 Nov 2026)

Status: working note for the revision. Everything below comes from the logged searches in `R4_search_log.csv` (S1–S5). Items I could not verify are marked.

## 1. RQ5
Drop RQ5. Move student feasibility to Section 10.3 only. Renumber nothing else: RQ4 stays the last RQ.

## 2. MGLRU wording (verified against docs.kernel.org/mm/multigen_lru.html, S5)
- The kernel page describes MGLRU as "an alternative LRU implementation". It does not say it is the default.
- The cache_ext paper (arXiv:2502.02750) states MGLRU had not been enabled by default in upstream Linux (S4).
- Remove "default-class" from Sec. 1 and Sec. 3.2.
- Replacement text: "MGLRU is an alternative LRU implementation in mainline Linux that tracks recency in generations and uses refault feedback (a PID-style controller) to choose between anonymous and file pages and between tiers [13]. Whether it is active depends on the kernel build and runtime configuration, so every experiment must record the active reclaim policy (for example the lru_gen switch under /sys/kernel/mm/lru_gen/) and compare against both the default active/inactive LRU and MGLRU."
- Note: I verified the page content, not the Kconfig default. The authors should check `CONFIG_LRU_GEN_ENABLED` in the kernel they build.
- Evidence worth adding: cache_ext reports MGLRU sometimes does worse than the default LRU (S4, arXiv text).

## 3. LearnedCache is now v2 (verified by full-text read, S2)
- v2 dated 30 Jul 2026. Title now "...Eviction Policies for the Linux Page Cache" (plural). Reference [12] must cite v2 and name v1 separately.
- v1 abstract: AUC near 80%, up to 10% insertion-rate gain over FIFO, 50 paired trials, FIFO baseline.
- v2 abstract: two policies (ml_protect, ml_rank), throughput up to 44% versus kernel LRU and MGLRU. The v2 text I read does not contain the AUC or 50-trial figures.
- A secondary review (Pith) says v1 had no kernel LRU/MGLRU comparison. This is secondary and unverified; do not cite it, but check the v1 PDF yourselves.

Matrix row filled from the v2 full text (not abstract):

| Field | Content (as reported) |
|---|---|
| Problem | Learned eviction inside the Linux page cache |
| Method | One perceptron per workload; 9 features (page/inode access deltas, distance, file size, two EMAs, time-to-eviction); quantile bins (max 10) one-hot; integer weights in eBPF maps; two FIFO-based policies: ml_protect (score tail folio, rotate or evict) and ml_rank (oversample n× and evict lowest) |
| Setup | cache_ext on LevelDB; YCSB A–F (uniform excluded); 100 GiB DB, 10 GiB cgroup; Twitter cluster traces, cgroup 10% of DB; one model per workload |
| Baselines | Linux LRU, MGLRU, cache_ext FIFO, MRU, LHD, LFU, S3-FIFO |
| Findings | ml_rank (oversample 30) beats both kernel policies, up to 40% on YCSB E over MGLRU; LFU and LHD tie or edge ml_rank on B, C, E; ml_rank about 13% above the best heuristic on A and F; learned policies struggle on D; MGLRU beats ml_protect on Twitter clusters 17 and 24, ml_protect wins on 18, 34, 52 |
| Limitations | ml_rank "wholly infeasible" under Twitter-trace pressure (overhead); per-workload models; ml_protect slightly below kernel heuristics on YCSB |
| Open issue (authors) | Whether a model trained on part of a workload holds up over a continuous workload |

## 4. Gap G1: what the evidence shows (and does not)
Original G1: "No page-cache study tests a frozen offline model across a phase change or co-located tenants."

What I can support:
- LearnedCache v2 trains and tests per workload (Sec. 4.1, 4.2) and lists continuous-workload generalisation as its most important open question (Sec. 5). This is first-hand evidence from the primary source that the question is open in kernel page-cache learning, as of 30 Jul 2026.
- PageFlex (USENIX ATC'25, S4) tests a phase change (random to sequential) in a kernel eBPF setting, but by switching a heuristic (LRU to MRU), not by a frozen learned model. Authors and details beyond the PDF snippet are not verified.

What weakens the original wording:
- User-space work already studies robustness and drift: S4-FIFO pre-trains one model on 4,140 production traces and reports worst-trace robustness (OSDI'26, S3); SCION selects policies with a reject-option fallback under drift and multi-tenancy (arXiv:2605.01055); LHR and HR-Cache use window-based retraining. None is a Linux page-cache study, but G1 cannot claim the question is unexplored in caching in general.

Re-scoped G1 (provisional, moderate confidence):
> No published evaluation runs a frozen, offline-trained learned eviction policy inside the Linux page cache (cache_ext/eBPF) across a mid-run workload phase change or co-located tenants, with MGLRU as a baseline.

This cannot be "proved" by search alone: absence in a logged but non-exhaustive search is evidence, not proof. To strengthen it: (a) complete the database searches (see log limits); (b) run the experiment below.

## 5. New competing or related work to add (verify before citing)
| Item | Status | Use |
|---|---|---|
| arXiv:2512.22995, survey of buffer/page management incl. ML and eBPF, 2020–2025 literature | Located, content read only in snippets; title, authors, venue not verified | Closest survey. Must be added to Sec. 1.3 and the novelty claim re-argued |
| S4-FIFO, arXiv:2608.27975 / OSDI'26 | Located; details from abstract only | Learned-heuristic robustness baseline (user-space) |
| SCION, arXiv:2605.01055 | Located; preprint | Abstention/fallback and drift (user-space) |
| LHR, HR-Cache | Located; venue/year not verified | Retraining/adaptation in CDN caches |
| PageFlex, USENIX ATC'25 | Located; authors not verified | eBPF paging policy, phase-change test |
| LKML reclaim_ext thread, 27 Mar 2026 (T. Zussman) | Located (mail archive); primary | Evidence that unified extensible reclaim is under upstream discussion; cache_ext authors report MRU halves runtime on a file-search workload versus MGLRU |
| 3L-Cache | Name only, from a reference list | Lead only; not verified |

## 6. Experiment needed for G1 (not yet run)
Design (user-space simulation now; kernel on a machine with cache_ext):
1. Train a model on phase A only; freeze weights.
2. Run phase A→B (disjoint hot set; changed scan ratio) and a two-tenant mix.
3. Compare frozen model, frozen model with abstention, retrain-on-window, LRU, S3-FIFO, LFU; report paired CIs.
4. Kernel version (cache_ext): same protocol with LevelDB/YCSB phase switch (e.g. read-heavy A→scan-heavy E mid-run), MGLRU and default LRU as baselines; record `lru_gen` state, kernel config, cache_ext revision.
I cannot produce kernel numbers in this environment.

## 7. Not done yet in this pass
- Rebuild of sim.py/run.py/figs.py/bench.c and recomputation of all tables (original files were not supplied).
- Filling the other matrix rows from full texts (open-access ones can be read next; IEEE/ACM paywalled ones need the authors' access).
- README and packaged supplementary files.
- Full re-run of the Table 1 queries in ACM DL, IEEE Xplore, Scholar.
- Break-even re-derivation against S3-FIFO and MGLRU.
