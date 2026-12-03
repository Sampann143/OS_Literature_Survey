## Table 7r. Mean hit ratio, cache = 5% of footprint (10 traces per workload)
| Workload | FIFO | LRU | CLOCK | S3-FIFO | LFU | LR (wl) | LR (single) | OPT |
|---|---|---|---|---|---|---|---|---|
| zipf | 0.410 | 0.455 | 0.467 | 0.548 | 0.540 | 0.465 | 0.466 | 0.654 |
| zipf_scan | 0.200 | 0.200 | 0.214 | 0.301 | 0.314 | 0.206 | 0.206 | 0.377 |
| db_scan | 0.255 | 0.283 | 0.293 | 0.370 | 0.363 | 0.293 | 0.293 | 0.497 |
| shift_hotset | 0.599 | 0.643 | 0.653 | 0.699 | 0.483 | 0.646 | 0.647 | 0.788 |
| two_tenant | 0.364 | 0.405 | 0.418 | 0.501 | 0.491 | 0.417 | 0.417 | 0.609 |

## Table 7r-10. Mean hit ratio, cache = 10%
| Workload | FIFO | LRU | CLOCK | S3-FIFO | LFU | LR (wl) | LR (single) | OPT |
|---|---|---|---|---|---|---|---|---|
| zipf | 0.509 | 0.554 | 0.566 | 0.626 | 0.621 | 0.559 | 0.560 | 0.736 |
| zipf_scan | 0.240 | 0.266 | 0.273 | 0.352 | 0.343 | 0.272 | 0.271 | 0.426 |
| db_scan | 0.333 | 0.364 | 0.373 | 0.432 | 0.427 | 0.370 | 0.369 | 0.589 |
| shift_hotset | 0.699 | 0.738 | 0.745 | 0.765 | 0.600 | 0.739 | 0.740 | 0.851 |
| two_tenant | 0.454 | 0.496 | 0.508 | 0.571 | 0.561 | 0.502 | 0.502 | 0.690 |

## Table 8r. Paired hit-ratio differences, percentage points (mean ± 95% CI over 10 traces)
| Workload / cache | LR(wl)-LRU | LR(single)-LRU | LR(single+abst)-LRU | S3-FIFO - LR(wl) | LFU - LR(wl) | S3-FIFO - LRU |
|---|---|---|---|---|---|---|
| zipf / 5% | +1.05 ± 0.03 | +1.12 ± 0.03 | +0.98 ± 0.02 | +8.28 ± 0.10 | +7.48 ± 0.16 | +9.34 ± 0.10 |
| zipf_scan / 5% | +0.58 ± 0.00 | +0.58 ± 0.00 | +0.57 ± 0.00 | +9.56 ± 0.07 | +10.80 ± 0.11 | +10.14 ± 0.07 |
| db_scan / 5% | +1.07 ± 0.02 | +1.07 ± 0.02 | +0.98 ± 0.02 | +7.64 ± 0.20 | +7.01 ± 0.47 | +8.71 ± 0.19 |
| shift_hotset / 5% | +0.37 ± 0.01 | +0.43 ± 0.02 | +0.42 ± 0.02 | +5.21 ± 0.07 | -16.35 ± 0.79 | +5.59 ± 0.07 |
| two_tenant / 5% | +1.16 ± 0.02 | +1.16 ± 0.02 | +1.03 ± 0.02 | +8.43 ± 0.08 | +7.44 ± 0.10 | +9.58 ± 0.09 |
| zipf / 10% | +0.41 ± 0.03 | +0.55 ± 0.02 | +0.43 ± 0.02 | +6.77 ± 0.10 | +6.20 ± 0.17 | +7.18 ± 0.09 |
| zipf_scan / 10% | +0.61 ± 0.02 | +0.57 ± 0.02 | +0.48 ± 0.02 | +8.04 ± 0.05 | +7.09 ± 0.08 | +8.65 ± 0.05 |
| db_scan / 10% | +0.62 ± 0.01 | +0.59 ± 0.01 | +0.49 ± 0.02 | +6.25 ± 0.31 | +5.75 ± 0.54 | +6.86 ± 0.31 |
| shift_hotset / 10% | +0.11 ± 0.02 | +0.25 ± 0.02 | +0.13 ± 0.02 | +2.62 ± 0.05 | -13.90 ± 0.38 | +2.72 ± 0.06 |
| two_tenant / 10% | +0.56 ± 0.03 | +0.59 ± 0.01 | +0.47 ± 0.02 | +6.87 ± 0.09 | +5.92 ± 0.12 | +7.43 ± 0.09 |

## Table G1. Frozen offline model across a mid-run shift (second half = after shift). Hit ratio in the second half, mean over 10 traces

### cache 5%
| Scenario | LRU | S3-FIFO | LFU | LR frozen(A) | LR frozen+abst | LR window-retrain | LR oracle-B | LR pooled | OPT |
|---|---|---|---|---|---|---|---|---|---|
| shift_hotset | 0.751 | 0.788 | 0.360 | 0.750 | 0.752 | 0.752 | 0.750 | 0.750 | 0.854 |
| shift_pattern | 0.199 | 0.298 | 0.155 | 0.205 | 0.205 | 0.205 | 0.205 | 0.205 | 0.380 |
| shift_tenant | 0.407 | 0.508 | 0.511 | 0.418 | 0.418 | 0.418 | 0.418 | 0.419 | 0.614 |
| shift_loop | 0.327 | 0.484 | 0.419 | 0.338 | 0.338 | 0.331 | 0.333 | 0.326 | 0.644 |
| shift_reverse | 0.454 | 0.534 | 0.295 | 0.457 | 0.460 | 0.457 | 0.457 | 0.459 | 0.657 |

### cache 10%
| Scenario | LRU | S3-FIFO | LFU | LR frozen(A) | LR frozen+abst | LR window-retrain | LR oracle-B | LR pooled | OPT |
|---|---|---|---|---|---|---|---|---|---|
| shift_hotset | 0.825 | 0.832 | 0.502 | 0.824 | 0.825 | 0.824 | 0.824 | 0.824 | 0.896 |
| shift_pattern | 0.266 | 0.351 | 0.228 | 0.265 | 0.266 | 0.267 | 0.266 | 0.266 | 0.430 |
| shift_tenant | 0.500 | 0.583 | 0.598 | 0.505 | 0.505 | 0.506 | 0.506 | 0.507 | 0.699 |
| shift_loop | 0.376 | 0.534 | 0.477 | 0.381 | 0.382 | 0.377 | 0.380 | 0.376 | 0.688 |
| shift_reverse | 0.553 | 0.609 | 0.527 | 0.553 | 0.553 | 0.554 | 0.553 | 0.553 | 0.741 |

## Table G1b. Paired difference vs LRU in the second half, pp (mean ± 95% CI)

### cache 5%
| Scenario | frozen(A) | frozen+abst | window-retrain | oracle-B | pooled | S3-FIFO | LFU |
|---|---|---|---|---|---|---|---|
| shift_hotset | -0.14 ± 0.01 | +0.13 ± 0.03 | +0.11 ± 0.20 | -0.14 ± 0.01 | -0.14 ± 0.01 | +3.65 ± 0.08 | -39.08 ± 1.59 |
| shift_pattern | +0.53 ± 0.01 | +0.57 ± 0.00 | +0.53 ± 0.01 | +0.56 ± 0.00 | +0.56 ± 0.00 | +9.88 ± 0.09 | -4.47 ± 0.91 |
| shift_tenant | +1.09 ± 0.02 | +1.12 ± 0.02 | +1.10 ± 0.06 | +1.15 ± 0.03 | +1.19 ± 0.03 | +10.14 ± 0.10 | +10.44 ± 0.20 |
| shift_loop | +1.11 ± 0.02 | +1.11 ± 0.03 | +0.48 ± 0.16 | +0.64 ± 0.02 | -0.03 ± 0.01 | +15.70 ± 0.19 | +9.26 ± 0.17 |
| shift_reverse | +0.32 ± 0.03 | +0.58 ± 0.03 | +0.29 ± 0.20 | +0.28 ± 0.04 | +0.55 ± 0.03 | +8.04 ± 0.15 | -15.88 ± 0.62 |

### cache 10%
| Scenario | frozen(A) | frozen+abst | window-retrain | oracle-B | pooled | S3-FIFO | LFU |
|---|---|---|---|---|---|---|---|
| shift_hotset | -0.08 ± 0.01 | +0.01 ± 0.01 | -0.01 ± 0.08 | -0.05 ± 0.01 | -0.08 ± 0.01 | +0.74 ± 0.05 | -32.23 ± 0.79 |
| shift_pattern | -0.02 ± 0.01 | -0.01 ± 0.02 | +0.11 ± 0.09 | +0.08 ± 0.03 | +0.06 ± 0.03 | +8.54 ± 0.10 | -3.79 ± 0.57 |
| shift_tenant | +0.50 ± 0.03 | +0.48 ± 0.03 | +0.53 ± 0.06 | +0.60 ± 0.01 | +0.65 ± 0.02 | +8.27 ± 0.11 | +9.72 ± 0.14 |
| shift_loop | +0.55 ± 0.03 | +0.60 ± 0.03 | +0.08 ± 0.03 | +0.40 ± 0.03 | +0.04 ± 0.01 | +15.86 ± 0.15 | +10.13 ± 0.16 |
| shift_reverse | -0.02 ± 0.02 | +0.04 ± 0.02 | +0.10 ± 0.12 | +0.02 ± 0.02 | +0.00 ± 0.02 | +5.62 ± 0.08 | -2.64 ± 0.19 |

## Table G1c. Same, first half (before the shift), frozen(A) vs LRU, pp
| Scenario | 5% | 10% |
|---|---|---|
| shift_hotset | +0.89 ± 0.03 | +0.29 ± 0.04 |
| shift_pattern | +0.98 ± 0.04 | +0.32 ± 0.03 |
| shift_tenant | +0.68 ± 0.05 | +0.17 ± 0.03 |
| shift_loop | +0.98 ± 0.04 | +0.32 ± 0.03 |
| shift_reverse | +0.57 ± 0.00 | +0.57 ± 0.02 |

## Table AUC. Reuse-prediction AUC on LRU-tail candidates (trace seed 0)
| Scenario | cache | half | frozen(A) | oracle-B | single |
|---|---|---|---|---|---|
| shift_hotset | 5% | first | 0.748 | 0.749 | 0.749 |
| shift_hotset | 5% | second | 0.764 | 0.761 | 0.754 |
| shift_pattern | 5% | first | 0.788 | 0.787 | 0.789 |
| shift_pattern | 5% | second | 0.938 | 0.940 | 0.940 |
| shift_tenant | 5% | first | 0.684 | 0.684 | 0.685 |
| shift_tenant | 5% | second | 0.833 | 0.836 | 0.836 |
| shift_loop | 5% | first | 0.790 | 0.764 | 0.791 |
| shift_loop | 5% | second | 0.367 | 0.815 | 0.364 |
| shift_reverse | 5% | first | 0.946 | 0.946 | 0.947 |
| shift_reverse | 5% | second | 0.782 | 0.783 | 0.783 |
| shift_hotset | 10% | first | 0.684 | 0.619 | 0.687 |
| shift_hotset | 10% | second | 0.704 | 0.674 | 0.602 |
| shift_pattern | 10% | first | 0.725 | 0.730 | 0.728 |
| shift_pattern | 10% | second | 0.797 | 0.914 | 0.915 |
| shift_tenant | 10% | first | 0.607 | 0.607 | 0.607 |
| shift_tenant | 10% | second | 0.772 | 0.783 | 0.784 |
| shift_loop | 10% | first | 0.727 | 0.709 | 0.731 |
| shift_loop | 10% | second | 0.546 | 0.756 | 0.347 |
| shift_reverse | 10% | first | 0.925 | 0.924 | 0.924 |
| shift_reverse | 10% | second | 0.720 | 0.722 | 0.719 |

## Table K. Gain over LRU (pp, whole trace) versus K, 5% cache; scored candidates per reference = evictions*K/n
| Workload | K | gain vs LRU, pp | scored per reference | gain per scored cand/ref |
|---|---|---|---|---|
| zipf_scan | 2 | +0.08 ± 0.00 | 1.59 | 0.05 |
| zipf_scan | 4 | +0.25 ± 0.00 | 3.17 | 0.08 |
| zipf_scan | 8 | +0.58 ± 0.00 | 6.31 | 0.09 |
| zipf_scan | 16 | +1.23 ± 0.01 | 12.53 | 0.10 |
| zipf_scan | 32 | +2.39 ± 0.02 | 24.68 | 0.10 |
| db_scan | 2 | +0.22 ± 0.01 | 1.42 | 0.16 |
| db_scan | 4 | +0.56 ± 0.02 | 2.83 | 0.20 |
| db_scan | 8 | +1.07 ± 0.02 | 5.61 | 0.19 |
| db_scan | 16 | +1.81 ± 0.02 | 11.11 | 0.16 |
| db_scan | 32 | +2.88 ± 0.04 | 21.88 | 0.13 |
| zipf | 2 | +0.23 ± 0.01 | 1.08 | 0.21 |
| zipf | 4 | +0.56 ± 0.01 | 2.14 | 0.26 |
| zipf | 8 | +1.05 ± 0.03 | 4.24 | 0.25 |
| zipf | 16 | +1.75 ± 0.07 | 8.37 | 0.21 |
| zipf | 32 | +2.66 ± 0.06 | 16.44 | 0.16 |

## Table F5. Abstention (margin 0.15): override rate and retained gain (frozen model vs frozen+abst), whole trace
| Workload / cache | override rate | gain retained |
|---|---|---|
| zipf / 5% | 98% | 98% |
| zipf_scan / 5% | 70% | 97% |
| db_scan / 5% | 97% | 92% |
| shift_hotset / 5% | 99% | 141% |
| two_tenant / 5% | 97% | 92% |
| zipf / 10% | 99% | 115% |
| zipf_scan / 10% | 99% | 94% |
| db_scan / 10% | 96% | 84% |
| shift_hotset / 10% | 70% | 147% |
| two_tenant / 10% | 98% | 99% |

## Table BE. Break-even per-candidate scoring cost c_inf* = dm*Cmiss/(m*K), K=8, whole-trace dm; baseline = LRU and baseline = best of {S3-FIFO, LFU}
| Workload / cache | m (LR) | dm vs LRU | c* @100us | c* @10us | dm vs best simple baseline | c* vs best @100us |
|---|---|---|---|---|---|---|
| zipf / 5% | 0.535 | +0.0105 | 246 ns | 24.6 ns | -0.0828 | none (negative) |
| zipf_scan / 5% | 0.794 | +0.0058 | 92 ns | 9.2 ns | -0.1080 | none (negative) |
| db_scan / 5% | 0.707 | +0.0107 | 190 ns | 19.0 ns | -0.0764 | none (negative) |
| shift_hotset / 5% | 0.354 | +0.0037 | 132 ns | 13.2 ns | -0.0521 | none (negative) |
| two_tenant / 5% | 0.583 | +0.0116 | 248 ns | 24.8 ns | -0.0843 | none (negative) |
| zipf / 10% | 0.441 | +0.0041 | 117 ns | 11.7 ns | -0.0677 | none (negative) |
| zipf_scan / 10% | 0.728 | +0.0061 | 105 ns | 10.5 ns | -0.0804 | none (negative) |
| db_scan / 10% | 0.630 | +0.0062 | 122 ns | 12.2 ns | -0.0626 | none (negative) |
| shift_hotset / 10% | 0.261 | +0.0011 | 51 ns | 5.1 ns | -0.0262 | none (negative) |
| two_tenant / 10% | 0.498 | +0.0056 | 142 ns | 14.2 ns | -0.0687 | none (negative) |