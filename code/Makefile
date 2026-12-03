# Run from this directory. bench needs about 2.2 GB RAM and a few minutes.
CC=gcc
CFLAGS=-O2
all: sim bench run analyze verify figs pdf
sim: sim.c ; $(CC) $(CFLAGS) -o sim sim.c -lm
bench: bench.c ; $(CC) $(CFLAGS) -o bench bench.c -lm
run: sim ; python3 run.py
quick: sim ; python3 run.py --quick
analyze: ; python3 analyze.py
benchrun: bench ; ./bench > results/bench_raw.csv && python3 -c "import pandas as pd; d=pd.read_csv('results/bench_raw.csv'); d.groupby(['mode','scorer','K']).ns_per_candidate.agg(['median','min','max']).round(1).to_csv('results/bench_summary.csv')"
verify: ; python3 verify.py
figs: ; python3 figs.py
pdf: ; python3 build_pdf.py
clean: ; rm -f sim bench
