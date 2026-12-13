```

### heldout_third_all: clean
checkpoint                    seen      loss    acc  turnR   same  wrong   fwdP  fwdGT    jit |  sameF wrongF   jitF |    ms   p95
r7__ft_oth1_e15_rob_ls2_s0             1.481   42.8   50.2   45.5    4.7   36.6   64.2  0.342 |   54.8    9.2  0.071 |     -     -
r7__ft_oth1_e15_rob_ls2_s1             1.477   41.7   49.5   46.1    3.3   34.7   64.2  0.339 |   55.0    7.8  0.073 |     -     -
r7__ft_oth1_e9_rob_ls2_s0              1.462   39.7   50.4   46.8    3.5   31.7   64.2  0.330 |   56.1    8.2  0.073 |     -     -
r7__ft_oth1_e9_rob_ls2_s1              1.488   38.8   51.9   47.5    4.4   29.8   64.2  0.355 |   56.0    8.9  0.080 |     -     -
r7__ft_othown2_e9_rob_ls2_s0           1.526   26.1   45.2   42.7    2.5   16.1   64.2  0.308 |   57.0    9.1  0.088 |     -     -
r7__ft_othown2_e9_rob_ls2_s1           1.516   28.4   46.3   43.9    2.4   18.5   64.2  0.317 |   56.7    8.7  0.086 |     -     -
  pilot jitter 0.102. same/wrong = of pilot-turn frames, % policy turned the same/opposite way; F = flight settings (mask + EMA 0.7).

Ranking on heldout_third_all (not SEEN), by net correct turns = sameF - wrongF (flight settings).
  Wrong-way alone would reward a model that never turns; COLLAPSE = turns on < half the pilot's turn frames.
  r7__ft_othown2_e9_rob_ls2_s1  net  48.0  sameF  56.7  wrongF   8.7          
  r7__ft_oth1_e9_rob_ls2_s0     net  47.9  sameF  56.1  wrongF   8.2          
  r7__ft_othown2_e9_rob_ls2_s0  net  47.9  sameF  57.0  wrongF   9.1          
  r7__ft_oth1_e15_rob_ls2_s1    net  47.3  sameF  55.0  wrongF   7.8          
  r7__ft_oth1_e9_rob_ls2_s1     net  47.1  sameF  56.0  wrongF   8.9          
  r7__ft_oth1_e15_rob_ls2_s0    net  45.6  sameF  54.8  wrongF   9.2          
```
