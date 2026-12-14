```

### heldout: clean
checkpoint                     seen      loss    acc  turnR   same  wrong   fwdP  fwdGT    jit |  sameF wrongF   jitF |    ms   p95
r13__rn18_b21t3_e15_s0                  1.047   64.3   58.1   57.7    0.4   61.5   59.0  0.142 |   56.7    0.2  0.068 |     -     -
r13__mnv3l_b21t3_e15_s0                 1.078   62.8   62.4   61.6    0.8   56.7   59.0  0.146 |   61.2    0.2  0.065 |     -     -
r13__rn18_b21t3_e15_s1                  1.147   61.1   54.1   53.3    0.8   61.6   59.0  0.104 |   54.5    0.8  0.050 |     -     -
r13__mnv3l_b21t3_e15_s1                 1.075   64.5   59.2   59.0    0.2   61.3   59.0  0.127 |   58.6    0.0  0.060 |     -     -
r12__scr_b21t3_e12_s3                   0.984   63.3   56.7   55.9    0.8   62.6   59.0  0.122 |   58.1    0.4  0.051 |     -     -
r3__ft_comb1_e9_rob_ls2_s0              1.305   61.7   55.3   55.1    0.2   59.8   59.0  0.128 |   59.0    0.0  0.040 |     -     -
r8__ft_comb1thr_e9_rob_ls2_s1           1.306   62.6   53.5   53.5    0.0   60.8   59.0  0.166 |   58.8    0.0  0.041 |     -     -
  pilot jitter 0.058. same/wrong = of pilot-turn frames, % policy turned the same/opposite way; F = flight settings (mask + EMA 0.7).

### heldout: robustness (acc / turn_same, raw network; static_hold = % frames flight would hold)
checkpoint                              dark        bright           hue        chswap        static      scanline | lighting same   colour same   static same
r13__rn18_b21t3_e15_s0          64.2 / 58.8  64.6 / 56.3  64.1 / 56.9  63.8 / 57.1  64.4 / 57.3  64.2 / 53.3 |          57.5          57.0          55.3
r13__mnv3l_b21t3_e15_s0         63.0 / 61.4  63.8 / 61.0  63.1 / 62.2  62.1 / 61.2  61.9 / 58.6  60.7 / 51.9 |          61.2          61.7          55.2
r13__rn18_b21t3_e15_s1          59.9 / 53.1  62.3 / 52.5  62.6 / 53.9  60.2 / 52.3  60.7 / 53.9  62.7 / 47.7 |          52.8          53.1          50.8
r13__mnv3l_b21t3_e15_s1         64.1 / 57.5  65.5 / 60.6  64.8 / 58.8  65.1 / 59.2  62.8 / 58.8  65.5 / 54.3 |          59.1          59.0          56.5
r12__scr_b21t3_e12_s3           64.6 / 60.4  63.6 / 59.0  63.7 / 57.3  63.5 / 56.9  64.1 / 60.6  64.7 / 56.5 |          59.7          57.1          58.6
r3__ft_comb1_e9_rob_ls2_s0      62.3 / 55.7  60.4 / 58.4  61.0 / 53.3  60.7 / 53.7  62.9 / 58.4  63.0 / 50.3 |          57.0          53.5          54.3
r8__ft_comb1thr_e9_rob_ls2_s1   62.5 / 54.5  60.0 / 53.1  61.7 / 49.5  61.8 / 50.1  63.6 / 56.9  63.1 / 49.5 |          53.8          49.8          53.2
static_hold %: clean 0, dark 0, bright 0, hue 0, chswap 0, static 0, scanline 0

Ranking on heldout (not SEEN), by net correct turns = sameF - wrongF (flight settings).
  Wrong-way alone would reward a model that never turns; COLLAPSE = turns on < half the pilot's turn frames.
  r13__mnv3l_b21t3_e15_s0        net  61.0  sameF  61.2  wrongF   0.2          
  r3__ft_comb1_e9_rob_ls2_s0     net  59.0  sameF  59.0  wrongF   0.0          
  r8__ft_comb1thr_e9_rob_ls2_s1  net  58.8  sameF  58.8  wrongF   0.0          
  r13__mnv3l_b21t3_e15_s1        net  58.6  sameF  58.6  wrongF   0.0          
  r12__scr_b21t3_e12_s3          net  57.7  sameF  58.1  wrongF   0.4          
  r13__rn18_b21t3_e15_s0         net  56.5  sameF  56.7  wrongF   0.2          
  r13__rn18_b21t3_e15_s1         net  53.7  sameF  54.5  wrongF   0.8          

### heldout_other: clean
checkpoint                     seen      loss    acc  turnR   same  wrong   fwdP  fwdGT    jit |  sameF wrongF   jitF |    ms   p95
r13__rn18_b21t3_e15_s0                  1.006   63.7   61.0   60.0    1.0   60.7   55.1  0.134 |   62.7    1.0  0.052 |     -     -
r13__mnv3l_b21t3_e15_s0                 0.993   64.3   62.6   59.9    2.8   62.1   55.1  0.168 |   61.0    2.6  0.070 |     -     -
r13__rn18_b21t3_e15_s1                  0.978   65.5   58.5   57.8    0.8   63.5   55.1  0.115 |   58.5    0.6  0.053 |     -     -
r13__mnv3l_b21t3_e15_s1                 1.015   62.3   60.4   56.2    4.1   61.3   55.1  0.134 |   57.2    3.6  0.066 |     -     -
r12__scr_b21t3_e12_s3                   1.004   67.0   71.4   69.1    2.2   55.3   55.1  0.143 |   70.5    1.5  0.060 |     -     -
r3__ft_comb1_e9_rob_ls2_s0              1.347   64.8   65.0   60.2    4.8   55.5   55.1  0.222 |   66.6    4.4  0.067 |     -     -
r8__ft_comb1thr_e9_rob_ls2_s1           1.357   62.3   62.5   58.4    4.1   53.8   55.1  0.232 |   66.1    4.6  0.061 |     -     -
  pilot jitter 0.040. same/wrong = of pilot-turn frames, % policy turned the same/opposite way; F = flight settings (mask + EMA 0.7).

### heldout_other: robustness (acc / turn_same, raw network; static_hold = % frames flight would hold)
checkpoint                              dark        bright           hue        chswap        static      scanline | lighting same   colour same   static same
r13__rn18_b21t3_e15_s0          62.9 / 60.2  65.7 / 59.2  64.8 / 59.5  63.9 / 61.0  63.3 / 61.6  63.1 / 58.6 |          59.8          60.2          60.1
r13__mnv3l_b21t3_e15_s0         65.2 / 60.2  65.2 / 58.2  65.2 / 60.5  66.0 / 59.0  64.4 / 57.0  64.8 / 50.9 |          59.2          59.8          53.9
r13__rn18_b21t3_e15_s1          65.7 / 60.5  64.8 / 57.2  66.5 / 59.2  67.4 / 59.5  65.2 / 58.2  64.4 / 53.2 |          58.9          59.4          55.8
r13__mnv3l_b21t3_e15_s1         62.2 / 55.2  64.6 / 56.5  63.5 / 59.2  62.9 / 56.5  64.6 / 58.6  65.0 / 49.1 |          55.9          57.9          53.9
r12__scr_b21t3_e12_s3           66.3 / 68.9  66.8 / 64.8  66.0 / 66.2  65.2 / 66.5  66.8 / 66.5  62.4 / 55.9 |          66.8          66.4          61.2
r3__ft_comb1_e9_rob_ls2_s0      62.1 / 62.9  64.7 / 56.6  62.1 / 57.8  63.1 / 61.9  65.1 / 58.5  60.6 / 45.9 |          59.8          59.8          52.2
r8__ft_comb1thr_e9_rob_ls2_s1   60.4 / 61.9  62.5 / 53.5  59.7 / 57.4  61.0 / 60.4  64.3 / 57.1  60.3 / 45.2 |          57.7          58.9          51.2
static_hold %: clean 0, dark 0, bright 0, hue 0, chswap 0, static 0, scanline 0

Ranking on heldout_other (not SEEN), by net correct turns = sameF - wrongF (flight settings).
  Wrong-way alone would reward a model that never turns; COLLAPSE = turns on < half the pilot's turn frames.
  r12__scr_b21t3_e12_s3          net  69.0  sameF  70.5  wrongF   1.5          
  r3__ft_comb1_e9_rob_ls2_s0     net  62.2  sameF  66.6  wrongF   4.4          
  r13__rn18_b21t3_e15_s0         net  61.7  sameF  62.7  wrongF   1.0          
  r8__ft_comb1thr_e9_rob_ls2_s1  net  61.5  sameF  66.1  wrongF   4.6          
  r13__mnv3l_b21t3_e15_s0        net  58.4  sameF  61.0  wrongF   2.6          
  r13__rn18_b21t3_e15_s1         net  57.9  sameF  58.5  wrongF   0.6          
  r13__mnv3l_b21t3_e15_s1        net  53.6  sameF  57.2  wrongF   3.6          

### heldout_third: clean
checkpoint                     seen      loss    acc  turnR   same  wrong   fwdP  fwdGT    jit |  sameF wrongF   jitF |    ms   p95
r13__rn18_b21t3_e15_s0                  1.118   58.5   57.7   49.8    8.0   59.2   63.9  0.179 |   46.8    8.5  0.077 |     -     -
r13__mnv3l_b21t3_e15_s0                 1.103   58.6   57.6   53.6    4.0   57.9   63.9  0.139 |   53.9    3.7  0.069 |     -     -
r13__rn18_b21t3_e15_s1                  1.112   59.2   56.6   51.7    4.8   59.6   63.9  0.141 |   47.1    5.7  0.066 |     -     -
r13__mnv3l_b21t3_e15_s1                 1.158   55.8   59.2   54.2    5.0   54.9   63.9  0.147 |   52.2    6.3  0.083 |     -     -
r12__scr_b21t3_e12_s3                   1.073   58.5   65.6   60.4    5.2   53.1   63.9  0.162 |   60.9    5.5  0.065 |     -     -
r3__ft_comb1_e9_rob_ls2_s0              1.494   50.5   62.6   53.9    8.7   46.5   63.9  0.288 |   53.7    9.3  0.077 |     -     -
r8__ft_comb1thr_e9_rob_ls2_s1  in-dist  1.390   54.6   70.2   65.6    4.7   44.6   63.9  0.227 |   68.6    6.2  0.075 |     -     -
  pilot jitter 0.113. same/wrong = of pilot-turn frames, % policy turned the same/opposite way; F = flight settings (mask + EMA 0.7).

### heldout_third: robustness (acc / turn_same, raw network; static_hold = % frames flight would hold)
checkpoint                              dark        bright           hue        chswap        static      scanline | lighting same   colour same   static same
r13__rn18_b21t3_e15_s0          57.9 / 49.1  60.0 / 48.3  58.5 / 51.7  57.9 / 50.7  58.4 / 48.3  60.5 / 49.6 |          48.7          51.2          48.9
r13__mnv3l_b21t3_e15_s0         58.3 / 51.9  57.8 / 53.9  57.0 / 51.6  57.9 / 52.9  58.3 / 50.4  57.5 / 46.4 |          52.9          52.2          48.4
r13__rn18_b21t3_e15_s1          59.4 / 51.2  61.4 / 50.6  59.3 / 52.6  58.2 / 50.2  60.0 / 52.6  60.3 / 47.9 |          50.9          51.4          50.2
r13__mnv3l_b21t3_e15_s1         55.8 / 54.4  58.0 / 50.7  57.3 / 55.7  56.6 / 56.1  57.0 / 48.9  60.8 / 51.4 |          52.6          55.9          50.2
r12__scr_b21t3_e12_s3           58.7 / 63.1  59.1 / 61.9  56.8 / 63.4  56.3 / 63.4  61.2 / 64.6  61.8 / 61.1 |          62.5          63.4          62.8
r3__ft_comb1_e9_rob_ls2_s0      49.9 / 58.4  55.9 / 50.1  47.8 / 55.7  47.8 / 55.9  55.8 / 55.4  56.8 / 48.9 |          54.2          55.8          52.2
r8__ft_comb1thr_e9_rob_ls2_s1   55.0 / 69.4  55.0 / 60.2  49.9 / 67.4  50.5 / 69.2  57.7 / 64.9  57.8 / 61.1 |          64.8          68.3          63.0
static_hold %: clean 0, dark 0, bright 0, hue 0, chswap 0, static 0, scanline 0

Ranking on heldout_third (not SEEN), by net correct turns = sameF - wrongF (flight settings).
  Wrong-way alone would reward a model that never turns; COLLAPSE = turns on < half the pilot's turn frames.
  r8__ft_comb1thr_e9_rob_ls2_s1  net  62.4  sameF  68.6  wrongF   6.2  in-dist 
  r12__scr_b21t3_e12_s3          net  55.4  sameF  60.9  wrongF   5.5          
  r13__mnv3l_b21t3_e15_s0        net  50.2  sameF  53.9  wrongF   3.7          
  r13__mnv3l_b21t3_e15_s1        net  45.9  sameF  52.2  wrongF   6.3          
  r3__ft_comb1_e9_rob_ls2_s0     net  44.4  sameF  53.7  wrongF   9.3          
  r13__rn18_b21t3_e15_s1         net  41.4  sameF  47.1  wrongF   5.7          
  r13__rn18_b21t3_e15_s0         net  38.3  sameF  46.8  wrongF   8.5          

### heldout_expert: clean
checkpoint                     seen      loss    acc  turnR   same  wrong   fwdP  fwdGT    jit |  sameF wrongF   jitF |    ms   p95
r13__rn18_b21t3_e15_s0         ?        1.176   55.4   54.5   53.3    1.2   58.4   61.8  0.180 |   52.9    1.2  0.104 |     -     -
r13__mnv3l_b21t3_e15_s0        ?        1.167   62.0   64.0   59.5    4.5   60.3   61.8  0.215 |   54.1    2.5  0.111 |     -     -
r13__rn18_b21t3_e15_s1         ?        1.152   61.0   57.9   56.2    1.7   62.8   61.8  0.142 |   54.5    0.8  0.082 |     -     -
r13__mnv3l_b21t3_e15_s1        ?        1.114   62.3   52.5   50.8    1.7   66.1   61.8  0.180 |   47.1    0.8  0.104 |     -     -
r12__scr_b21t3_e12_s3          ?        1.183   57.3   58.3   56.2    2.1   57.9   61.8  0.212 |   49.2    0.4  0.098 |     -     -
r3__ft_comb1_e9_rob_ls2_s0     ?        1.542   50.2   44.6   43.0    1.7   58.5   61.8  0.250 |   44.2    0.4  0.092 |     -     -
r8__ft_comb1thr_e9_rob_ls2_s1  ?        1.564   50.0   43.4   42.6    0.8   58.7   61.8  0.263 |   45.9    0.0  0.076 |     -     -
  pilot jitter 0.101. same/wrong = of pilot-turn frames, % policy turned the same/opposite way; F = flight settings (mask + EMA 0.7).

### heldout_expert: robustness (acc / turn_same, raw network; static_hold = % frames flight would hold)
checkpoint                              dark        bright           hue        chswap        static      scanline | lighting same   colour same   static same
r13__rn18_b21t3_e15_s0          56.2 / 58.7  54.4 / 55.0  57.1 / 53.3  59.0 / 55.0  57.1 / 62.4  57.9 / 58.3 |          56.8          54.1          60.3
r13__mnv3l_b21t3_e15_s0         63.1 / 63.6  58.2 / 55.4  62.8 / 61.2  62.5 / 62.0  62.6 / 61.2  61.7 / 57.9 |          59.5          61.6          59.5
r13__rn18_b21t3_e15_s1          60.9 / 57.9  61.7 / 55.4  60.9 / 58.3  62.1 / 58.3  60.7 / 57.9  63.1 / 56.6 |          56.6          58.3          57.2
r13__mnv3l_b21t3_e15_s1         63.1 / 53.3  61.0 / 53.3  63.9 / 53.3  63.2 / 54.1  60.6 / 56.6  62.3 / 50.0 |          53.3          53.7          53.3
r12__scr_b21t3_e12_s3           55.7 / 55.8  55.2 / 54.5  56.5 / 53.3  57.7 / 54.1  58.0 / 56.2  58.4 / 50.8 |          55.2          53.7          53.5
r3__ft_comb1_e9_rob_ls2_s0      48.1 / 42.1  49.2 / 43.0  49.4 / 40.9  52.5 / 41.7  50.9 / 43.0  55.5 / 35.5 |          42.6          41.3          39.3
r8__ft_comb1thr_e9_rob_ls2_s1   47.2 / 43.0  49.5 / 40.5  49.8 / 39.7  51.4 / 40.9  51.4 / 40.9  54.1 / 33.1 |          41.7          40.3          37.0
static_hold %: clean 0, dark 0, bright 0, hue 0, chswap 0, static 0, scanline 0

Ranking on heldout_expert (not SEEN), by net correct turns = sameF - wrongF (flight settings).
  Wrong-way alone would reward a model that never turns; COLLAPSE = turns on < half the pilot's turn frames.
  r13__rn18_b21t3_e15_s1         net  53.7  sameF  54.5  wrongF   0.8  ?       
  r13__rn18_b21t3_e15_s0         net  51.7  sameF  52.9  wrongF   1.2  ?       
  r13__mnv3l_b21t3_e15_s0        net  51.7  sameF  54.1  wrongF   2.5  ?       
  r12__scr_b21t3_e12_s3          net  48.8  sameF  49.2  wrongF   0.4  ?       COLLAPSE
  r13__mnv3l_b21t3_e15_s1        net  46.3  sameF  47.1  wrongF   0.8  ?       COLLAPSE
  r8__ft_comb1thr_e9_rob_ls2_s1  net  45.9  sameF  45.9  wrongF   0.0  ?       COLLAPSE
  r3__ft_comb1_e9_rob_ls2_s0     net  43.8  sameF  44.2  wrongF   0.4  ?       COLLAPSE
```
