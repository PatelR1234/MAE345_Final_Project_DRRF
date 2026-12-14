```

### heldout: clean
checkpoint                           seen      loss    acc  turnR   same  wrong   fwdP  fwdGT    jit |  sameF wrongF   jitF |    ms   p95
r10__ftall_exp2_e9_s0                         0.973   65.3   52.9   52.5    0.4   67.2   59.0  0.101 |   53.1    0.0  0.036 |  17.4  21.7
r10__ftall_exp2_e9_s1                         0.988   64.2   53.3   52.9    0.4   65.8   59.0  0.116 |   53.9    0.0  0.038 |  16.6  20.2
r10__ftall_exp2_e9_s2                         0.997   64.0   53.3   52.9    0.4   66.1   59.0  0.096 |   54.1    0.0  0.041 |  18.4  22.3
r10__ftall_exp2_e9_s3                         0.992   64.3   53.7   53.3    0.4   65.9   59.0  0.088 |   54.3    0.0  0.036 |  18.2  21.5
r10__ftr3_exp2_e4_s0                          0.900   68.8   63.8   63.6    0.2   62.4   59.0  0.131 |   63.8    0.0  0.050 |  17.8  22.8
r10__ftr3_exp2_e4_s1                          0.903   68.8   64.6   64.4    0.2   61.7   59.0  0.141 |   65.4    0.0  0.053 |  18.3  22.6
r10__ftr3_exp2_e4_s2                          0.914   67.8   65.2   65.0    0.2   60.5   59.0  0.141 |   66.0    0.0  0.053 |  18.8  23.2
r10__ftr3_exp2_e4_s3                          0.916   68.0   65.8   65.6    0.2   60.4   59.0  0.132 |   65.6    0.0  0.063 |  18.0  22.6
r10__ftr3_exp3_e4_s0                          0.912   67.6   63.4   63.2    0.2   61.7   59.0  0.139 |   62.4    0.0  0.046 |  16.9  21.6
r10__ftr3_exp3_e4_s1                          0.914   67.6   62.2   62.0    0.2   62.7   59.0  0.134 |   61.0    0.0  0.053 |  17.0  20.8
r10__ftr3_exp3_e4_s2                          0.919   67.3   63.4   63.2    0.2   61.3   59.0  0.152 |   62.4    0.0  0.058 |  17.3  20.3
r10__ftr3_exp3_e4_s3                          0.913   67.9   63.2   62.8    0.4   62.4   59.0  0.129 |   62.4    0.0  0.051 |  17.7  22.1
r3__ft_comb1_e9_rob_ls2_alldata_s21  SEEN     1.147   69.7   67.4   67.2    0.2   56.1   59.0  0.175 |   73.2    0.0  0.053 |  16.6  21.6
r3__ft_comb1_e9_rob_ls2_s0                    1.305   61.7   55.3   55.1    0.2   59.8   59.0  0.128 |   59.0    0.0  0.040 |  17.0  21.9
r3__ft_comb1_e9_rob_ls2_s2                    1.304   62.2   54.3   54.1    0.2   60.3   59.0  0.172 |   59.2    0.0  0.038 |  17.3  24.3
  pilot jitter 0.058. same/wrong = of pilot-turn frames, % policy turned the same/opposite way; F = flight settings (mask + EMA 0.7).

### heldout: robustness (acc / turn_same, raw network; static_hold = % frames flight would hold)
checkpoint                                    dark        bright           hue        chswap        static      scanline | lighting same   colour same   static same
r10__ftall_exp2_e9_s0                 65.4 / 54.3  63.6 / 55.3  63.7 / 50.3  63.1 / 50.1  66.4 / 55.7  65.7 / 49.9 |          54.8          50.2          52.8
r10__ftall_exp2_e9_s1                 64.5 / 55.7  63.4 / 55.3  63.6 / 52.5  63.0 / 53.1  65.3 / 54.5  66.1 / 49.5 |          55.5          52.8          52.0
r10__ftall_exp2_e9_s2                 64.9 / 55.5  62.3 / 54.7  63.8 / 51.5  62.2 / 50.3  65.2 / 55.5  65.0 / 49.1 |          55.1          50.9          52.3
r10__ftall_exp2_e9_s3                 64.5 / 55.3  63.6 / 56.3  63.6 / 52.9  63.3 / 51.1  65.2 / 55.1  65.0 / 49.1 |          55.8          52.0          52.1
r10__ftr3_exp2_e4_s0                  67.9 / 64.4  66.4 / 66.6  66.4 / 60.6  68.5 / 62.2  69.1 / 62.6  68.2 / 53.9 |          65.5          61.4          58.2
r10__ftr3_exp2_e4_s1                  68.0 / 66.2  66.3 / 66.4  66.3 / 61.6  68.0 / 63.6  69.2 / 64.2  67.9 / 53.9 |          66.3          62.6          59.1
r10__ftr3_exp2_e4_s2                  67.4 / 66.2  65.0 / 68.0  66.2 / 61.4  67.2 / 63.0  68.7 / 64.6  67.3 / 56.3 |          67.1          62.2          60.5
r10__ftr3_exp2_e4_s3                  67.4 / 66.6  65.2 / 68.0  65.2 / 59.6  67.2 / 63.8  69.0 / 64.8  68.0 / 55.3 |          67.3          61.7          60.1
r10__ftr3_exp3_e4_s0                  67.0 / 64.8  65.0 / 65.2  66.3 / 59.2  67.9 / 61.6  69.2 / 62.6  68.1 / 54.1 |          65.0          60.4          58.4
r10__ftr3_exp3_e4_s1                  66.5 / 62.0  65.3 / 65.6  66.2 / 57.3  67.5 / 61.6  68.7 / 60.8  67.5 / 52.7 |          63.8          59.5          56.7
r10__ftr3_exp3_e4_s2                  67.2 / 63.8  65.6 / 67.0  65.9 / 58.6  67.4 / 61.0  67.4 / 62.4  66.8 / 54.3 |          65.4          59.8          58.4
r10__ftr3_exp3_e4_s3                  66.6 / 63.8  66.0 / 65.0  65.3 / 58.4  67.7 / 62.2  67.8 / 61.2  67.8 / 54.3 |          64.4          60.3          57.7
r3__ft_comb1_e9_rob_ls2_alldata_s21   70.2 / 71.6  67.7 / 71.0  67.4 / 64.2  70.7 / 67.4  70.0 / 70.4  68.0 / 57.7 |          71.3          65.8          64.1
r3__ft_comb1_e9_rob_ls2_s0            62.3 / 55.7  60.4 / 58.4  61.0 / 53.3  60.7 / 53.7  62.9 / 58.4  63.0 / 50.3 |          57.0          53.5          54.3
r3__ft_comb1_e9_rob_ls2_s2            62.2 / 55.7  60.3 / 57.9  60.5 / 53.5  61.2 / 52.3  63.7 / 60.0  63.4 / 51.1 |          56.8          52.9          55.5
static_hold %: clean 0, dark 0, bright 0, hue 0, chswap 0, static 0, scanline 0

Ranking on heldout (not SEEN), by net correct turns = sameF - wrongF (flight settings).
  Wrong-way alone would reward a model that never turns; COLLAPSE = turns on < half the pilot's turn frames.
  r10__ftr3_exp2_e4_s2                 net  66.0  sameF  66.0  wrongF   0.0          
  r10__ftr3_exp2_e4_s3                 net  65.6  sameF  65.6  wrongF   0.0          
  r10__ftr3_exp2_e4_s1                 net  65.4  sameF  65.4  wrongF   0.0          
  r10__ftr3_exp2_e4_s0                 net  63.8  sameF  63.8  wrongF   0.0          
  r10__ftr3_exp3_e4_s0                 net  62.4  sameF  62.4  wrongF   0.0          
  r10__ftr3_exp3_e4_s2                 net  62.4  sameF  62.4  wrongF   0.0          
  r10__ftr3_exp3_e4_s3                 net  62.4  sameF  62.4  wrongF   0.0          
  r10__ftr3_exp3_e4_s1                 net  61.0  sameF  61.0  wrongF   0.0          
  r3__ft_comb1_e9_rob_ls2_s2           net  59.2  sameF  59.2  wrongF   0.0          
  r3__ft_comb1_e9_rob_ls2_s0           net  59.0  sameF  59.0  wrongF   0.0          
  r10__ftall_exp2_e9_s3                net  54.3  sameF  54.3  wrongF   0.0          
  r10__ftall_exp2_e9_s2                net  54.1  sameF  54.1  wrongF   0.0          
  r10__ftall_exp2_e9_s1                net  53.9  sameF  53.9  wrongF   0.0          
  r10__ftall_exp2_e9_s0                net  53.1  sameF  53.1  wrongF   0.0          

### heldout_other: clean
checkpoint                           seen      loss    acc  turnR   same  wrong   fwdP  fwdGT    jit |  sameF wrongF   jitF |    ms   p95
r10__ftall_exp2_e9_s0                         0.996   66.3   67.6   64.2    3.4   58.3   55.1  0.149 |   64.4    3.0  0.059 |  17.4  21.7
r10__ftall_exp2_e9_s1                         1.023   64.6   69.5   65.2    4.2   56.0   55.1  0.154 |   65.0    3.5  0.064 |  16.6  20.2
r10__ftall_exp2_e9_s2                         1.012   64.7   68.9   65.2    3.6   56.6   55.1  0.169 |   65.4    3.0  0.058 |  18.4  22.3
r10__ftall_exp2_e9_s3                         1.026   64.3   67.5   63.1    4.4   57.9   55.1  0.155 |   63.9    3.5  0.062 |  18.2  21.5
r10__ftr3_exp2_e4_s0                          1.010   63.7   67.4   63.4    4.0   56.7   55.1  0.178 |   63.5    3.4  0.074 |  17.8  22.8
r10__ftr3_exp2_e4_s1                          1.008   64.4   68.1   63.6    4.5   56.2   55.1  0.186 |   63.5    3.9  0.071 |  18.3  22.6
r10__ftr3_exp2_e4_s2                          1.011   63.9   68.9   65.2    3.6   55.4   55.1  0.178 |   65.4    2.8  0.072 |  18.8  23.2
r10__ftr3_exp2_e4_s3                          1.018   63.8   68.1   63.7    4.4   56.4   55.1  0.188 |   63.6    4.1  0.083 |  18.0  22.6
r10__ftr3_exp3_e4_s0                          1.009   63.7   68.5   64.2    4.2   55.5   55.1  0.170 |   64.8    4.2  0.078 |  16.9  21.6
r10__ftr3_exp3_e4_s1                          1.006   63.1   66.5   62.7    3.8   56.6   55.1  0.160 |   62.9    2.9  0.074 |  17.0  20.8
r10__ftr3_exp3_e4_s2                          1.014   63.4   67.9   63.1    4.8   56.4   55.1  0.180 |   64.0    4.2  0.075 |  17.3  20.3
r10__ftr3_exp3_e4_s3                          1.006   63.7   66.6   63.0    3.6   56.8   55.1  0.159 |   63.5    2.9  0.065 |  17.7  22.1
r3__ft_comb1_e9_rob_ls2_alldata_s21           1.343   63.5   65.6   60.4    5.2   53.4   55.1  0.230 |   65.5    5.8  0.070 |  16.6  21.6
r3__ft_comb1_e9_rob_ls2_s0                    1.347   64.8   65.0   60.2    4.8   55.5   55.1  0.222 |   66.6    4.4  0.067 |  17.0  21.9
r3__ft_comb1_e9_rob_ls2_s2                    1.336   65.1   65.2   60.8    4.5   55.6   55.1  0.202 |   66.1    5.2  0.064 |  17.3  24.3
  pilot jitter 0.040. same/wrong = of pilot-turn frames, % policy turned the same/opposite way; F = flight settings (mask + EMA 0.7).

### heldout_other: robustness (acc / turn_same, raw network; static_hold = % frames flight would hold)
checkpoint                                    dark        bright           hue        chswap        static      scanline | lighting same   colour same   static same
r10__ftall_exp2_e9_s0                 64.8 / 64.9  68.0 / 65.4  64.6 / 60.9  63.6 / 62.5  65.6 / 61.1  62.6 / 52.5 |          65.1          61.7          56.8
r10__ftall_exp2_e9_s1                 63.3 / 64.5  67.5 / 66.8  63.0 / 61.4  61.1 / 62.7  65.1 / 60.5  62.2 / 50.6 |          65.6          62.1          55.6
r10__ftall_exp2_e9_s2                 63.1 / 64.2  66.7 / 65.0  63.7 / 61.1  62.0 / 63.2  64.6 / 62.3  61.6 / 53.2 |          64.6          62.2          57.8
r10__ftall_exp2_e9_s3                 63.1 / 63.5  67.4 / 64.5  62.8 / 60.5  62.1 / 61.8  65.3 / 59.8  62.4 / 51.9 |          64.0          61.1          55.8
r10__ftr3_exp2_e4_s0                  63.0 / 64.8  66.2 / 63.0  62.1 / 61.0  61.8 / 63.5  65.4 / 59.2  63.0 / 51.4 |          63.9          62.2          55.3
r10__ftr3_exp2_e4_s1                  63.1 / 64.6  66.5 / 62.0  61.5 / 60.8  61.5 / 63.0  65.2 / 58.4  63.0 / 51.1 |          63.3          61.9          54.8
r10__ftr3_exp2_e4_s2                  62.8 / 65.2  67.5 / 64.0  62.1 / 61.3  61.5 / 63.5  65.2 / 61.1  62.6 / 54.0 |          64.6          62.4          57.6
r10__ftr3_exp2_e4_s3                  62.2 / 65.0  67.6 / 65.6  61.7 / 61.6  61.2 / 63.5  65.6 / 60.1  63.3 / 51.5 |          65.3          62.6          55.8
r10__ftr3_exp3_e4_s0                  63.7 / 64.5  66.9 / 65.0  61.6 / 59.5  62.0 / 62.9  65.2 / 59.9  62.4 / 51.2 |          64.8          61.2          55.6
r10__ftr3_exp3_e4_s1                  63.3 / 64.1  66.5 / 64.5  61.5 / 58.5  61.2 / 61.8  65.0 / 58.9  62.2 / 51.4 |          64.3          60.1          55.1
r10__ftr3_exp3_e4_s2                  63.5 / 65.1  67.8 / 64.8  62.4 / 60.4  61.6 / 62.6  64.8 / 59.0  63.1 / 51.2 |          64.9          61.5          55.1
r10__ftr3_exp3_e4_s3                  63.0 / 63.5  66.6 / 62.7  61.7 / 59.5  60.9 / 62.1  64.9 / 58.6  62.6 / 50.4 |          63.1          60.8          54.5
r3__ft_comb1_e9_rob_ls2_alldata_s21   61.1 / 63.2  63.9 / 56.4  61.3 / 59.0  62.2 / 61.6  65.0 / 57.0  60.8 / 45.8 |          59.8          60.3          51.4
r3__ft_comb1_e9_rob_ls2_s0            62.1 / 62.9  64.7 / 56.6  62.1 / 57.8  63.1 / 61.9  65.1 / 58.5  60.6 / 45.9 |          59.8          59.8          52.2
r3__ft_comb1_e9_rob_ls2_s2            63.0 / 62.6  64.9 / 57.1  61.9 / 59.1  63.2 / 62.5  65.7 / 57.2  60.6 / 44.6 |          59.9          60.8          50.9
static_hold %: clean 0, dark 0, bright 0, hue 0, chswap 0, static 0, scanline 0

Ranking on heldout_other (not SEEN), by net correct turns = sameF - wrongF (flight settings).
  Wrong-way alone would reward a model that never turns; COLLAPSE = turns on < half the pilot's turn frames.
  r10__ftr3_exp2_e4_s2                 net  62.6  sameF  65.4  wrongF   2.8          
  r10__ftall_exp2_e9_s2                net  62.4  sameF  65.4  wrongF   3.0          
  r3__ft_comb1_e9_rob_ls2_s0           net  62.2  sameF  66.6  wrongF   4.4          
  r10__ftall_exp2_e9_s1                net  61.5  sameF  65.0  wrongF   3.5          
  r10__ftall_exp2_e9_s0                net  61.4  sameF  64.4  wrongF   3.0          
  r3__ft_comb1_e9_rob_ls2_s2           net  60.9  sameF  66.1  wrongF   5.2          
  r10__ftr3_exp3_e4_s3                 net  60.6  sameF  63.5  wrongF   2.9          
  r10__ftr3_exp3_e4_s0                 net  60.5  sameF  64.8  wrongF   4.2          
  r10__ftall_exp2_e9_s3                net  60.4  sameF  63.9  wrongF   3.5          
  r10__ftr3_exp2_e4_s0                 net  60.1  sameF  63.5  wrongF   3.4          
  r10__ftr3_exp3_e4_s1                 net  60.0  sameF  62.9  wrongF   2.9          
  r10__ftr3_exp3_e4_s2                 net  59.8  sameF  64.0  wrongF   4.2          
  r3__ft_comb1_e9_rob_ls2_alldata_s21  net  59.8  sameF  65.5  wrongF   5.8          
  r10__ftr3_exp2_e4_s1                 net  59.6  sameF  63.5  wrongF   3.9          
  r10__ftr3_exp2_e4_s3                 net  59.5  sameF  63.6  wrongF   4.1          

### heldout_expert: clean
checkpoint                           seen      loss    acc  turnR   same  wrong   fwdP  fwdGT    jit |  sameF wrongF   jitF |    ms   p95
r10__ftall_exp2_e9_s0                ?        1.138   59.0   57.4   55.8    1.7   59.8   61.8  0.174 |   51.2    0.4  0.098 |  17.4  21.7
r10__ftall_exp2_e9_s1                ?        1.145   59.1   59.9   57.0    2.9   58.8   61.8  0.209 |   50.8    2.1  0.104 |  16.6  20.2
r10__ftall_exp2_e9_s2                ?        1.131   58.4   58.7   56.6    2.1   58.2   61.8  0.193 |   52.1    0.4  0.092 |  18.4  22.3
r10__ftall_exp2_e9_s3                ?        1.134   59.5   59.9   58.3    1.7   58.2   61.8  0.184 |   52.5    0.4  0.098 |  18.2  21.5
r10__ftr3_exp2_e4_s0                 ?        1.158   57.6   53.7   52.1    1.7   61.4   61.8  0.237 |   47.1    0.0  0.092 |  17.8  22.8
r10__ftr3_exp2_e4_s1                 ?        1.149   58.5   51.7   51.2    0.4   62.8   61.8  0.206 |   46.7    0.0  0.089 |  18.3  22.6
r10__ftr3_exp2_e4_s2                 ?        1.164   56.9   52.9   51.2    1.7   61.0   61.8  0.218 |   47.9    0.0  0.089 |  18.8  23.2
r10__ftr3_exp2_e4_s3                 ?        1.170   56.3   53.7   52.5    1.2   59.9   61.8  0.225 |   48.3    0.0  0.089 |  18.0  22.6
r10__ftr3_exp3_e4_s0                 ?        1.140   58.4   52.9   51.7    1.2   62.1   61.8  0.212 |   47.9    0.4  0.095 |  16.9  21.6
r10__ftr3_exp3_e4_s1                 ?        1.134   58.8   52.5   51.2    1.2   63.1   61.8  0.212 |   47.5    0.0  0.089 |  17.0  20.8
r10__ftr3_exp3_e4_s2                 ?        1.142   58.5   53.3   52.1    1.2   62.0   61.8  0.209 |   48.8    0.0  0.085 |  17.3  20.3
r10__ftr3_exp3_e4_s3                 ?        1.125   59.8   54.1   52.5    1.7   62.6   61.8  0.206 |   47.1    0.0  0.085 |  17.7  22.1
r3__ft_comb1_e9_rob_ls2_alldata_s21  ?        1.577   49.1   45.0   42.6    2.5   56.6   61.8  0.294 |   44.2    3.3  0.089 |  16.6  21.6
r3__ft_comb1_e9_rob_ls2_s0           ?        1.542   50.2   44.6   43.0    1.7   58.5   61.8  0.250 |   44.2    0.4  0.092 |  17.0  21.9
r3__ft_comb1_e9_rob_ls2_s2           ?        1.562   51.6   44.2   42.6    1.7   60.4   61.8  0.244 |   44.2    0.4  0.066 |  17.3  24.3
  pilot jitter 0.101. same/wrong = of pilot-turn frames, % policy turned the same/opposite way; F = flight settings (mask + EMA 0.7).

### heldout_expert: robustness (acc / turn_same, raw network; static_hold = % frames flight would hold)
checkpoint                                    dark        bright           hue        chswap        static      scanline | lighting same   colour same   static same
r10__ftall_exp2_e9_s0                 56.2 / 53.7  56.5 / 55.8  59.6 / 51.7  59.1 / 51.2  58.0 / 53.7  62.3 / 45.9 |          54.8          51.4          49.8
r10__ftall_exp2_e9_s1                 56.2 / 56.2  57.7 / 55.8  59.9 / 52.1  59.0 / 57.4  58.5 / 52.9  64.4 / 46.3 |          56.0          54.8          49.6
r10__ftall_exp2_e9_s2                 56.8 / 55.8  58.2 / 54.1  59.8 / 51.2  58.7 / 54.1  59.0 / 54.5  62.6 / 46.7 |          55.0          52.7          50.6
r10__ftall_exp2_e9_s3                 56.8 / 55.4  59.0 / 58.3  59.5 / 52.5  60.3 / 53.7  59.8 / 55.8  63.9 / 47.9 |          56.8          53.1          51.9
r10__ftr3_exp2_e4_s0                  57.9 / 50.0  56.9 / 54.5  59.3 / 49.2  57.1 / 49.6  58.8 / 50.4  65.3 / 45.0 |          52.3          49.4          47.7
r10__ftr3_exp2_e4_s1                  57.9 / 49.2  56.9 / 53.3  59.9 / 49.6  58.2 / 50.8  59.9 / 48.8  64.0 / 42.6 |          51.2          50.2          45.7
r10__ftr3_exp2_e4_s2                  56.8 / 49.2  58.4 / 52.9  59.9 / 49.2  56.0 / 48.8  58.0 / 49.6  63.4 / 44.6 |          51.0          49.0          47.1
r10__ftr3_exp2_e4_s3                  55.8 / 49.2  56.6 / 55.8  57.3 / 48.8  56.2 / 50.4  58.4 / 49.6  63.9 / 43.4 |          52.5          49.6          46.5
r10__ftr3_exp3_e4_s0                  56.9 / 50.4  57.7 / 53.7  60.7 / 50.4  58.4 / 50.4  58.7 / 50.0  64.5 / 44.2 |          52.1          50.4          47.1
r10__ftr3_exp3_e4_s1                  58.2 / 50.4  58.4 / 55.4  60.9 / 49.6  58.8 / 50.4  59.8 / 48.8  63.6 / 43.0 |          52.9          50.0          45.9
r10__ftr3_exp3_e4_s2                  58.4 / 51.2  57.7 / 55.0  60.3 / 48.8  58.7 / 49.6  58.2 / 49.2  63.4 / 43.8 |          53.1          49.2          46.5
r10__ftr3_exp3_e4_s3                  58.5 / 50.4  57.9 / 54.5  61.7 / 50.0  57.6 / 50.0  59.1 / 49.2  63.9 / 43.8 |          52.5          50.0          46.5
r3__ft_comb1_e9_rob_ls2_alldata_s21   44.6 / 43.4  48.6 / 44.6  50.0 / 41.3  49.8 / 43.0  49.5 / 43.0  55.0 / 35.5 |          44.0          42.1          39.3
r3__ft_comb1_e9_rob_ls2_s0            48.1 / 42.1  49.2 / 43.0  49.4 / 40.9  52.5 / 41.7  50.9 / 43.0  55.5 / 35.5 |          42.6          41.3          39.3
r3__ft_comb1_e9_rob_ls2_s2            48.1 / 43.0  49.5 / 43.0  50.3 / 40.1  52.5 / 43.4  51.4 / 43.0  55.0 / 36.0 |          43.0          41.7          39.5
static_hold %: clean 0, dark 0, bright 0, hue 0, chswap 0, static 0, scanline 0

Ranking on heldout_expert (not SEEN), by net correct turns = sameF - wrongF (flight settings).
  Wrong-way alone would reward a model that never turns; COLLAPSE = turns on < half the pilot's turn frames.
  r10__ftall_exp2_e9_s3                net  52.1  sameF  52.5  wrongF   0.4  ?       
  r10__ftall_exp2_e9_s2                net  51.7  sameF  52.1  wrongF   0.4  ?       
  r10__ftall_exp2_e9_s0                net  50.8  sameF  51.2  wrongF   0.4  ?       
  r10__ftall_exp2_e9_s1                net  48.8  sameF  50.8  wrongF   2.1  ?       
  r10__ftr3_exp3_e4_s2                 net  48.8  sameF  48.8  wrongF   0.0  ?       COLLAPSE
  r10__ftr3_exp2_e4_s3                 net  48.3  sameF  48.3  wrongF   0.0  ?       COLLAPSE
  r10__ftr3_exp2_e4_s2                 net  47.9  sameF  47.9  wrongF   0.0  ?       COLLAPSE
  r10__ftr3_exp3_e4_s0                 net  47.5  sameF  47.9  wrongF   0.4  ?       COLLAPSE
  r10__ftr3_exp3_e4_s1                 net  47.5  sameF  47.5  wrongF   0.0  ?       COLLAPSE
  r10__ftr3_exp2_e4_s0                 net  47.1  sameF  47.1  wrongF   0.0  ?       COLLAPSE
  r10__ftr3_exp3_e4_s3                 net  47.1  sameF  47.1  wrongF   0.0  ?       COLLAPSE
  r10__ftr3_exp2_e4_s1                 net  46.7  sameF  46.7  wrongF   0.0  ?       COLLAPSE
  r3__ft_comb1_e9_rob_ls2_s0           net  43.8  sameF  44.2  wrongF   0.4  ?       COLLAPSE
  r3__ft_comb1_e9_rob_ls2_s2           net  43.8  sameF  44.2  wrongF   0.4  ?       COLLAPSE
  r3__ft_comb1_e9_rob_ls2_alldata_s21  net  40.9  sameF  44.2  wrongF   3.3  ?       COLLAPSE
```
