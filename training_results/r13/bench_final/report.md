```

### heldout: clean
checkpoint                           seen      loss    acc  turnR   same  wrong   fwdP  fwdGT    jit |  sameF wrongF   jitF |    ms   p95
r13__mnv3l_b21t3_e15_alldata_s20     SEEN     0.473   89.7   94.4   94.4    0.0   54.2   59.0  0.093 |   90.5    0.0  0.055 |     -     -
r13__mnv3l_b21t3_e15_alldata_s21     SEEN     0.472   90.2   94.4   94.4    0.0   55.0   59.0  0.086 |   90.9    0.0  0.058 |     -     -
r13__mnv3l_b21t3_e15_s0                       1.078   62.8   62.4   61.6    0.8   56.7   59.0  0.146 |   61.2    0.2  0.065 |     -     -
r12__scr_b21t3_e12_alldata_s20       SEEN     0.753   76.6   78.3   78.1    0.2   56.9   59.0  0.114 |   77.3    0.0  0.056 |     -     -
r12__scr_b21t3_e12_alldata_s21       SEEN     0.749   76.9   77.7   77.5    0.2   57.5   59.0  0.126 |   78.1    0.0  0.056 |     -     -
r3__ft_comb1_e9_rob_ls2_alldata_s21  SEEN     1.147   69.7   67.4   67.2    0.2   56.1   59.0  0.175 |   73.2    0.0  0.053 |     -     -
r8__ft_comb1thr_e9_rob_ls2_s1                 1.306   62.6   53.5   53.5    0.0   60.8   59.0  0.166 |   58.8    0.0  0.041 |     -     -
  pilot jitter 0.058. same/wrong = of pilot-turn frames, % policy turned the same/opposite way; F = flight settings (mask + EMA 0.7).

### heldout: robustness (acc / turn_same, raw network; static_hold = % frames flight would hold)
checkpoint                                    dark        bright           hue        chswap        static      scanline | lighting same   colour same   static same
r13__mnv3l_b21t3_e15_alldata_s20      89.5 / 94.0  89.3 / 93.0  89.4 / 93.8  89.2 / 94.4  88.1 / 93.4  85.5 / 86.3 |          93.5          94.1          89.8
r13__mnv3l_b21t3_e15_alldata_s21      89.7 / 94.2  90.8 / 93.8  90.3 / 94.2  90.1 / 94.2  89.8 / 94.2  86.9 / 88.9 |          94.0          94.2          91.5
r13__mnv3l_b21t3_e15_s0               63.0 / 61.4  63.8 / 61.0  63.1 / 62.2  62.1 / 61.2  61.9 / 58.6  60.7 / 51.9 |          61.2          61.7          55.2
r12__scr_b21t3_e12_alldata_s20        77.3 / 79.5  75.4 / 74.8  76.2 / 76.9  75.4 / 76.3  77.0 / 80.9  73.9 / 71.0 |          77.2          76.6          76.0
r12__scr_b21t3_e12_alldata_s21        76.7 / 79.1  76.4 / 76.9  77.6 / 77.5  76.0 / 77.1  77.7 / 80.3  74.2 / 69.6 |          78.0          77.3          74.9
r3__ft_comb1_e9_rob_ls2_alldata_s21   70.2 / 71.6  67.7 / 71.0  67.4 / 64.2  70.7 / 67.4  70.0 / 70.4  68.0 / 57.7 |          71.3          65.8          64.1
r8__ft_comb1thr_e9_rob_ls2_s1         62.5 / 54.5  60.0 / 53.1  61.7 / 49.5  61.8 / 50.1  63.6 / 56.9  63.1 / 49.5 |          53.8          49.8          53.2
static_hold %: clean 0, dark 0, bright 0, hue 0, chswap 0, static 0, scanline 0

Ranking on heldout (not SEEN), by net correct turns = sameF - wrongF (flight settings).
  Wrong-way alone would reward a model that never turns; COLLAPSE = turns on < half the pilot's turn frames.
  r13__mnv3l_b21t3_e15_s0              net  61.0  sameF  61.2  wrongF   0.2          
  r8__ft_comb1thr_e9_rob_ls2_s1        net  58.8  sameF  58.8  wrongF   0.0          

### heldout_other: clean
checkpoint                           seen      loss    acc  turnR   same  wrong   fwdP  fwdGT    jit |  sameF wrongF   jitF |    ms   p95
r13__mnv3l_b21t3_e15_alldata_s20              1.033   63.1   58.9   56.2    2.6   64.8   55.1  0.139 |   53.8    2.8  0.052 |     -     -
r13__mnv3l_b21t3_e15_alldata_s21              0.987   65.2   61.8   59.1    2.6   62.6   55.1  0.144 |   59.4    2.4  0.067 |     -     -
r13__mnv3l_b21t3_e15_s0                       0.993   64.3   62.6   59.9    2.8   62.1   55.1  0.168 |   61.0    2.6  0.070 |     -     -
r12__scr_b21t3_e12_alldata_s20                0.992   66.6   69.6   67.5    2.1   56.3   55.1  0.142 |   67.0    2.2  0.055 |     -     -
r12__scr_b21t3_e12_alldata_s21                1.013   66.2   72.0   68.6    3.4   54.8   55.1  0.158 |   68.2    3.9  0.062 |     -     -
r3__ft_comb1_e9_rob_ls2_alldata_s21           1.343   63.5   65.6   60.4    5.2   53.4   55.1  0.230 |   65.5    5.8  0.070 |     -     -
r8__ft_comb1thr_e9_rob_ls2_s1                 1.357   62.3   62.5   58.4    4.1   53.8   55.1  0.232 |   66.1    4.6  0.061 |     -     -
  pilot jitter 0.040. same/wrong = of pilot-turn frames, % policy turned the same/opposite way; F = flight settings (mask + EMA 0.7).

### heldout_other: robustness (acc / turn_same, raw network; static_hold = % frames flight would hold)
checkpoint                                    dark        bright           hue        chswap        static      scanline | lighting same   colour same   static same
r13__mnv3l_b21t3_e15_alldata_s20      62.6 / 57.4  64.0 / 53.8  64.4 / 56.9  63.4 / 54.0  63.4 / 56.9  63.1 / 44.4 |          55.6          55.4          50.6
r13__mnv3l_b21t3_e15_alldata_s21      64.8 / 58.8  63.4 / 52.9  65.2 / 56.6  64.9 / 57.4  65.1 / 58.2  63.4 / 49.8 |          55.8          57.0          54.0
r13__mnv3l_b21t3_e15_s0               65.2 / 60.2  65.2 / 58.2  65.2 / 60.5  66.0 / 59.0  64.4 / 57.0  64.8 / 50.9 |          59.2          59.8          53.9
r12__scr_b21t3_e12_alldata_s20        65.2 / 66.9  67.9 / 67.5  64.7 / 64.4  66.5 / 67.9  67.2 / 65.4  65.2 / 57.2 |          67.2          66.1          61.3
r12__scr_b21t3_e12_alldata_s21        65.5 / 68.4  68.0 / 67.9  65.0 / 64.6  64.1 / 66.2  66.8 / 66.5  63.5 / 55.8 |          68.1          65.4          61.1
r3__ft_comb1_e9_rob_ls2_alldata_s21   61.1 / 63.2  63.9 / 56.4  61.3 / 59.0  62.2 / 61.6  65.0 / 57.0  60.8 / 45.8 |          59.8          60.3          51.4
r8__ft_comb1thr_e9_rob_ls2_s1         60.4 / 61.9  62.5 / 53.5  59.7 / 57.4  61.0 / 60.4  64.3 / 57.1  60.3 / 45.2 |          57.7          58.9          51.2
static_hold %: clean 0, dark 0, bright 0, hue 0, chswap 0, static 0, scanline 0

Ranking on heldout_other (not SEEN), by net correct turns = sameF - wrongF (flight settings).
  Wrong-way alone would reward a model that never turns; COLLAPSE = turns on < half the pilot's turn frames.
  r12__scr_b21t3_e12_alldata_s20       net  64.8  sameF  67.0  wrongF   2.2          
  r12__scr_b21t3_e12_alldata_s21       net  64.4  sameF  68.2  wrongF   3.9          
  r8__ft_comb1thr_e9_rob_ls2_s1        net  61.5  sameF  66.1  wrongF   4.6          
  r3__ft_comb1_e9_rob_ls2_alldata_s21  net  59.8  sameF  65.5  wrongF   5.8          
  r13__mnv3l_b21t3_e15_s0              net  58.4  sameF  61.0  wrongF   2.6          
  r13__mnv3l_b21t3_e15_alldata_s21     net  57.0  sameF  59.4  wrongF   2.4          
  r13__mnv3l_b21t3_e15_alldata_s20     net  51.0  sameF  53.8  wrongF   2.8          

### heldout_third: clean
checkpoint                           seen      loss    acc  turnR   same  wrong   fwdP  fwdGT    jit |  sameF wrongF   jitF |    ms   p95
r13__mnv3l_b21t3_e15_alldata_s20              0.625   83.2   88.2   88.2    0.0   56.4   63.9  0.103 |   81.7    0.0  0.062 |     -     -
r13__mnv3l_b21t3_e15_alldata_s21              0.627   82.9   88.2   88.2    0.0   56.1   63.9  0.118 |   82.0    0.0  0.063 |     -     -
r13__mnv3l_b21t3_e15_s0                       1.103   58.6   57.6   53.6    4.0   57.9   63.9  0.139 |   53.9    3.7  0.069 |     -     -
r12__scr_b21t3_e12_alldata_s20                0.864   71.3   70.4   69.9    0.5   59.7   63.9  0.129 |   68.2    0.2  0.059 |     -     -
r12__scr_b21t3_e12_alldata_s21                0.865   72.1   71.2   70.7    0.5   59.9   63.9  0.131 |   68.6    0.2  0.060 |     -     -
r3__ft_comb1_e9_rob_ls2_alldata_s21           1.506   48.7   63.4   56.4    7.0   42.4   63.9  0.305 |   56.6    9.5  0.093 |     -     -
r8__ft_comb1thr_e9_rob_ls2_s1        in-dist  1.390   54.6   70.2   65.6    4.7   44.6   63.9  0.227 |   68.6    6.2  0.075 |     -     -
  pilot jitter 0.113. same/wrong = of pilot-turn frames, % policy turned the same/opposite way; F = flight settings (mask + EMA 0.7).

### heldout_third: robustness (acc / turn_same, raw network; static_hold = % frames flight would hold)
checkpoint                                    dark        bright           hue        chswap        static      scanline | lighting same   colour same   static same
r13__mnv3l_b21t3_e15_alldata_s20      83.4 / 86.7  82.2 / 85.0  82.6 / 88.4  83.2 / 87.2  84.0 / 81.5  76.6 / 72.4 |          85.9          87.8          77.0
r13__mnv3l_b21t3_e15_alldata_s21      83.9 / 88.4  80.8 / 86.4  81.6 / 87.5  82.3 / 87.9  83.2 / 86.7  79.0 / 78.4 |          87.4          87.7          82.5
r13__mnv3l_b21t3_e15_s0               58.3 / 51.9  57.8 / 53.9  57.0 / 51.6  57.9 / 52.9  58.3 / 50.4  57.5 / 46.4 |          52.9          52.2          48.4
r12__scr_b21t3_e12_alldata_s20        72.1 / 72.5  68.8 / 70.2  69.5 / 73.7  70.1 / 72.4  70.0 / 71.5  68.6 / 67.1 |          71.4          73.0          69.3
r12__scr_b21t3_e12_alldata_s21        72.0 / 71.9  68.3 / 69.6  69.1 / 73.9  70.3 / 72.9  68.9 / 71.2  69.4 / 66.2 |          70.7          73.4          68.7
r3__ft_comb1_e9_rob_ls2_alldata_s21   47.3 / 60.2  53.7 / 53.7  47.3 / 59.1  46.7 / 59.1  53.2 / 58.2  54.4 / 51.6 |          57.0          59.1          54.9
r8__ft_comb1thr_e9_rob_ls2_s1         55.0 / 69.4  55.0 / 60.2  49.9 / 67.4  50.5 / 69.2  57.7 / 64.9  57.8 / 61.1 |          64.8          68.3          63.0
static_hold %: clean 0, dark 0, bright 0, hue 0, chswap 0, static 0, scanline 0

Ranking on heldout_third (not SEEN), by net correct turns = sameF - wrongF (flight settings).
  Wrong-way alone would reward a model that never turns; COLLAPSE = turns on < half the pilot's turn frames.
  r13__mnv3l_b21t3_e15_alldata_s21     net  82.0  sameF  82.0  wrongF   0.0          
  r13__mnv3l_b21t3_e15_alldata_s20     net  81.7  sameF  81.7  wrongF   0.0          
  r12__scr_b21t3_e12_alldata_s21       net  68.4  sameF  68.6  wrongF   0.2          
  r12__scr_b21t3_e12_alldata_s20       net  68.1  sameF  68.2  wrongF   0.2          
  r8__ft_comb1thr_e9_rob_ls2_s1        net  62.4  sameF  68.6  wrongF   6.2  in-dist 
  r13__mnv3l_b21t3_e15_s0              net  50.2  sameF  53.9  wrongF   3.7          
  r3__ft_comb1_e9_rob_ls2_alldata_s21  net  47.1  sameF  56.6  wrongF   9.5          

### heldout_expert: clean
checkpoint                           seen      loss    acc  turnR   same  wrong   fwdP  fwdGT    jit |  sameF wrongF   jitF |    ms   p95
r13__mnv3l_b21t3_e15_alldata_s20     ?        0.699   82.0   83.9   83.9    0.0   57.7   61.8  0.111 |   74.8    0.0  0.089 |     -     -
r13__mnv3l_b21t3_e15_alldata_s21     ?        0.691   82.3   87.6   87.6    0.0   56.2   61.8  0.130 |   81.8    0.0  0.079 |     -     -
r13__mnv3l_b21t3_e15_s0              ?        1.167   62.0   64.0   59.5    4.5   60.3   61.8  0.215 |   54.1    2.5  0.111 |     -     -
r12__scr_b21t3_e12_alldata_s20       ?        1.052   64.2   69.4   68.2    1.2   55.8   61.8  0.184 |   66.1    0.0  0.101 |     -     -
r12__scr_b21t3_e12_alldata_s21       ?        1.056   62.9   69.0   69.0    0.0   54.9   61.8  0.180 |   65.3    0.0  0.114 |     -     -
r3__ft_comb1_e9_rob_ls2_alldata_s21  ?        1.577   49.1   45.0   42.6    2.5   56.6   61.8  0.294 |   44.2    3.3  0.089 |     -     -
r8__ft_comb1thr_e9_rob_ls2_s1        ?        1.564   50.0   43.4   42.6    0.8   58.7   61.8  0.263 |   45.9    0.0  0.076 |     -     -
  pilot jitter 0.101. same/wrong = of pilot-turn frames, % policy turned the same/opposite way; F = flight settings (mask + EMA 0.7).

### heldout_expert: robustness (acc / turn_same, raw network; static_hold = % frames flight would hold)
checkpoint                                    dark        bright           hue        chswap        static      scanline | lighting same   colour same   static same
r13__mnv3l_b21t3_e15_alldata_s20      82.2 / 84.3  80.1 / 79.8  82.0 / 84.3  79.8 / 81.8  79.2 / 82.2  74.6 / 68.6 |          82.0          83.1          75.4
r13__mnv3l_b21t3_e15_alldata_s21      81.7 / 87.6  82.2 / 82.6  81.4 / 86.0  81.4 / 87.2  81.4 / 85.1  76.3 / 75.2 |          85.1          86.6          80.2
r13__mnv3l_b21t3_e15_s0               63.1 / 63.6  58.2 / 55.4  62.8 / 61.2  62.5 / 62.0  62.6 / 61.2  61.7 / 57.9 |          59.5          61.6          59.5
r12__scr_b21t3_e12_alldata_s20        63.6 / 69.8  61.5 / 64.9  63.2 / 62.0  64.7 / 66.1  63.7 / 71.1  66.6 / 59.9 |          67.4          64.0          65.5
r12__scr_b21t3_e12_alldata_s21        63.2 / 68.2  61.0 / 64.9  62.9 / 58.7  63.1 / 66.1  64.8 / 69.8  65.8 / 57.9 |          66.5          62.4          63.8
r3__ft_comb1_e9_rob_ls2_alldata_s21   44.6 / 43.4  48.6 / 44.6  50.0 / 41.3  49.8 / 43.0  49.5 / 43.0  55.0 / 35.5 |          44.0          42.1          39.3
r8__ft_comb1thr_e9_rob_ls2_s1         47.2 / 43.0  49.5 / 40.5  49.8 / 39.7  51.4 / 40.9  51.4 / 40.9  54.1 / 33.1 |          41.7          40.3          37.0
static_hold %: clean 0, dark 0, bright 0, hue 0, chswap 0, static 0, scanline 0

Ranking on heldout_expert (not SEEN), by net correct turns = sameF - wrongF (flight settings).
  Wrong-way alone would reward a model that never turns; COLLAPSE = turns on < half the pilot's turn frames.
  r13__mnv3l_b21t3_e15_alldata_s21     net  81.8  sameF  81.8  wrongF   0.0  ?       
  r13__mnv3l_b21t3_e15_alldata_s20     net  74.8  sameF  74.8  wrongF   0.0  ?       
  r12__scr_b21t3_e12_alldata_s20       net  66.1  sameF  66.1  wrongF   0.0  ?       
  r12__scr_b21t3_e12_alldata_s21       net  65.3  sameF  65.3  wrongF   0.0  ?       
  r13__mnv3l_b21t3_e15_s0              net  51.7  sameF  54.1  wrongF   2.5  ?       
  r8__ft_comb1thr_e9_rob_ls2_s1        net  45.9  sameF  45.9  wrongF   0.0  ?       COLLAPSE
  r3__ft_comb1_e9_rob_ls2_alldata_s21  net  40.9  sameF  44.2  wrongF   3.3  ?       COLLAPSE
```
