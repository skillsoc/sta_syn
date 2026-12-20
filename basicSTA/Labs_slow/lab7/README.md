# Lab 7 – Min/Max analysis (aes)

**Goal:** analyse setup with the slow library and hold with the fast library in one session (`read_lib -max_libs / -min_libs`).

```
cd Labs_slow/lab7
tempus -stylus -files run.tcl -log lab7.log
```

## fast.lib
Only `slow.lib` was supplied. Copy the GPDK045 fast-corner library to `libs/slowlib/fast.lib` and the script picks it up as the `-min_libs`.
Until then it reads `slow.lib` once and uses it for both checks, and prints an `INFO:` line saying so.

## Tasks
1. Report the worst setup path (`-late`) and the worst hold path (`-early`). Which library supplied each cell delay? (`report_timing -fields {... lib_name}` or look at the arcs.)
2. Once `fast.lib` is in place, re-run. How do the hold slacks change? Do setup slacks change?
3. Why is hold signed off at the fast corner and setup at the slow corner?
