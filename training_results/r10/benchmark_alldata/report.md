```

### heldout: clean
checkpoint                           seen      loss    acc  turnR   same  wrong   fwdP  fwdGT    jit |  sameF wrongF   jitF |    ms   p95
r10__ftr3_exp2_e4_alldata_s20        SEEN     0.857   71.6   68.8   68.6    0.2   60.8   59.0  0.129 |   70.2    0.0  0.055 |  17.2  20.2
r10__ftr3_exp2_e4_alldata_s21        SEEN     0.861   71.7   69.6   69.2    0.4   60.6   59.0  0.129 |   70.4    0.0  0.056 |  16.0  20.8
r10__ftr3_exp2_e4_s2                          0.914   67.8   65.2   65.0    0.2   60.5   59.0  0.141 |   66.0    0.0  0.053 |  17.1  19.3
r3__ft_comb1_e9_rob_ls2_alldata_s21  SEEN     1.147   69.7   67.4   67.2    0.2   56.1   59.0  0.175 |   73.2    0.0  0.053 |  18.3  21.0
  pilot jitter 0.058. same/wrong = of pilot-turn frames, % policy turned the same/opposite way; F = flight settings (mask + EMA 0.7).

### heldout: robustness (acc / turn_same, raw network; static_hold = % frames flight would hold)
checkpoint                                    dark        bright           hue        chswap        static      scanline | lighting same   colour same   static same
r10__ftr3_exp2_e4_alldata_s20         73.0 / 72.0  68.9 / 71.4  69.4 / 66.4  71.4 / 68.8  72.3 / 69.0  71.0 / 60.8 |          71.7          67.6          64.9
r10__ftr3_exp2_e4_alldata_s21         71.6 / 71.6  68.7 / 70.6  68.9 / 68.0  70.3 / 69.0  72.7 / 69.2  71.1 / 59.8 |          71.1          68.5          64.5
r10__ftr3_exp2_e4_s2                  67.4 / 66.2  65.0 / 68.0  66.2 / 61.4  67.2 / 63.0  68.7 / 64.6  67.3 / 56.3 |          67.1          62.2          60.5
r3__ft_comb1_e9_rob_ls2_alldata_s21   70.2 / 71.6  67.7 / 71.0  67.4 / 64.2  70.7 / 67.4  70.0 / 70.4  68.0 / 57.7 |          71.3          65.8          64.1
static_hold %: clean 0, dark 0, bright 0, hue 0, chswap 0, static 0, scanline 0

Ranking on heldout (not SEEN), by net correct turns = sameF - wrongF (flight settings).
  Wrong-way alone would reward a model that never turns; COLLAPSE = turns on < half the pilot's turn frames.
  r10__ftr3_exp2_e4_s2                 net  66.0  sameF  66.0  wrongF   0.0          

### heldout_other: clean
checkpoint                           seen      loss    acc  turnR   same  wrong   fwdP  fwdGT    jit |  sameF wrongF   jitF |    ms   p95
r10__ftr3_exp2_e4_alldata_s20                 1.009   64.6   68.1   63.2    4.9   56.1   55.1  0.183 |   63.6    4.4  0.077 |  17.2  20.2
r10__ftr3_exp2_e4_alldata_s21                 1.003   65.5   66.9   62.6    4.2   57.5   55.1  0.170 |   61.8    3.1  0.067 |  16.0  20.8
r10__ftr3_exp2_e4_s2                          1.011   63.9   68.9   65.2    3.6   55.4   55.1  0.178 |   65.4    2.8  0.072 |  17.1  19.3
r3__ft_comb1_e9_rob_ls2_alldata_s21           1.343   63.5   65.6   60.4    5.2   53.4   55.1  0.230 |   65.5    5.8  0.070 |  18.3  21.0
  pilot jitter 0.040. same/wrong = of pilot-turn frames, % policy turned the same/opposite way; F = flight settings (mask + EMA 0.7).

### heldout_other: robustness (acc / turn_same, raw network; static_hold = % frames flight would hold)
checkpoint                                    dark        bright           hue        chswap        static      scanline | lighting same   colour same   static same
r10__ftr3_exp2_e4_alldata_s20         63.5 / 64.8  67.2 / 64.0  62.1 / 58.9  62.8 / 62.5  65.4 / 59.2  63.4 / 52.1 |          64.4          60.7          55.7
r10__ftr3_exp2_e4_alldata_s21         63.9 / 63.0  67.8 / 62.6  62.8 / 59.5  62.5 / 61.9  66.2 / 57.4  63.3 / 50.0 |          62.8          60.7          53.7
r10__ftr3_exp2_e4_s2                  62.8 / 65.2  67.5 / 64.0  62.1 / 61.3  61.5 / 63.5  65.2 / 61.1  62.6 / 54.0 |          64.6          62.4          57.6
r3__ft_comb1_e9_rob_ls2_alldata_s21   61.1 / 63.2  63.9 / 56.4  61.3 / 59.0  62.2 / 61.6  65.0 / 57.0  60.8 / 45.8 |          59.8          60.3          51.4
static_hold %: clean 0, dark 0, bright 0, hue 0, chswap 0, static 0, scanline 0

Ranking on heldout_other (not SEEN), by net correct turns = sameF - wrongF (flight settings).
  Wrong-way alone would reward a model that never turns; COLLAPSE = turns on < half the pilot's turn frames.
  r10__ftr3_exp2_e4_s2                 net  62.6  sameF  65.4  wrongF   2.8          
  r3__ft_comb1_e9_rob_ls2_alldata_s21  net  59.8  sameF  65.5  wrongF   5.8          
  r10__ftr3_exp2_e4_alldata_s20        net  59.2  sameF  63.6  wrongF   4.4          
  r10__ftr3_exp2_e4_alldata_s21        net  58.6  sameF  61.8  wrongF   3.1          

### heldout_expert: clean
checkpoint                           seen      loss    acc  turnR   same  wrong   fwdP  fwdGT    jit |  sameF wrongF   jitF |    ms   p95
r10__ftr3_exp2_e4_alldata_s20        ?        1.073   63.2   64.9   64.5    0.4   57.9   61.8  0.193 |   62.4    0.0  0.079 |  17.2  20.2
r10__ftr3_exp2_e4_alldata_s21        ?        1.058   62.6   59.9   59.5    0.4   60.6   61.8  0.177 |   55.4    0.0  0.079 |  16.0  20.8
r10__ftr3_exp2_e4_s2                 ?        1.164   56.9   52.9   51.2    1.7   61.0   61.8  0.218 |   47.9    0.0  0.089 |  17.1  19.3
r3__ft_comb1_e9_rob_ls2_alldata_s21  ?        1.577   49.1   45.0   42.6    2.5   56.6   61.8  0.294 |   44.2    3.3  0.089 |  18.3  21.0
  pilot jitter 0.101. same/wrong = of pilot-turn frames, % policy turned the same/opposite way; F = flight settings (mask + EMA 0.7).

### heldout_expert: robustness (acc / turn_same, raw network; static_hold = % frames flight would hold)
checkpoint                                    dark        bright           hue        chswap        static      scanline | lighting same   colour same   static same
r10__ftr3_exp2_e4_alldata_s20         62.1 / 63.6  59.8 / 59.9  63.1 / 55.4  62.5 / 60.3  62.3 / 60.3  65.6 / 49.6 |          61.8          57.9          55.0
r10__ftr3_exp2_e4_alldata_s21         63.2 / 63.2  60.7 / 58.3  61.7 / 55.4  62.8 / 56.6  62.5 / 55.4  66.7 / 47.9 |          60.7          56.0          51.7
r10__ftr3_exp2_e4_s2                  56.8 / 49.2  58.4 / 52.9  59.9 / 49.2  56.0 / 48.8  58.0 / 49.6  63.4 / 44.6 |          51.0          49.0          47.1
r3__ft_comb1_e9_rob_ls2_alldata_s21   44.6 / 43.4  48.6 / 44.6  50.0 / 41.3  49.8 / 43.0  49.5 / 43.0  55.0 / 35.5 |          44.0          42.1          39.3
static_hold %: clean 0, dark 0, bright 0, hue 0, chswap 0, static 0, scanline 0

Ranking on heldout_expert (not SEEN), by net correct turns = sameF - wrongF (flight settings).
  Wrong-way alone would reward a model that never turns; COLLAPSE = turns on < half the pilot's turn frames.
  r10__ftr3_exp2_e4_alldata_s20        net  62.4  sameF  62.4  wrongF   0.0  ?       
  r10__ftr3_exp2_e4_alldata_s21        net  55.4  sameF  55.4  wrongF   0.0  ?       
  r10__ftr3_exp2_e4_s2                 net  47.9  sameF  47.9  wrongF   0.0  ?       COLLAPSE
  r3__ft_comb1_e9_rob_ls2_alldata_s21  net  40.9  sameF  44.2  wrongF   3.3  ?       COLLAPSE
```
