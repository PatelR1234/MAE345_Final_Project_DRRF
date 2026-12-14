```

### heldout: clean
checkpoint                               seen      loss    acc  turnR   same  wrong   fwdP  fwdGT    jit |  sameF wrongF   jitF |    ms   p95
r11__ftall_exp2thr_both_e12_alldata_s20  SEEN     0.836   72.5   69.2   68.8    0.4   61.8   59.0  0.134 |   66.8    0.0  0.048 |  14.9  18.6
r11__ftall_exp2thr_both_e12_alldata_s21  SEEN     0.827   73.1   66.4   66.0    0.4   63.9   59.0  0.121 |   64.4    0.0  0.051 |  16.0  18.3
r11__ftr8_exp2thr_both_e4_alldata_s20    SEEN     0.950   67.0   60.2   60.0    0.2   63.6   59.0  0.129 |   59.0    0.0  0.045 |  16.1  21.3
r11__ftr8_exp2thr_both_e4_alldata_s21    SEEN     0.944   67.5   60.8   60.4    0.4   63.8   59.0  0.134 |   59.6    0.0  0.046 |  16.2  20.3
r8__ft_comb1thr_e9_rob_ls2_s1                     1.306   62.6   53.5   53.5    0.0   60.8   59.0  0.166 |   58.8    0.0  0.041 |  22.4  27.9
r3__ft_comb1_e9_rob_ls2_alldata_s21      SEEN     1.147   69.7   67.4   67.2    0.2   56.1   59.0  0.175 |   73.2    0.0  0.053 |  23.2  29.4
r10__ftr3_exp2_e4_alldata_s21            SEEN     0.861   71.7   69.6   69.2    0.4   60.6   59.0  0.129 |   70.4    0.0  0.056 |  23.2  26.6
  pilot jitter 0.058. same/wrong = of pilot-turn frames, % policy turned the same/opposite way; F = flight settings (mask + EMA 0.7).

### heldout: robustness (acc / turn_same, raw network; static_hold = % frames flight would hold)
checkpoint                                        dark        bright           hue        chswap        static      scanline | lighting same   colour same   static same
r11__ftall_exp2thr_both_e12_alldata_s20   73.9 / 70.0  72.5 / 70.0  72.8 / 67.6  72.5 / 68.2  73.6 / 69.4  71.6 / 62.8 |          70.0          67.9          66.1
r11__ftall_exp2thr_both_e12_alldata_s21   74.7 / 68.6  73.0 / 70.0  73.3 / 65.2  72.5 / 65.6  74.0 / 69.2  71.9 / 62.0 |          69.3          65.4          65.6
r11__ftr8_exp2thr_both_e4_alldata_s20     66.5 / 60.8  64.2 / 63.2  67.1 / 57.5  67.0 / 58.1  67.2 / 60.0  67.1 / 52.3 |          62.0          57.8          56.1
r11__ftr8_exp2thr_both_e4_alldata_s21     67.8 / 62.4  65.6 / 63.4  67.0 / 59.2  67.4 / 60.4  67.4 / 61.2  67.0 / 52.7 |          62.9          59.8          56.9
r8__ft_comb1thr_e9_rob_ls2_s1             62.5 / 54.5  60.0 / 53.1  61.7 / 49.5  61.8 / 50.1  63.6 / 56.9  63.1 / 49.5 |          53.8          49.8          53.2
r3__ft_comb1_e9_rob_ls2_alldata_s21       70.2 / 71.6  67.7 / 71.0  67.4 / 64.2  70.7 / 67.4  70.0 / 70.4  68.0 / 57.7 |          71.3          65.8          64.1
r10__ftr3_exp2_e4_alldata_s21             71.6 / 71.6  68.7 / 70.6  68.9 / 68.0  70.3 / 69.0  72.7 / 69.2  71.1 / 59.8 |          71.1          68.5          64.5
static_hold %: clean 0, dark 0, bright 0, hue 0, chswap 0, static 0, scanline 0

Ranking on heldout (not SEEN), by net correct turns = sameF - wrongF (flight settings).
  Wrong-way alone would reward a model that never turns; COLLAPSE = turns on < half the pilot's turn frames.
  r8__ft_comb1thr_e9_rob_ls2_s1            net  58.8  sameF  58.8  wrongF   0.0          

### heldout_other: clean
checkpoint                               seen      loss    acc  turnR   same  wrong   fwdP  fwdGT    jit |  sameF wrongF   jitF |    ms   p95
r11__ftall_exp2thr_both_e12_alldata_s20           0.994   66.7   70.1   66.0    4.1   56.6   55.1  0.166 |   66.1    3.1  0.064 |  14.9  18.6
r11__ftall_exp2thr_both_e12_alldata_s21           1.000   65.6   69.0   65.9    3.1   56.3   55.1  0.152 |   65.8    2.4  0.060 |  16.0  18.3
r11__ftr8_exp2thr_both_e4_alldata_s20             1.019   64.0   68.9   64.4    4.5   56.2   55.1  0.176 |   64.4    4.5  0.073 |  16.1  21.3
r11__ftr8_exp2thr_both_e4_alldata_s21             1.011   64.7   67.5   63.6    3.9   57.6   55.1  0.167 |   64.1    3.4  0.065 |  16.2  20.3
r8__ft_comb1thr_e9_rob_ls2_s1                     1.357   62.3   62.5   58.4    4.1   53.8   55.1  0.232 |   66.1    4.6  0.061 |  22.4  27.9
r3__ft_comb1_e9_rob_ls2_alldata_s21               1.343   63.5   65.6   60.4    5.2   53.4   55.1  0.230 |   65.5    5.8  0.070 |  23.2  29.4
r10__ftr3_exp2_e4_alldata_s21                     1.003   65.5   66.9   62.6    4.2   57.5   55.1  0.170 |   61.8    3.1  0.067 |  23.2  26.6
  pilot jitter 0.040. same/wrong = of pilot-turn frames, % policy turned the same/opposite way; F = flight settings (mask + EMA 0.7).

### heldout_other: robustness (acc / turn_same, raw network; static_hold = % frames flight would hold)
checkpoint                                        dark        bright           hue        chswap        static      scanline | lighting same   colour same   static same
r11__ftall_exp2thr_both_e12_alldata_s20   64.8 / 64.6  68.2 / 68.0  65.1 / 60.4  64.0 / 63.1  67.1 / 66.0  63.5 / 55.1 |          66.3          61.8          60.6
r11__ftall_exp2thr_both_e12_alldata_s21   64.8 / 64.9  67.9 / 68.1  64.5 / 61.8  63.3 / 63.5  66.8 / 64.9  63.7 / 54.6 |          66.5          62.6          59.8
r11__ftr8_exp2thr_both_e4_alldata_s20     63.6 / 64.5  66.1 / 64.6  62.5 / 60.1  62.6 / 61.8  65.8 / 60.6  62.9 / 51.6 |          64.6          60.9          56.1
r11__ftr8_exp2thr_both_e4_alldata_s21     64.3 / 63.7  66.5 / 63.6  62.4 / 60.2  62.5 / 62.0  66.5 / 61.5  62.8 / 50.4 |          63.7          61.1          55.9
r8__ft_comb1thr_e9_rob_ls2_s1             60.4 / 61.9  62.5 / 53.5  59.7 / 57.4  61.0 / 60.4  64.3 / 57.1  60.3 / 45.2 |          57.7          58.9          51.2
r3__ft_comb1_e9_rob_ls2_alldata_s21       61.1 / 63.2  63.9 / 56.4  61.3 / 59.0  62.2 / 61.6  65.0 / 57.0  60.8 / 45.8 |          59.8          60.3          51.4
r10__ftr3_exp2_e4_alldata_s21             63.9 / 63.0  67.8 / 62.6  62.8 / 59.5  62.5 / 61.9  66.2 / 57.4  63.3 / 50.0 |          62.8          60.7          53.7
static_hold %: clean 0, dark 0, bright 0, hue 0, chswap 0, static 0, scanline 0

Ranking on heldout_other (not SEEN), by net correct turns = sameF - wrongF (flight settings).
  Wrong-way alone would reward a model that never turns; COLLAPSE = turns on < half the pilot's turn frames.
  r11__ftall_exp2thr_both_e12_alldata_s21  net  63.4  sameF  65.8  wrongF   2.4          
  r11__ftall_exp2thr_both_e12_alldata_s20  net  63.0  sameF  66.1  wrongF   3.1          
  r8__ft_comb1thr_e9_rob_ls2_s1            net  61.5  sameF  66.1  wrongF   4.6          
  r11__ftr8_exp2thr_both_e4_alldata_s21    net  60.8  sameF  64.1  wrongF   3.4          
  r11__ftr8_exp2thr_both_e4_alldata_s20    net  59.9  sameF  64.4  wrongF   4.5          
  r3__ft_comb1_e9_rob_ls2_alldata_s21      net  59.8  sameF  65.5  wrongF   5.8          
  r10__ftr3_exp2_e4_alldata_s21            net  58.6  sameF  61.8  wrongF   3.1          

### heldout_third: clean
checkpoint                               seen      loss    acc  turnR   same  wrong   fwdP  fwdGT    jit |  sameF wrongF   jitF |    ms   p95
r11__ftall_exp2thr_both_e12_alldata_s20  SEEN     0.940   67.4   66.9   65.2    1.7   59.6   63.9  0.157 |   66.1    0.3  0.059 |  14.9  18.6
r11__ftall_exp2thr_both_e12_alldata_s21  SEEN     0.950   66.7   70.0   68.6    1.5   56.7   63.9  0.160 |   68.7    0.3  0.062 |  16.0  18.3
r11__ftr8_exp2thr_both_e4_alldata_s20    SEEN     1.003   64.3   64.1   60.2    3.8   59.5   63.9  0.165 |   61.6    3.3  0.081 |  16.1  21.3
r11__ftr8_exp2thr_both_e4_alldata_s21    SEEN     1.006   64.0   65.4   61.6    3.8   58.1   63.9  0.171 |   62.2    3.3  0.077 |  16.2  20.3
r8__ft_comb1thr_e9_rob_ls2_s1            in-dist  1.390   54.6   70.2   65.6    4.7   44.6   63.9  0.227 |   68.6    6.2  0.075 |  22.4  27.9
r3__ft_comb1_e9_rob_ls2_alldata_s21               1.506   48.7   63.4   56.4    7.0   42.4   63.9  0.305 |   56.6    9.5  0.093 |  23.2  29.4
r10__ftr3_exp2_e4_alldata_s21                     1.182   55.4   59.2   49.4    9.8   55.3   63.9  0.220 |   49.1   10.0  0.077 |  23.2  26.6
  pilot jitter 0.113. same/wrong = of pilot-turn frames, % policy turned the same/opposite way; F = flight settings (mask + EMA 0.7).

### heldout_third: robustness (acc / turn_same, raw network; static_hold = % frames flight would hold)
checkpoint                                        dark        bright           hue        chswap        static      scanline | lighting same   colour same   static same
r11__ftall_exp2thr_both_e12_alldata_s20   66.6 / 66.9  65.3 / 63.4  65.3 / 68.6  66.2 / 67.9  67.0 / 63.2  65.9 / 61.1 |          65.1          68.2          62.1
r11__ftall_exp2thr_both_e12_alldata_s21   66.3 / 70.4  64.2 / 66.1  64.8 / 70.2  65.3 / 71.5  66.5 / 65.6  66.0 / 60.7 |          68.2          70.9          63.1
r11__ftr8_exp2thr_both_e4_alldata_s20     64.5 / 62.4  62.3 / 59.7  62.9 / 63.9  62.0 / 65.6  65.3 / 57.4  65.7 / 52.6 |          61.1          64.7          55.0
r11__ftr8_exp2thr_both_e4_alldata_s21     63.3 / 63.1  61.5 / 59.4  61.6 / 65.9  61.4 / 66.1  64.7 / 59.2  65.0 / 54.4 |          61.2          66.0          56.8
r8__ft_comb1thr_e9_rob_ls2_s1             55.0 / 69.4  55.0 / 60.2  49.9 / 67.4  50.5 / 69.2  57.7 / 64.9  57.8 / 61.1 |          64.8          68.3          63.0
r3__ft_comb1_e9_rob_ls2_alldata_s21       47.3 / 60.2  53.7 / 53.7  47.3 / 59.1  46.7 / 59.1  53.2 / 58.2  54.4 / 51.6 |          57.0          59.1          54.9
r10__ftr3_exp2_e4_alldata_s21             52.8 / 51.2  56.2 / 49.1  53.5 / 53.6  52.9 / 52.6  58.8 / 48.1  60.5 / 44.6 |          50.2          53.1          46.3
static_hold %: clean 0, dark 0, bright 0, hue 0, chswap 0, static 0, scanline 0

Ranking on heldout_third (not SEEN), by net correct turns = sameF - wrongF (flight settings).
  Wrong-way alone would reward a model that never turns; COLLAPSE = turns on < half the pilot's turn frames.
  r8__ft_comb1thr_e9_rob_ls2_s1            net  62.4  sameF  68.6  wrongF   6.2  in-dist 
  r3__ft_comb1_e9_rob_ls2_alldata_s21      net  47.1  sameF  56.6  wrongF   9.5          
  r10__ftr3_exp2_e4_alldata_s21            net  39.1  sameF  49.1  wrongF  10.0          

### heldout_expert: clean
checkpoint                               seen      loss    acc  turnR   same  wrong   fwdP  fwdGT    jit |  sameF wrongF   jitF |    ms   p95
r11__ftall_exp2thr_both_e12_alldata_s20  ?        0.928   69.1   73.1   73.1    0.0   55.8   61.8  0.165 |   69.0    0.0  0.089 |  14.9  18.6
r11__ftall_exp2thr_both_e12_alldata_s21  ?        0.938   68.6   76.4   75.6    0.8   54.3   61.8  0.177 |   70.2    0.0  0.092 |  16.0  18.3
r11__ftr8_exp2thr_both_e4_alldata_s20    ?        1.087   61.4   59.1   59.1    0.0   60.4   61.8  0.180 |   56.6    0.0  0.101 |  16.1  21.3
r11__ftr8_exp2thr_both_e4_alldata_s21    ?        1.081   61.0   60.3   59.9    0.4   59.1   61.8  0.190 |   54.1    0.0  0.092 |  16.2  20.3
r8__ft_comb1thr_e9_rob_ls2_s1            ?        1.564   50.0   43.4   42.6    0.8   58.7   61.8  0.263 |   45.9    0.0  0.076 |  22.4  27.9
r3__ft_comb1_e9_rob_ls2_alldata_s21      ?        1.577   49.1   45.0   42.6    2.5   56.6   61.8  0.294 |   44.2    3.3  0.089 |  23.2  29.4
r10__ftr3_exp2_e4_alldata_s21            ?        1.058   62.6   59.9   59.5    0.4   60.6   61.8  0.177 |   55.4    0.0  0.079 |  23.2  26.6
  pilot jitter 0.101. same/wrong = of pilot-turn frames, % policy turned the same/opposite way; F = flight settings (mask + EMA 0.7).

### heldout_expert: robustness (acc / turn_same, raw network; static_hold = % frames flight would hold)
checkpoint                                        dark        bright           hue        chswap        static      scanline | lighting same   colour same   static same
r11__ftall_exp2thr_both_e12_alldata_s20   69.9 / 73.6  67.4 / 72.7  68.5 / 68.2  68.3 / 70.7  67.8 / 74.8  66.9 / 66.5 |          73.1          69.4          70.7
r11__ftall_exp2thr_both_e12_alldata_s21   69.1 / 74.0  67.7 / 73.6  68.5 / 72.7  68.8 / 71.9  67.7 / 74.8  67.8 / 63.6 |          73.8          72.3          69.2
r11__ftr8_exp2thr_both_e4_alldata_s20     62.1 / 61.2  60.1 / 57.9  61.7 / 56.2  60.7 / 56.6  62.0 / 56.6  65.6 / 49.2 |          59.5          56.4          52.9
r11__ftr8_exp2thr_both_e4_alldata_s21     60.7 / 61.2  58.2 / 55.8  61.7 / 55.4  60.1 / 55.8  61.8 / 57.0  65.8 / 47.1 |          58.5          55.6          52.1
r8__ft_comb1thr_e9_rob_ls2_s1             47.2 / 43.0  49.5 / 40.5  49.8 / 39.7  51.4 / 40.9  51.4 / 40.9  54.1 / 33.1 |          41.7          40.3          37.0
r3__ft_comb1_e9_rob_ls2_alldata_s21       44.6 / 43.4  48.6 / 44.6  50.0 / 41.3  49.8 / 43.0  49.5 / 43.0  55.0 / 35.5 |          44.0          42.1          39.3
r10__ftr3_exp2_e4_alldata_s21             63.2 / 63.2  60.7 / 58.3  61.7 / 55.4  62.8 / 56.6  62.5 / 55.4  66.7 / 47.9 |          60.7          56.0          51.7
static_hold %: clean 0, dark 0, bright 0, hue 0, chswap 0, static 0, scanline 0

Ranking on heldout_expert (not SEEN), by net correct turns = sameF - wrongF (flight settings).
  Wrong-way alone would reward a model that never turns; COLLAPSE = turns on < half the pilot's turn frames.
  r11__ftall_exp2thr_both_e12_alldata_s21  net  70.2  sameF  70.2  wrongF   0.0  ?       
  r11__ftall_exp2thr_both_e12_alldata_s20  net  69.0  sameF  69.0  wrongF   0.0  ?       
  r11__ftr8_exp2thr_both_e4_alldata_s20    net  56.6  sameF  56.6  wrongF   0.0  ?       
  r10__ftr3_exp2_e4_alldata_s21            net  55.4  sameF  55.4  wrongF   0.0  ?       
  r11__ftr8_exp2thr_both_e4_alldata_s21    net  54.1  sameF  54.1  wrongF   0.0  ?       
  r8__ft_comb1thr_e9_rob_ls2_s1            net  45.9  sameF  45.9  wrongF   0.0  ?       COLLAPSE
  r3__ft_comb1_e9_rob_ls2_alldata_s21      net  40.9  sameF  44.2  wrongF   3.3  ?       COLLAPSE
```
