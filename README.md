# Learning-based cache replacement: from hardware caches to the Linux page cache

Operating Systems literature review (Project 7), **Revision 4**, by Sanjit C (PES1UG24AM448) and Samvith Vaddiparthi (PES1UG24AM468).
A critical narrative review plus three user-space studies: a trace-driven simulation, a frozen-model workload-shift test, and a scoring-cost microbenchmark.

> **Scope warning.** Everything measured here is synthetic and user-space. **No Linux kernel experiment was run**, and no number in this repository should be quoted as kernel performance.

## Contents
| Path | What it is |
|---|---|
| `paper/Learning_Based_Cache_Replacement_R4.pdf` | The revised manuscript (15 pages) |
| `code/sim.c` | Page-cache simulator: FIFO, LRU, CLOCK, S3-FIFO, LFU, Bélády OPT, learned LRU-tail re-ranker |
| `code/gen.py` | Synthetic trace generators and the five shift scenarios |
| `code/run.py` | Trains logistic-regression advisors, runs all experiments (2,250 runs), writes `results/raw_runs.csv` |
| `code/analyze.py` | Recomputes every table (paired differences vs LRU, 95% t-intervals, 9 d.f.) |
| `code/bench.c` | Scoring-cost microbenchmark: float vs integer, hot vs cold metadata, pointer-chased candidates, prefetch |
| `code/verify.py` | Recomputes every figure quoted in the text; checks measured cost against the break-even threshold |
| `code/figs.py`, `code/fig1_timeline.py`, `code/build_pdf.py` | Figures and PDF build (every table in the PDF is generated from `results/`) |
| `code/results/` | Raw runs, tables, verification output, benchmark data, trained model weights, AUC data |
| `docs/R4_search_log.csv` | Logged searches S1–S5 with include/exclude decisions |
| `docs/R4_evidence_update.md` | Evidence corrections: MGLRU wording, LearnedCache v1 vs v2, re-scoped Gap G1 |
| `docs/R4_revised_sections.md` | Replacement wording and a table of claims withdrawn or changed from Revision 3 |

## Reproduce
```bash
cd code
pip install -r requirements.txt
make sim run analyze verify      # about 1 minute on one core
make benchrun                    # microbenchmark: a few minutes, about 2.2 GB RAM
make figs pdf                    # rebuilds figures and the PDF from results/
```
`make quick` runs 3 traces per scenario for a smoke test (it overwrites `results/raw_runs.csv`; re-run `make run` afterwards).
Test seeds are 0–9, training seeds 1001–1003. Models are trained once, so intervals capture trace variation only.

## Headline results (all user-space)
- Learned re-ranker over LRU: **+0.11 to +1.16 points** (95% CI half-width at most 0.03).
- S3-FIFO exceeds the re-ranker by **2.6 to 9.6 points**; LFU is also strong on static workloads but collapses after a hot-set shift.
- Across five mid-run shifts a frozen model stayed within **−0.14 to +1.11 points** of LRU; retraining did not reliably help; AUC can invert (0.37) without changing hit ratio.
- Measured scoring cost (K = 8): 7.6 ns integer / 20.8 ns float with hot metadata; 73–129 ns integer and 171 ns float with cold metadata on the build VM.
- Against the best simple baseline the break-even budget is negative in all 10 workload/cache cases.

## Known limits
1. The simulator was **rebuilt** from the Revision 3 description. FIFO/LRU/CLOCK/OPT match it within 0.3 points; S3-FIFO is 1–2 points lower and the phase-shift workload differs (hot-set sizes were unspecified).
2. Gap G1 (frozen offline model across phases inside the Linux page cache) is supported by a logged but non-exhaustive search and by simulation, **not** by a kernel measurement. The kernel protocol is in the paper (Tables 14–15) and is still to be run on a cache_ext build.
3. Only the LearnedCache row of the comparative matrix was re-read from full text in Revision 4; other rows are carried over (see Section 11 of the paper).
4. Microbenchmark numbers are from one shared 1-vCPU VM (Xeon 2.3 GHz); absolute values are machine-specific and exclude eBPF overhead.
5. The search log records what was actually run; it is not a database export.

## License
No license has been chosen yet. Add one (for example MIT for code and CC BY 4.0 for the paper) before making the repository public if you want others to reuse it.
