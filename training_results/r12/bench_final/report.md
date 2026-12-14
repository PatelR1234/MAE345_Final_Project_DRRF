```

### heldout: clean
checkpoint                               seen      loss    acc  turnR   same  wrong   fwdP  fwdGT    jit |  sameF wrongF   jitF |    ms   p95
r12__scr_b21t3_e12_alldata_s20           SEEN     0.753   76.6   78.3   78.1    0.2   56.9   59.0  0.114 |   77.3    0.0  0.056 |     -     -
r12__scr_b21t3_e12_alldata_s21           SEEN     0.749   76.9   77.7   77.5    0.2   57.5   59.0  0.126 |   78.1    0.0  0.056 |     -     -
r12__scr_b21t3_e12_s3                             0.984   63.3   56.7   55.9    0.8   62.6   59.0  0.122 |   58.1    0.4  0.051 |     -     -
r3__ft_comb1_e9_rob_ls2_alldata_s21      SEEN     1.147   69.7   67.4   67.2    0.2   56.1   59.0  0.175 |   73.2    0.0  0.053 |     -     -
r8__ft_comb1thr_e9_rob_ls2_s1                     1.306   62.6   53.5   53.5    0.0   60.8   59.0  0.166 |   58.8    0.0  0.041 |     -     -
r11__ftr8_exp2thr_both_e4_alldata_s21    SEEN     0.944   67.5   60.8   60.4    0.4   63.8   59.0  0.134 |   59.6    0.0  0.046 |     -     -
r11__ftall_exp2thr_both_e12_alldata_s21  SEEN     0.827   73.1   66.4   66.0    0.4   63.9   59.0  0.121 |   64.4    0.0  0.051 |     -     -
  pilot jitter 0.058. same/wrong = of pilot-turn frames, % policy turned the same/opposite way; F = flight settings (mask + EMA 0.7).

### heldout: robustness (acc / turn_same, raw network; static_hold = % frames flight would hold)
checkpoint                                        dark        bright           hue        chswap        static      scanline | lighting same   colour same   static same
r12__scr_b21t3_e12_alldata_s20            77.3 / 79.5  75.4 / 74.8  76.2 / 76.9  75.4 / 76.3  77.0 / 80.9  73.9 / 71.0 |          77.2          76.6          76.0
r12__scr_b21t3_e12_alldata_s21            76.7 / 79.1  76.4 / 76.9  77.6 / 77.5  76.0 / 77.1  77.7 / 80.3  74.2 / 69.6 |          78.0          77.3          74.9
r12__scr_b21t3_e12_s3                     64.6 / 60.4  63.6 / 59.0  63.7 / 57.3  63.5 / 56.9  64.1 / 60.6  64.7 / 56.5 |          59.7          57.1          58.6
r3__ft_comb1_e9_rob_ls2_alldata_s21       70.2 / 71.6  67.7 / 71.0  67.4 / 64.2  70.7 / 67.4  70.0 / 70.4  68.0 / 57.7 |          71.3          65.8          64.1
r8__ft_comb1thr_e9_rob_ls2_s1             62.5 / 54.5  60.0 / 53.1  61.7 / 49.5  61.8 / 50.1  63.6 / 56.9  63.1 / 49.5 |          53.8          49.8          53.2
r11__ftr8_exp2thr_both_e4_alldata_s21     67.8 / 62.4  65.6 / 63.4  67.0 / 59.2  67.4 / 60.4  67.4 / 61.2  67.0 / 52.7 |          62.9          59.8          56.9
r11__ftall_exp2thr_both_e12_alldata_s21   74.7 / 68.6  73.0 / 70.0  73.3 / 65.2  72.5 / 65.6  74.0 / 69.2  71.9 / 62.0 |          69.3          65.4          65.6
static_hold %: clean 0, dark 0, bright 0, hue 0, chswap 0, static 0, scanline 0

Ranking on heldout (not SEEN), by net correct turns = sameF - wrongF (flight settings).
  Wrong-way alone would reward a model that never turns; COLLAPSE = turns on < half the pilot's turn frames.
  r8__ft_comb1thr_e9_rob_ls2_s1            net  58.8  sameF  58.8  wrongF   0.0          
  r12__scr_b21t3_e12_s3                    net  57.7  sameF  58.1  wrongF   0.4          

### heldout_other: clean
checkpoint                               seen      loss    acc  turnR   same  wrong   fwdP  fwdGT    jit |  sameF wrongF   jitF |    ms   p95
r12__scr_b21t3_e12_alldata_s20                    0.992   66.6   69.6   67.5    2.1   56.3   55.1  0.142 |   67.0    2.2  0.055 |     -     -
r12__scr_b21t3_e12_alldata_s21                    1.013   66.2   72.0   68.6    3.4   54.8   55.1  0.158 |   68.2    3.9  0.062 |     -     -
r12__scr_b21t3_e12_s3                             1.004   67.0   71.4   69.1    2.2   55.3   55.1  0.143 |   70.5    1.5  0.060 |     -     -
r3__ft_comb1_e9_rob_ls2_alldata_s21               1.343   63.5   65.6   60.4    5.2   53.4   55.1  0.230 |   65.5    5.8  0.070 |     -     -
r8__ft_comb1thr_e9_rob_ls2_s1                     1.357   62.3   62.5   58.4    4.1   53.8   55.1  0.232 |   66.1    4.6  0.061 |     -     -
r11__ftr8_exp2thr_both_e4_alldata_s21             1.011   64.7   67.5   63.6    3.9   57.6   55.1  0.167 |   64.1    3.4  0.065 |     -     -
r11__ftall_exp2thr_both_e12_alldata_s21           1.000   65.6   69.0   65.9    3.1   56.3   55.1  0.152 |   65.8    2.4  0.060 |     -     -
  pilot jitter 0.040. same/wrong = of pilot-turn frames, % policy turned the same/opposite way; F = flight settings (mask + EMA 0.7).

### heldout_other: robustness (acc / turn_same, raw network; static_hold = % frames flight would hold)
checkpoint                                        dark        bright           hue        chswap        static      scanline | lighting same   colour same   static same
r12__scr_b21t3_e12_alldata_s20            65.2 / 66.9  67.9 / 67.5  64.7 / 64.4  66.5 / 67.9  67.2 / 65.4  65.2 / 57.2 |          67.2          66.1          61.3
r12__scr_b21t3_e12_alldata_s21            65.5 / 68.4  68.0 / 67.9  65.0 / 64.6  64.1 / 66.2  66.8 / 66.5  63.5 / 55.8 |          68.1          65.4          61.1
r12__scr_b21t3_e12_s3                     66.3 / 68.9  66.8 / 64.8  66.0 / 66.2  65.2 / 66.5  66.8 / 66.5  62.4 / 55.9 |          66.8          66.4          61.2
r3__ft_comb1_e9_rob_ls2_alldata_s21       61.1 / 63.2  63.9 / 56.4  61.3 / 59.0  62.2 / 61.6  65.0 / 57.0  60.8 / 45.8 |          59.8          60.3          51.4
r8__ft_comb1thr_e9_rob_ls2_s1             60.4 / 61.9  62.5 / 53.5  59.7 / 57.4  61.0 / 60.4  64.3 / 57.1  60.3 / 45.2 |          57.7          58.9          51.2
r11__ftr8_exp2thr_both_e4_alldata_s21     64.3 / 63.7  66.5 / 63.6  62.4 / 60.2  62.5 / 62.0  66.5 / 61.5  62.8 / 50.4 |          63.7          61.1          55.9
r11__ftall_exp2thr_both_e12_alldata_s21   64.8 / 64.9  67.9 / 68.1  64.5 / 61.8  63.3 / 63.5  66.8 / 64.9  63.7 / 54.6 |          66.5          62.6          59.8
static_hold %: clean 0, dark 0, bright 0, hue 0, chswap 0, static 0, scanline 0

Ranking on heldout_other (not SEEN), by net correct turns = sameF - wrongF (flight settings).
  Wrong-way alone would reward a model that never turns; COLLAPSE = turns on < half the pilot's turn frames.
  r12__scr_b21t3_e12_s3                    net  69.0  sameF  70.5  wrongF   1.5          
  r12__scr_b21t3_e12_alldata_s20           net  64.8  sameF  67.0  wrongF   2.2          
  r12__scr_b21t3_e12_alldata_s21           net  64.4  sameF  68.2  wrongF   3.9          
  r11__ftall_exp2thr_both_e12_alldata_s21  net  63.4  sameF  65.8  wrongF   2.4          
  r8__ft_comb1thr_e9_rob_ls2_s1            net  61.5  sameF  66.1  wrongF   4.6          
  r11__ftr8_exp2thr_both_e4_alldata_s21    net  60.8  sameF  64.1  wrongF   3.4          
  r3__ft_comb1_e9_rob_ls2_alldata_s21      net  59.8  sameF  65.5  wrongF   5.8          

### heldout_third: clean
checkpoint                               seen      loss    acc  turnR   same  wrong   fwdP  fwdGT    jit |  sameF wrongF   jitF |    ms   p95
r12__scr_b21t3_e12_alldata_s20                    0.864   71.3   70.4   69.9    0.5   59.7   63.9  0.129 |   68.2    0.2  0.059 |     -     -
r12__scr_b21t3_e12_alldata_s21                    0.865   72.1   71.2   70.7    0.5   59.9   63.9  0.131 |   68.6    0.2  0.060 |     -     -
r12__scr_b21t3_e12_s3                             1.073   58.5   65.6   60.4    5.2   53.1   63.9  0.162 |   60.9    5.5  0.065 |     -     -
r3__ft_comb1_e9_rob_ls2_alldata_s21               1.506   48.7   63.4   56.4    7.0   42.4   63.9  0.305 |   56.6    9.5  0.093 |     -     -
r8__ft_comb1thr_e9_rob_ls2_s1            in-dist  1.390   54.6   70.2   65.6    4.7   44.6   63.9  0.227 |   68.6    6.2  0.075 |     -     -
r11__ftr8_exp2thr_both_e4_alldata_s21    SEEN     1.006   64.0   65.4   61.6    3.8   58.1   63.9  0.171 |   62.2    3.3  0.077 |     -     -
r11__ftall_exp2thr_both_e12_alldata_s21  SEEN     0.950   66.7   70.0   68.6    1.5   56.7   63.9  0.160 |   68.7    0.3  0.062 |     -     -
  pilot jitter 0.113. same/wrong = of pilot-turn frames, % policy turned the same/opposite way; F = flight settings (mask + EMA 0.7).

### heldout_third: robustness (acc / turn_same, raw network; static_hold = % frames flight would hold)
checkpoint                                        dark        bright           hue        chswap        static      scanline | lighting same   colour same   static same
r12__scr_b21t3_e12_alldata_s20            72.1 / 72.5  68.8 / 70.2  69.5 / 73.7  70.1 / 72.4  70.0 / 71.5  68.6 / 67.1 |          71.4          73.0          69.3
r12__scr_b21t3_e12_alldata_s21            72.0 / 71.9  68.3 / 69.6  69.1 / 73.9  70.3 / 72.9  68.9 / 71.2  69.4 / 66.2 |          70.7          73.4          68.7
r12__scr_b21t3_e12_s3                     58.7 / 63.1  59.1 / 61.9  56.8 / 63.4  56.3 / 63.4  61.2 / 64.6  61.8 / 61.1 |          62.5          63.4          62.8
r3__ft_comb1_e9_rob_ls2_alldata_s21       47.3 / 60.2  53.7 / 53.7  47.3 / 59.1  46.7 / 59.1  53.2 / 58.2  54.4 / 51.6 |          57.0          59.1          54.9
r8__ft_comb1thr_e9_rob_ls2_s1             55.0 / 69.4  55.0 / 60.2  49.9 / 67.4  50.5 / 69.2  57.7 / 64.9  57.8 / 61.1 |          64.8          68.3          63.0
r11__ftr8_exp2thr_both_e4_alldata_s21     63.3 / 63.1  61.5 / 59.4  61.6 / 65.9  61.4 / 66.1  64.7 / 59.2  65.0 / 54.4 |          61.2          66.0          56.8
r11__ftall_exp2thr_both_e12_alldata_s21   66.3 / 70.4  64.2 / 66.1  64.8 / 70.2  65.3 / 71.5  66.5 / 65.6  66.0 / 60.7 |          68.2          70.9          63.1
static_hold %: clean 0, dark 0, bright 0, hue 0, chswap 0, static 0, scanline 0

Ranking on heldout_third (not SEEN), by net correct turns = sameF - wrongF (flight settings).
  Wrong-way alone would reward a model that never turns; COLLAPSE = turns on < half the pilot's turn frames.
  r12__scr_b21t3_e12_alldata_s21           net  68.4  sameF  68.6  wrongF   0.2          
  r12__scr_b21t3_e12_alldata_s20           net  68.1  sameF  68.2  wrongF   0.2          
  r8__ft_comb1thr_e9_rob_ls2_s1            net  62.4  sameF  68.6  wrongF   6.2  in-dist 
  r12__scr_b21t3_e12_s3                    net  55.4  sameF  60.9  wrongF   5.5          
  r3__ft_comb1_e9_rob_ls2_alldata_s21      net  47.1  sameF  56.6  wrongF   9.5          

### heldout_expert: clean
checkpoint                               seen      loss    acc  turnR   same  wrong   fwdP  fwdGT    jit |  sameF wrongF   jitF |    ms   p95
r12__scr_b21t3_e12_alldata_s20           ?        1.052   64.2   69.4   68.2    1.2   55.8   61.8  0.184 |   66.1    0.0  0.101 |     -     -
r12__scr_b21t3_e12_alldata_s21           ?        1.056   62.9   69.0   69.0    0.0   54.9   61.8  0.180 |   65.3    0.0  0.114 |     -     -
r12__scr_b21t3_e12_s3                    ?        1.183   57.3   58.3   56.2    2.1   57.9   61.8  0.212 |   49.2    0.4  0.098 |     -     -
r3__ft_comb1_e9_rob_ls2_alldata_s21      ?        1.577   49.1   45.0   42.6    2.5   56.6   61.8  0.294 |   44.2    3.3  0.089 |     -     -
r8__ft_comb1thr_e9_rob_ls2_s1            ?        1.564   50.0   43.4   42.6    0.8   58.7   61.8  0.263 |   45.9    0.0  0.076 |     -     -
r11__ftr8_exp2thr_both_e4_alldata_s21    ?        1.081   61.0   60.3   59.9    0.4   59.1   61.8  0.190 |   54.1    0.0  0.092 |     -     -
r11__ftall_exp2thr_both_e12_alldata_s21  ?        0.938   68.6   76.4   75.6    0.8   54.3   61.8  0.177 |   70.2    0.0  0.092 |     -     -
  pilot jitter 0.101. same/wrong = of pilot-turn frames, % policy turned the same/opposite way; F = flight settings (mask + EMA 0.7).

### heldout_expert: robustness (acc / turn_same, raw network; static_hold = % frames flight would hold)
checkpoint                                        dark        bright           hue        chswap        static      scanline | lighting same   colour same   static same
r12__scr_b21t3_e12_alldata_s20            63.6 / 69.8  61.5 / 64.9  63.2 / 62.0  64.7 / 66.1  63.7 / 71.1  66.6 / 59.9 |          67.4          64.0          65.5
r12__scr_b21t3_e12_alldata_s21            63.2 / 68.2  61.0 / 64.9  62.9 / 58.7  63.1 / 66.1  64.8 / 69.8  65.8 / 57.9 |          66.5          62.4          63.8
r12__scr_b21t3_e12_s3                     55.7 / 55.8  55.2 / 54.5  56.5 / 53.3  57.7 / 54.1  58.0 / 56.2  58.4 / 50.8 |          55.2          53.7          53.5
r3__ft_comb1_e9_rob_ls2_alldata_s21       44.6 / 43.4  48.6 / 44.6  50.0 / 41.3  49.8 / 43.0  49.5 / 43.0  55.0 / 35.5 |          44.0          42.1          39.3
r8__ft_comb1thr_e9_rob_ls2_s1             47.2 / 43.0  49.5 / 40.5  49.8 / 39.7  51.4 / 40.9  51.4 / 40.9  54.1 / 33.1 |          41.7          40.3          37.0
r11__ftr8_exp2thr_both_e4_alldata_s21     60.7 / 61.2  58.2 / 55.8  61.7 / 55.4  60.1 / 55.8  61.8 / 57.0  65.8 / 47.1 |          58.5          55.6          52.1
r11__ftall_exp2thr_both_e12_alldata_s21   69.1 / 74.0  67.7 / 73.6  68.5 / 72.7  68.8 / 71.9  67.7 / 74.8  67.8 / 63.6 |          73.8          72.3          69.2
static_hold %: clean 0, dark 0, bright 0, hue 0, chswap 0, static 0, scanline 0

Ranking on heldout_expert (not SEEN), by net correct turns = sameF - wrongF (flight settings).
  Wrong-way alone would reward a model that never turns; COLLAPSE = turns on < half the pilot's turn frames.
  r11__ftall_exp2thr_both_e12_alldata_s21  net  70.2  sameF  70.2  wrongF   0.0  ?       
  r12__scr_b21t3_e12_alldata_s20           net  66.1  sameF  66.1  wrongF   0.0  ?       
  r12__scr_b21t3_e12_alldata_s21           net  65.3  sameF  65.3  wrongF   0.0  ?       
  r11__ftr8_exp2thr_both_e4_alldata_s21    net  54.1  sameF  54.1  wrongF   0.0  ?       
  r12__scr_b21t3_e12_s3                    net  48.8  sameF  49.2  wrongF   0.4  ?       COLLAPSE
  r8__ft_comb1thr_e9_rob_ls2_s1            net  45.9  sameF  45.9  wrongF   0.0  ?       COLLAPSE
  r3__ft_comb1_e9_rob_ls2_alldata_s21      net  40.9  sameF  44.2  wrongF   3.3  ?       COLLAPSE
```
