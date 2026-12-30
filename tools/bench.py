#!/usr/bin/env python3
"""bench.py LABEL command... : wall time and peak VRAM (all processes) of one command, appended to bench.tsv."""
import subprocess, sys, threading, time
from pathlib import Path
f = max(Path("/sys/class/drm").glob("card[0-9]*/device/mem_info_vram_total"), key=lambda p: int(p.read_text())).with_name("mem_info_vram_used")
used = lambda: int(f.read_text()) / 2**30
base = peak = used()
start = time.time()
p = subprocess.Popen(sys.argv[2:])
while p.poll() is None:
    peak = max(peak, used()); time.sleep(0.1)
line = f"{sys.argv[1]}\t{time.time()-start:.0f}s\tpeak +{peak-base:.1f} GB (base {base:.1f})\texit {p.returncode}"
print(line)
with open(Path(__file__).with_name("bench.tsv"), "a") as out: out.write(line + "\n")
