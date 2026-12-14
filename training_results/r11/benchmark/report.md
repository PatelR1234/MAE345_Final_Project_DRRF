```

### heldout: clean
checkpoint                           seen      loss    acc  turnR   same  wrong   fwdP  fwdGT    jit |  sameF wrongF   jitF |    ms   p95
r11__ftall_exp2thr_both_e12_s0                0.951   66.2   53.7   53.3    0.4   67.5   59.0  0.101 |   54.1    0.0  0.043 |  15.7  20.2
r11__ftall_exp2thr_both_e12_s1                0.972   65.0   53.3   52.9    0.4   66.8   59.0  0.112 |   53.5    0.0  0.038 |  17.5  21.8
r11__ftall_exp2thr_both_e12_s2                0.958   66.9   56.1   55.7    0.4   66.2   59.0  0.109 |   54.3    0.0  0.038 |  17.9  20.8
r11__ftall_exp2thr_both_e12_s3                0.957   66.2   52.5   52.1    0.4   68.4   59.0  0.104 |   52.1    0.0  0.040 |  17.5  21.0
r11__ftr3_exp2thr_both_e4_s0                  0.905   69.3   64.2   64.0    0.2   62.7   59.0  0.132 |   66.2    0.0  0.050 |  18.3  22.9
r11__ftr3_exp2thr_both_e4_s1                  0.913   68.4   64.6   64.4    0.2   61.3   59.0  0.127 |   65.4    0.0  0.053 |  19.4  23.8
r11__ftr3_exp2thr_both_e4_s2                  0.897   69.7   65.0   64.8    0.2   62.2   59.0  0.132 |   66.0    0.0  0.060 |  17.6  22.2
r11__ftr3_exp2thr_both_e4_s3                  0.908   69.6   65.8   65.4    0.4   62.1   59.0  0.124 |   66.2    0.0  0.053 |  19.5  23.9
r11__ftr8_exp2thr_both_e4_s0                  1.007   63.6   55.5   55.1    0.4   64.1   59.0  0.116 |   55.9    0.0  0.040 |  16.7  21.1
r11__ftr8_exp2thr_both_e4_s1                  1.010   63.2   56.1   55.5    0.6   63.1   59.0  0.114 |   55.9    0.0  0.036 |  15.8  19.7
r11__ftr8_exp2thr_both_e4_s2                  0.995   64.6   57.3   56.7    0.6   63.9   59.0  0.121 |   55.7    0.0  0.040 |  16.7  22.4
r11__ftr8_exp2thr_both_e4_s3                  1.006   64.1   58.4   57.5    0.8   62.9   59.0  0.114 |   56.1    0.0  0.038 |  16.0  19.8
r11__ftr8_exp2thr_rob_e4_s0                   1.016   63.2   55.5   54.9    0.6   63.6   59.0  0.109 |   55.7    0.0  0.041 |  17.1  20.7
r11__ftr8_exp2thr_rob_e4_s1                   1.017   63.4   56.5   56.1    0.4   63.1   59.0  0.132 |   56.1    0.0  0.050 |  16.8  21.2
r11__ftr8_exp2thr_rob_e4_s2                   1.008   63.1   54.7   54.3    0.4   64.1   59.0  0.121 |   55.1    0.0  0.043 |  17.1  21.3
r11__ftr8_exp2thr_rob_e4_s3                   1.009   63.6   56.1   55.5    0.6   63.7   59.0  0.127 |   55.7    0.0  0.043 |  18.3  22.2
r3__ft_comb1_e9_rob_ls2_s0                    1.305   61.7   55.3   55.1    0.2   59.8   59.0  0.128 |   59.0    0.0  0.040 |  17.5  20.9
r3__ft_comb1_e9_rob_ls2_s2                    1.304   62.2   54.3   54.1    0.2   60.3   59.0  0.172 |   59.2    0.0  0.038 |  19.0  22.9
r8__ft_comb1thr_e9_rob_ls2_s0                 1.309   61.9   52.1   51.9    0.2   61.1   59.0  0.170 |   56.7    0.0  0.038 |  18.2  21.4
r8__ft_comb1thr_e9_rob_ls2_s1                 1.306   62.6   53.5   53.5    0.0   60.8   59.0  0.166 |   58.8    0.0  0.041 |  17.0  19.9
r10__ftr3_exp2_e4_s0                          0.900   68.8   63.8   63.6    0.2   62.4   59.0  0.131 |   63.8    0.0  0.050 |  17.8  22.6
r10__ftr3_exp2_e4_s1                          0.903   68.8   64.6   64.4    0.2   61.7   59.0  0.141 |   65.4    0.0  0.053 |  17.6  21.0
r10__ftr3_exp2_e4_s2                          0.914   67.8   65.2   65.0    0.2   60.5   59.0  0.141 |   66.0    0.0  0.053 |  16.9  20.1
r10__ftr3_exp2_e4_s3                          0.916   68.0   65.8   65.6    0.2   60.4   59.0  0.132 |   65.6    0.0  0.063 |  17.1  23.5
r3__ft_comb1_e9_rob_ls2_alldata_s21  SEEN     1.147   69.7   67.4   67.2    0.2   56.1   59.0  0.175 |   73.2    0.0  0.053 |  17.4  21.9
  pilot jitter 0.058. same/wrong = of pilot-turn frames, % policy turned the same/opposite way; F = flight settings (mask + EMA 0.7).

### heldout: robustness (acc / turn_same, raw network; static_hold = % frames flight would hold)
checkpoint                                    dark        bright           hue        chswap        static      scanline | lighting same   colour same   static same
r11__ftall_exp2thr_both_e12_s0        67.3 / 55.7  66.9 / 55.7  65.4 / 54.7  66.0 / 54.7  65.4 / 56.9  66.8 / 54.5 |          55.7          54.7          55.7
r11__ftall_exp2thr_both_e12_s1        65.2 / 54.7  66.4 / 55.1  64.6 / 51.5  64.6 / 52.1  66.4 / 56.9  65.6 / 51.5 |          54.9          51.8          54.2
r11__ftall_exp2thr_both_e12_s2        66.0 / 56.3  66.2 / 58.4  65.7 / 53.9  65.7 / 54.9  66.6 / 58.6  66.9 / 53.5 |          57.3          54.4          56.0
r11__ftall_exp2thr_both_e12_s3        65.5 / 53.9  66.7 / 55.5  65.8 / 51.5  66.7 / 52.3  67.6 / 56.9  66.4 / 50.5 |          54.7          51.9          53.7
r11__ftr3_exp2thr_both_e4_s0          69.0 / 67.6  66.5 / 68.6  66.8 / 62.4  69.2 / 64.8  68.3 / 66.0  67.4 / 56.1 |          68.1          63.6          61.1
r11__ftr3_exp2thr_both_e4_s1          68.5 / 67.2  66.4 / 68.0  66.6 / 60.8  68.1 / 63.0  67.8 / 65.0  67.8 / 55.3 |          67.6          61.9          60.2
r11__ftr3_exp2thr_both_e4_s2          69.2 / 67.8  67.3 / 68.6  67.2 / 60.8  69.4 / 63.6  69.5 / 66.0  68.2 / 55.1 |          68.2          62.2          60.6
r11__ftr3_exp2thr_both_e4_s3          69.3 / 67.8  66.7 / 69.0  67.0 / 62.4  68.3 / 63.8  69.3 / 65.4  68.2 / 56.1 |          68.4          63.1          60.8
r11__ftr8_exp2thr_both_e4_s0          62.7 / 58.4  62.1 / 60.8  63.6 / 54.7  63.8 / 55.9  63.9 / 56.7  63.7 / 50.7 |          59.6          55.3          53.7
r11__ftr8_exp2thr_both_e4_s1          62.2 / 57.5  62.1 / 59.6  63.6 / 55.5  63.4 / 55.3  63.7 / 56.3  64.5 / 50.5 |          58.6          55.4          53.4
r11__ftr8_exp2thr_both_e4_s2          62.2 / 56.7  62.3 / 60.0  64.2 / 54.9  64.1 / 55.1  64.7 / 57.9  64.4 / 49.9 |          58.4          55.0          53.9
r11__ftr8_exp2thr_both_e4_s3          62.2 / 58.1  62.4 / 61.0  63.1 / 56.7  63.5 / 56.3  63.5 / 56.9  64.4 / 50.7 |          59.6          56.5          53.8
r11__ftr8_exp2thr_rob_e4_s0           62.3 / 57.3  61.1 / 58.8  62.7 / 53.3  63.2 / 56.1  64.3 / 57.3  64.4 / 52.1 |          58.0          54.7          54.7
r11__ftr8_exp2thr_rob_e4_s1           61.9 / 56.3  61.9 / 59.6  62.7 / 53.3  63.2 / 54.9  65.0 / 57.7  63.6 / 48.5 |          57.9          54.1          53.1
r11__ftr8_exp2thr_rob_e4_s2           62.3 / 55.7  62.1 / 58.6  63.1 / 51.9  63.6 / 52.7  64.6 / 55.9  64.6 / 50.5 |          57.1          52.3          53.2
r11__ftr8_exp2thr_rob_e4_s3           62.7 / 56.7  62.7 / 57.7  63.2 / 51.9  63.6 / 54.1  64.6 / 56.7  64.1 / 50.7 |          57.2          53.0          53.7
r3__ft_comb1_e9_rob_ls2_s0            62.3 / 55.7  60.4 / 58.4  61.0 / 53.3  60.7 / 53.7  62.9 / 58.4  63.0 / 50.3 |          57.0          53.5          54.3
r3__ft_comb1_e9_rob_ls2_s2            62.2 / 55.7  60.3 / 57.9  60.5 / 53.5  61.2 / 52.3  63.7 / 60.0  63.4 / 51.1 |          56.8          52.9          55.5
r8__ft_comb1thr_e9_rob_ls2_s0         61.3 / 53.7  60.0 / 53.3  59.9 / 49.5  61.3 / 49.3  63.1 / 55.5  62.9 / 47.7 |          53.5          49.4          51.6
r8__ft_comb1thr_e9_rob_ls2_s1         62.5 / 54.5  60.0 / 53.1  61.7 / 49.5  61.8 / 50.1  63.6 / 56.9  63.1 / 49.5 |          53.8          49.8          53.2
r10__ftr3_exp2_e4_s0                  67.9 / 64.4  66.4 / 66.6  66.4 / 60.6  68.5 / 62.2  69.1 / 62.6  68.2 / 53.9 |          65.5          61.4          58.2
r10__ftr3_exp2_e4_s1                  68.0 / 66.2  66.3 / 66.4  66.3 / 61.6  68.0 / 63.6  69.2 / 64.2  67.9 / 53.9 |          66.3          62.6          59.1
r10__ftr3_exp2_e4_s2                  67.4 / 66.2  65.0 / 68.0  66.2 / 61.4  67.2 / 63.0  68.7 / 64.6  67.3 / 56.3 |          67.1          62.2          60.5
r10__ftr3_exp2_e4_s3                  67.4 / 66.6  65.2 / 68.0  65.2 / 59.6  67.2 / 63.8  69.0 / 64.8  68.0 / 55.3 |          67.3          61.7          60.1
r3__ft_comb1_e9_rob_ls2_alldata_s21   70.2 / 71.6  67.7 / 71.0  67.4 / 64.2  70.7 / 67.4  70.0 / 70.4  68.0 / 57.7 |          71.3          65.8          64.1
static_hold %: clean 0, dark 0, bright 0, hue 0, chswap 0, static 0, scanline 0

Ranking on heldout (not SEEN), by net correct turns = sameF - wrongF (flight settings).
  Wrong-way alone would reward a model that never turns; COLLAPSE = turns on < half the pilot's turn frames.
  r11__ftr3_exp2thr_both_e4_s0         net  66.2  sameF  66.2  wrongF   0.0          
  r11__ftr3_exp2thr_both_e4_s3         net  66.2  sameF  66.2  wrongF   0.0          
  r11__ftr3_exp2thr_both_e4_s2         net  66.0  sameF  66.0  wrongF   0.0          
  r10__ftr3_exp2_e4_s2                 net  66.0  sameF  66.0  wrongF   0.0          
  r10__ftr3_exp2_e4_s3                 net  65.6  sameF  65.6  wrongF   0.0          
  r11__ftr3_exp2thr_both_e4_s1         net  65.4  sameF  65.4  wrongF   0.0          
  r10__ftr3_exp2_e4_s1                 net  65.4  sameF  65.4  wrongF   0.0          
  r10__ftr3_exp2_e4_s0                 net  63.8  sameF  63.8  wrongF   0.0          
  r3__ft_comb1_e9_rob_ls2_s2           net  59.2  sameF  59.2  wrongF   0.0          
  r3__ft_comb1_e9_rob_ls2_s0           net  59.0  sameF  59.0  wrongF   0.0          
  r8__ft_comb1thr_e9_rob_ls2_s1        net  58.8  sameF  58.8  wrongF   0.0          
  r8__ft_comb1thr_e9_rob_ls2_s0        net  56.7  sameF  56.7  wrongF   0.0          
  r11__ftr8_exp2thr_both_e4_s3         net  56.1  sameF  56.1  wrongF   0.0          
  r11__ftr8_exp2thr_rob_e4_s1          net  56.1  sameF  56.1  wrongF   0.0          
  r11__ftr8_exp2thr_both_e4_s0         net  55.9  sameF  55.9  wrongF   0.0          

### heldout_other: clean
checkpoint                           seen      loss    acc  turnR   same  wrong   fwdP  fwdGT    jit |  sameF wrongF   jitF |    ms   p95
r11__ftall_exp2thr_both_e12_s0                0.997   65.1   66.0   63.0    3.0   58.5   55.1  0.139 |   62.7    2.9  0.054 |  15.7  20.2
r11__ftall_exp2thr_both_e12_s1                1.008   65.4   67.2   64.2    3.0   57.7   55.1  0.147 |   65.0    2.5  0.055 |  17.5  21.8
r11__ftall_exp2thr_both_e12_s2                1.004   65.1   66.8   63.7    3.0   57.8   55.1  0.144 |   64.9    2.6  0.057 |  17.9  20.8
r11__ftall_exp2thr_both_e12_s3                0.988   66.0   67.4   63.7    3.6   58.0   55.1  0.151 |   64.0    3.1  0.058 |  17.5  21.0
r11__ftr3_exp2thr_both_e4_s0                  1.002   65.6   69.0   64.1    4.9   57.0   55.1  0.172 |   65.0    4.5  0.075 |  18.3  22.9
r11__ftr3_exp2thr_both_e4_s1                  1.008   64.6   68.6   63.9    4.8   56.3   55.1  0.171 |   65.1    4.5  0.064 |  19.4  23.8
r11__ftr3_exp2thr_both_e4_s2                  1.005   64.2   67.0   63.0    4.0   57.2   55.1  0.166 |   64.0    3.9  0.069 |  17.6  22.2
r11__ftr3_exp2thr_both_e4_s3                  1.004   63.9   67.2   62.5    4.8   56.8   55.1  0.169 |   62.9    4.1  0.068 |  19.5  23.9
r11__ftr8_exp2thr_both_e4_s0                  1.011   64.2   70.6   65.9    4.8   55.1   55.1  0.163 |   67.2    4.5  0.077 |  16.7  21.1
r11__ftr8_exp2thr_both_e4_s1                  1.018   63.9   70.9   66.1    4.8   54.3   55.1  0.165 |   67.5    4.4  0.067 |  15.8  19.7
r11__ftr8_exp2thr_both_e4_s2                  1.014   63.5   69.0   64.8    4.2   55.7   55.1  0.169 |   65.8    4.0  0.068 |  16.7  22.4
r11__ftr8_exp2thr_both_e4_s3                  1.017   63.3   69.6   64.8    4.9   54.8   55.1  0.162 |   66.2    4.9  0.073 |  16.0  19.8
r11__ftr8_exp2thr_rob_e4_s0                   1.031   63.9   70.5   66.0    4.5   54.9   55.1  0.162 |   67.2    4.4  0.073 |  17.1  20.7
r11__ftr8_exp2thr_rob_e4_s1                   1.018   64.3   70.5   65.8    4.8   55.1   55.1  0.167 |   66.0    4.9  0.068 |  16.8  21.2
r11__ftr8_exp2thr_rob_e4_s2                   1.019   64.0   68.9   64.4    4.5   56.3   55.1  0.167 |   64.5    4.0  0.069 |  17.1  21.3
r11__ftr8_exp2thr_rob_e4_s3                   1.022   63.2   70.5   65.5    5.0   54.7   55.1  0.179 |   66.1    5.0  0.074 |  18.3  22.2
r3__ft_comb1_e9_rob_ls2_s0                    1.347   64.8   65.0   60.2    4.8   55.5   55.1  0.222 |   66.6    4.4  0.067 |  17.5  20.9
r3__ft_comb1_e9_rob_ls2_s2                    1.336   65.1   65.2   60.8    4.5   55.6   55.1  0.202 |   66.1    5.2  0.064 |  19.0  22.9
r8__ft_comb1thr_e9_rob_ls2_s0                 1.357   63.4   61.3   57.0    4.2   56.2   55.1  0.209 |   63.7    4.4  0.063 |  18.2  21.4
r8__ft_comb1thr_e9_rob_ls2_s1                 1.357   62.3   62.5   58.4    4.1   53.8   55.1  0.232 |   66.1    4.6  0.061 |  17.0  19.9
r10__ftr3_exp2_e4_s0                          1.010   63.7   67.4   63.4    4.0   56.7   55.1  0.178 |   63.5    3.4  0.074 |  17.8  22.6
r10__ftr3_exp2_e4_s1                          1.008   64.4   68.1   63.6    4.5   56.2   55.1  0.186 |   63.5    3.9  0.071 |  17.6  21.0
r10__ftr3_exp2_e4_s2                          1.011   63.9   68.9   65.2    3.6   55.4   55.1  0.178 |   65.4    2.8  0.072 |  16.9  20.1
r10__ftr3_exp2_e4_s3                          1.018   63.8   68.1   63.7    4.4   56.4   55.1  0.188 |   63.6    4.1  0.083 |  17.1  23.5
r3__ft_comb1_e9_rob_ls2_alldata_s21           1.343   63.5   65.6   60.4    5.2   53.4   55.1  0.230 |   65.5    5.8  0.070 |  17.4  21.9
  pilot jitter 0.040. same/wrong = of pilot-turn frames, % policy turned the same/opposite way; F = flight settings (mask + EMA 0.7).

### heldout_other: robustness (acc / turn_same, raw network; static_hold = % frames flight would hold)
checkpoint                                    dark        bright           hue        chswap        static      scanline | lighting same   colour same   static same
r11__ftall_exp2thr_both_e12_s0        64.2 / 62.9  66.0 / 63.6  64.0 / 59.4  63.1 / 61.8  65.4 / 63.0  63.0 / 55.6 |          63.2          60.6          59.3
r11__ftall_exp2thr_both_e12_s1        64.4 / 63.1  67.4 / 66.4  64.1 / 61.4  63.1 / 63.4  66.6 / 64.1  63.6 / 54.5 |          64.8          62.4          59.3
r11__ftall_exp2thr_both_e12_s2        63.8 / 63.7  67.4 / 65.6  64.9 / 62.0  63.0 / 62.4  65.9 / 63.7  62.1 / 54.8 |          64.7          62.2          59.2
r11__ftall_exp2thr_both_e12_s3        64.4 / 63.7  67.7 / 65.5  64.0 / 60.1  63.7 / 60.9  67.2 / 62.5  63.6 / 53.2 |          64.6          60.5          57.9
r11__ftr3_exp2thr_both_e4_s0          64.5 / 65.1  67.6 / 64.5  62.6 / 61.4  62.6 / 62.6  66.5 / 61.6  63.4 / 53.4 |          64.8          62.0          57.5
r11__ftr3_exp2thr_both_e4_s1          63.5 / 64.6  67.6 / 66.2  61.9 / 61.9  61.8 / 62.1  66.4 / 60.4  63.5 / 50.6 |          65.4          62.0          55.5
r11__ftr3_exp2thr_both_e4_s2          62.8 / 63.7  66.9 / 63.9  61.8 / 61.3  62.4 / 62.1  65.9 / 60.2  63.1 / 51.5 |          63.8          61.7          55.9
r11__ftr3_exp2thr_both_e4_s3          63.0 / 64.2  66.0 / 62.1  60.7 / 60.1  61.3 / 61.0  66.2 / 59.8  63.3 / 51.2 |          63.2          60.6          55.5
r11__ftr8_exp2thr_both_e4_s0          63.8 / 66.5  66.8 / 66.8  62.3 / 61.8  63.0 / 63.0  65.3 / 63.9  63.1 / 54.2 |          66.6          62.4          59.1
r11__ftr8_exp2thr_both_e4_s1          63.2 / 66.2  66.2 / 66.9  61.9 / 62.7  61.2 / 63.1  65.2 / 62.5  62.8 / 51.5 |          66.6          62.9          57.0
r11__ftr8_exp2thr_both_e4_s2          63.0 / 66.5  65.8 / 65.2  61.1 / 60.1  61.7 / 62.6  64.8 / 61.4  62.5 / 51.0 |          65.9          61.4          56.2
r11__ftr8_exp2thr_both_e4_s3          63.1 / 65.6  65.2 / 64.1  61.0 / 61.5  61.3 / 62.3  65.4 / 62.4  62.3 / 52.1 |          64.9          61.9          57.2
r11__ftr8_exp2thr_rob_e4_s0           63.3 / 66.8  65.6 / 64.5  61.8 / 62.0  61.9 / 63.6  64.6 / 62.3  62.2 / 53.2 |          65.6          62.8          57.8
r11__ftr8_exp2thr_rob_e4_s1           63.9 / 65.9  65.5 / 64.4  62.9 / 63.1  62.6 / 63.2  65.7 / 61.4  62.8 / 51.7 |          65.1          63.2          56.6
r11__ftr8_exp2thr_rob_e4_s2           63.6 / 66.4  65.8 / 63.2  62.5 / 60.8  62.1 / 62.4  65.1 / 60.8  63.0 / 51.7 |          64.8          61.6          56.2
r11__ftr8_exp2thr_rob_e4_s3           62.9 / 67.0  66.1 / 63.9  61.4 / 61.0  61.7 / 62.5  64.8 / 63.2  61.9 / 52.4 |          65.4          61.8          57.8
r3__ft_comb1_e9_rob_ls2_s0            62.1 / 62.9  64.7 / 56.6  62.1 / 57.8  63.1 / 61.9  65.1 / 58.5  60.6 / 45.9 |          59.8          59.8          52.2
r3__ft_comb1_e9_rob_ls2_s2            63.0 / 62.6  64.9 / 57.1  61.9 / 59.1  63.2 / 62.5  65.7 / 57.2  60.6 / 44.6 |          59.9          60.8          50.9
r8__ft_comb1thr_e9_rob_ls2_s0         60.9 / 61.4  62.1 / 54.1  60.6 / 56.8  62.0 / 58.0  63.5 / 55.6  60.3 / 43.6 |          57.8          57.4          49.6
r8__ft_comb1thr_e9_rob_ls2_s1         60.4 / 61.9  62.5 / 53.5  59.7 / 57.4  61.0 / 60.4  64.3 / 57.1  60.3 / 45.2 |          57.7          58.9          51.2
r10__ftr3_exp2_e4_s0                  63.0 / 64.8  66.2 / 63.0  62.1 / 61.0  61.8 / 63.5  65.4 / 59.2  63.0 / 51.4 |          63.9          62.2          55.3
r10__ftr3_exp2_e4_s1                  63.1 / 64.6  66.5 / 62.0  61.5 / 60.8  61.5 / 63.0  65.2 / 58.4  63.0 / 51.1 |          63.3          61.9          54.8
r10__ftr3_exp2_e4_s2                  62.8 / 65.2  67.5 / 64.0  62.1 / 61.3  61.5 / 63.5  65.2 / 61.1  62.6 / 54.0 |          64.6          62.4          57.6
r10__ftr3_exp2_e4_s3                  62.2 / 65.0  67.6 / 65.6  61.7 / 61.6  61.2 / 63.5  65.6 / 60.1  63.3 / 51.5 |          65.3          62.6          55.8
r3__ft_comb1_e9_rob_ls2_alldata_s21   61.1 / 63.2  63.9 / 56.4  61.3 / 59.0  62.2 / 61.6  65.0 / 57.0  60.8 / 45.8 |          59.8          60.3          51.4
static_hold %: clean 0, dark 0, bright 0, hue 0, chswap 0, static 0, scanline 0

Ranking on heldout_other (not SEEN), by net correct turns = sameF - wrongF (flight settings).
  Wrong-way alone would reward a model that never turns; COLLAPSE = turns on < half the pilot's turn frames.
  r11__ftr8_exp2thr_both_e4_s1         net  63.1  sameF  67.5  wrongF   4.4          
  r11__ftr8_exp2thr_rob_e4_s0          net  62.9  sameF  67.2  wrongF   4.4          
  r11__ftr8_exp2thr_both_e4_s0         net  62.8  sameF  67.2  wrongF   4.5          
  r10__ftr3_exp2_e4_s2                 net  62.6  sameF  65.4  wrongF   2.8          
  r11__ftall_exp2thr_both_e12_s1       net  62.5  sameF  65.0  wrongF   2.5          
  r11__ftall_exp2thr_both_e12_s2       net  62.2  sameF  64.9  wrongF   2.6          
  r3__ft_comb1_e9_rob_ls2_s0           net  62.2  sameF  66.6  wrongF   4.4          
  r11__ftr8_exp2thr_both_e4_s2         net  61.8  sameF  65.8  wrongF   4.0          
  r8__ft_comb1thr_e9_rob_ls2_s1        net  61.5  sameF  66.1  wrongF   4.6          
  r11__ftr8_exp2thr_both_e4_s3         net  61.4  sameF  66.2  wrongF   4.9          
  r11__ftr8_exp2thr_rob_e4_s1          net  61.1  sameF  66.0  wrongF   4.9          
  r11__ftr8_exp2thr_rob_e4_s3          net  61.1  sameF  66.1  wrongF   5.0          
  r11__ftall_exp2thr_both_e12_s3       net  60.9  sameF  64.0  wrongF   3.1          
  r3__ft_comb1_e9_rob_ls2_s2           net  60.9  sameF  66.1  wrongF   5.2          
  r11__ftr3_exp2thr_both_e4_s1         net  60.6  sameF  65.1  wrongF   4.5          

### heldout_third: clean
checkpoint                           seen      loss    acc  turnR   same  wrong   fwdP  fwdGT    jit |  sameF wrongF   jitF |    ms   p95
r11__ftall_exp2thr_both_e12_s0       in-dist  1.068   59.3   69.4   62.4    7.0   51.9   63.9  0.192 |   61.9    6.3  0.079 |  15.7  20.2
r11__ftall_exp2thr_both_e12_s1       in-dist  1.062   60.6   69.4   62.2    7.2   53.1   63.9  0.191 |   60.9    7.8  0.088 |  17.5  21.8
r11__ftall_exp2thr_both_e12_s2       in-dist  1.068   58.2   69.1   62.7    6.3   50.8   63.9  0.182 |   62.1    7.5  0.074 |  17.9  20.8
r11__ftall_exp2thr_both_e12_s3       in-dist  1.044   59.3   67.4   61.2    6.2   52.9   63.9  0.179 |   61.4    6.7  0.090 |  17.5  21.0
r11__ftr3_exp2thr_both_e4_s0         in-dist  1.077   58.9   63.6   57.6    6.0   55.1   63.9  0.183 |   57.6    6.7  0.072 |  18.3  22.9
r11__ftr3_exp2thr_both_e4_s1         in-dist  1.072   59.4   64.1   57.4    6.7   55.2   63.9  0.191 |   56.4    7.7  0.081 |  19.4  23.8
r11__ftr3_exp2thr_both_e4_s2         in-dist  1.058   60.6   63.2   56.6    6.7   56.8   63.9  0.186 |   55.2    7.7  0.066 |  17.6  22.2
r11__ftr3_exp2thr_both_e4_s3         in-dist  1.069   59.7   62.9   56.7    6.2   56.2   63.9  0.186 |   56.7    7.0  0.066 |  19.5  23.9
r11__ftr8_exp2thr_both_e4_s0         in-dist  1.061   59.7   66.7   60.4    6.3   54.0   63.9  0.187 |   61.9    6.2  0.082 |  16.7  21.1
r11__ftr8_exp2thr_both_e4_s1         in-dist  1.055   60.3   67.6   61.6    6.0   53.9   63.9  0.185 |   60.9    7.2  0.076 |  15.8  19.7
r11__ftr8_exp2thr_both_e4_s2         in-dist  1.041   60.5   64.4   58.6    5.8   56.2   63.9  0.188 |   59.6    6.8  0.070 |  16.7  22.4
r11__ftr8_exp2thr_both_e4_s3         in-dist  1.049   60.5   64.2   57.9    6.3   56.4   63.9  0.183 |   60.4    6.8  0.064 |  16.0  19.8
r11__ftr8_exp2thr_rob_e4_s0          in-dist  1.073   58.7   66.1   59.4    6.7   53.7   63.9  0.190 |   62.4    6.8  0.074 |  17.1  20.7
r11__ftr8_exp2thr_rob_e4_s1          in-dist  1.068   60.0   66.4   60.4    6.0   54.5   63.9  0.186 |   60.9    6.5  0.065 |  16.8  21.2
r11__ftr8_exp2thr_rob_e4_s2          in-dist  1.049   60.2   65.2   58.9    6.3   55.5   63.9  0.196 |   60.1    6.2  0.074 |  17.1  21.3
r11__ftr8_exp2thr_rob_e4_s3          in-dist  1.073   59.0   66.2   59.2    7.0   53.8   63.9  0.190 |   59.6    7.0  0.078 |  18.3  22.2
r3__ft_comb1_e9_rob_ls2_s0                    1.494   50.5   62.6   53.9    8.7   46.5   63.9  0.288 |   53.7    9.3  0.077 |  17.5  20.9
r3__ft_comb1_e9_rob_ls2_s2                    1.475   53.1   61.9   53.6    8.3   49.5   63.9  0.259 |   54.6    8.2  0.084 |  19.0  22.9
r8__ft_comb1thr_e9_rob_ls2_s0        in-dist  1.368   56.1   66.1   62.2    3.8   48.3   63.9  0.244 |   64.7    6.0  0.071 |  18.2  21.4
r8__ft_comb1thr_e9_rob_ls2_s1        in-dist  1.390   54.6   70.2   65.6    4.7   44.6   63.9  0.227 |   68.6    6.2  0.075 |  17.0  19.9
r10__ftr3_exp2_e4_s0                          1.160   56.1   57.4   48.1    9.3   57.2   63.9  0.212 |   47.6    9.3  0.072 |  17.8  22.6
r10__ftr3_exp2_e4_s1                          1.156   57.1   57.2   48.3    9.0   58.2   63.9  0.201 |   46.8    9.8  0.066 |  17.6  21.0
r10__ftr3_exp2_e4_s2                          1.165   55.9   58.2   49.4    8.8   56.3   63.9  0.218 |   48.9    9.5  0.083 |  16.9  20.1
r10__ftr3_exp2_e4_s3                          1.163   57.0   56.7   47.6    9.2   58.4   63.9  0.210 |   47.6    9.8  0.067 |  17.1  23.5
r3__ft_comb1_e9_rob_ls2_alldata_s21           1.506   48.7   63.4   56.4    7.0   42.4   63.9  0.305 |   56.6    9.5  0.093 |  17.4  21.9
  pilot jitter 0.113. same/wrong = of pilot-turn frames, % policy turned the same/opposite way; F = flight settings (mask + EMA 0.7).

### heldout_third: robustness (acc / turn_same, raw network; static_hold = % frames flight would hold)
checkpoint                                    dark        bright           hue        chswap        static      scanline | lighting same   colour same   static same
r11__ftall_exp2thr_both_e12_s0        58.1 / 63.1  58.8 / 58.9  54.2 / 64.7  56.8 / 64.6  60.2 / 61.4  63.1 / 56.9 |          61.0          64.6          59.2
r11__ftall_exp2thr_both_e12_s1        59.9 / 61.2  58.5 / 59.7  58.1 / 63.4  58.0 / 62.9  62.1 / 61.6  63.4 / 55.4 |          60.5          63.1          58.5
r11__ftall_exp2thr_both_e12_s2        58.1 / 62.4  59.1 / 60.6  54.6 / 63.1  56.9 / 64.4  61.5 / 62.2  61.7 / 56.6 |          61.5          63.7          59.4
r11__ftall_exp2thr_both_e12_s3        59.6 / 62.2  59.4 / 60.9  57.6 / 62.7  58.1 / 63.7  61.0 / 60.7  62.3 / 56.2 |          61.6          63.2          58.5
r11__ftr3_exp2thr_both_e4_s0          58.1 / 58.2  58.7 / 56.7  56.7 / 60.4  57.1 / 60.2  62.1 / 56.7  63.0 / 50.6 |          57.5          60.3          53.7
r11__ftr3_exp2thr_both_e4_s1          57.8 / 58.6  58.5 / 58.4  58.2 / 61.2  58.5 / 60.4  61.1 / 56.9  62.8 / 49.8 |          58.5          60.8          53.3
r11__ftr3_exp2thr_both_e4_s2          59.3 / 58.4  60.3 / 55.9  59.6 / 60.2  59.7 / 59.7  62.1 / 56.2  62.8 / 49.4 |          57.2          60.0          52.8
r11__ftr3_exp2thr_both_e4_s3          58.7 / 57.9  59.1 / 55.2  59.3 / 60.6  57.9 / 59.9  61.8 / 55.9  63.1 / 50.4 |          56.6          60.2          53.2
r11__ftr8_exp2thr_both_e4_s0          60.0 / 64.6  58.2 / 59.2  57.0 / 64.2  56.4 / 65.4  61.9 / 58.4  63.3 / 54.6 |          61.9          64.8          56.5
r11__ftr8_exp2thr_both_e4_s1          59.5 / 63.4  58.7 / 61.2  56.6 / 64.4  57.5 / 64.6  61.9 / 57.9  63.2 / 54.9 |          62.3          64.5          56.4
r11__ftr8_exp2thr_both_e4_s2          60.6 / 61.4  58.9 / 58.2  58.4 / 61.9  59.6 / 64.7  63.5 / 57.4  63.4 / 53.1 |          59.8          63.3          55.2
r11__ftr8_exp2thr_both_e4_s3          60.2 / 61.6  59.9 / 58.7  59.0 / 61.7  59.0 / 64.2  63.4 / 57.2  63.2 / 54.4 |          60.1          63.0          55.8
r11__ftr8_exp2thr_rob_e4_s0           59.4 / 64.9  58.3 / 56.9  55.6 / 63.6  56.3 / 66.9  61.9 / 59.1  62.7 / 55.6 |          60.9          65.2          57.3
r11__ftr8_exp2thr_rob_e4_s1           59.5 / 63.7  58.2 / 57.2  55.9 / 63.2  57.2 / 65.9  63.0 / 57.7  63.5 / 52.1 |          60.5          64.6          54.9
r11__ftr8_exp2thr_rob_e4_s2           60.3 / 62.6  59.9 / 56.4  57.9 / 63.1  57.8 / 64.7  63.2 / 57.1  63.8 / 54.1 |          59.5          63.9          55.6
r11__ftr8_exp2thr_rob_e4_s3           59.8 / 63.4  58.4 / 55.1  55.6 / 62.1  56.7 / 64.4  61.8 / 57.4  63.1 / 54.9 |          59.2          63.2          56.2
r3__ft_comb1_e9_rob_ls2_s0            49.9 / 58.4  55.9 / 50.1  47.8 / 55.7  47.8 / 55.9  55.8 / 55.4  56.8 / 48.9 |          54.2          55.8          52.2
r3__ft_comb1_e9_rob_ls2_s2            51.7 / 58.7  56.2 / 49.8  49.8 / 58.7  48.4 / 55.4  57.1 / 56.1  56.6 / 48.8 |          54.2          57.1          52.4
r8__ft_comb1thr_e9_rob_ls2_s0         56.1 / 69.6  55.9 / 59.4  52.1 / 66.2  51.8 / 67.6  59.9 / 63.9  58.8 / 57.6 |          64.5          66.9          60.7
r8__ft_comb1thr_e9_rob_ls2_s1         55.0 / 69.4  55.0 / 60.2  49.9 / 67.4  50.5 / 69.2  57.7 / 64.9  57.8 / 61.1 |          64.8          68.3          63.0
r10__ftr3_exp2_e4_s0                  54.6 / 49.1  56.9 / 48.1  54.5 / 51.9  55.1 / 50.7  59.2 / 47.8  61.3 / 43.8 |          48.6          51.3          45.8
r10__ftr3_exp2_e4_s1                  55.0 / 49.3  57.3 / 46.9  54.9 / 50.7  55.1 / 50.6  59.6 / 47.4  61.4 / 44.1 |          48.1          50.7          45.8
r10__ftr3_exp2_e4_s2                  53.4 / 50.2  56.3 / 47.4  53.7 / 51.7  53.1 / 51.1  59.0 / 48.9  60.6 / 44.8 |          48.8          51.4          46.8
r10__ftr3_exp2_e4_s3                  55.9 / 49.8  57.1 / 48.6  54.1 / 51.7  55.0 / 51.4  59.9 / 48.6  60.9 / 43.6 |          49.2          51.6          46.1
r3__ft_comb1_e9_rob_ls2_alldata_s21   47.3 / 60.2  53.7 / 53.7  47.3 / 59.1  46.7 / 59.1  53.2 / 58.2  54.4 / 51.6 |          57.0          59.1          54.9
static_hold %: clean 0, dark 0, bright 0, hue 0, chswap 0, static 0, scanline 0

Ranking on heldout_third (not SEEN), by net correct turns = sameF - wrongF (flight settings).
  Wrong-way alone would reward a model that never turns; COLLAPSE = turns on < half the pilot's turn frames.
  r8__ft_comb1thr_e9_rob_ls2_s1        net  62.4  sameF  68.6  wrongF   6.2  in-dist 
  r8__ft_comb1thr_e9_rob_ls2_s0        net  58.7  sameF  64.7  wrongF   6.0  in-dist 
  r11__ftr8_exp2thr_both_e4_s0         net  55.7  sameF  61.9  wrongF   6.2  in-dist 
  r11__ftall_exp2thr_both_e12_s0       net  55.6  sameF  61.9  wrongF   6.3  in-dist 
  r11__ftr8_exp2thr_rob_e4_s0          net  55.6  sameF  62.4  wrongF   6.8  in-dist 
  r11__ftall_exp2thr_both_e12_s3       net  54.7  sameF  61.4  wrongF   6.7  in-dist 
  r11__ftall_exp2thr_both_e12_s2       net  54.6  sameF  62.1  wrongF   7.5  in-dist 
  r11__ftr8_exp2thr_rob_e4_s1          net  54.4  sameF  60.9  wrongF   6.5  in-dist 
  r11__ftr8_exp2thr_rob_e4_s2          net  53.9  sameF  60.1  wrongF   6.2  in-dist 
  r11__ftr8_exp2thr_both_e4_s1         net  53.7  sameF  60.9  wrongF   7.2  in-dist 
  r11__ftr8_exp2thr_both_e4_s3         net  53.6  sameF  60.4  wrongF   6.8  in-dist 
  r11__ftall_exp2thr_both_e12_s1       net  53.1  sameF  60.9  wrongF   7.8  in-dist 
  r11__ftr8_exp2thr_both_e4_s2         net  52.7  sameF  59.6  wrongF   6.8  in-dist 
  r11__ftr8_exp2thr_rob_e4_s3          net  52.6  sameF  59.6  wrongF   7.0  in-dist 
  r11__ftr3_exp2thr_both_e4_s0         net  50.9  sameF  57.6  wrongF   6.7  in-dist 

### heldout_expert: clean
checkpoint                           seen      loss    acc  turnR   same  wrong   fwdP  fwdGT    jit |  sameF wrongF   jitF |    ms   p95
r11__ftall_exp2thr_both_e12_s0       ?        1.132   59.9   62.0   58.3    3.7   57.4   61.8  0.212 |   52.5    2.9  0.098 |  15.7  20.2
r11__ftall_exp2thr_both_e12_s1       ?        1.140   58.2   57.0   55.0    2.1   58.7   61.8  0.203 |   50.0    0.0  0.082 |  17.5  21.8
r11__ftall_exp2thr_both_e12_s2       ?        1.142   58.7   61.6   59.5    2.1   56.9   61.8  0.206 |   52.9    0.4  0.104 |  17.9  20.8
r11__ftall_exp2thr_both_e12_s3       ?        1.134   58.0   57.4   55.8    1.7   58.2   61.8  0.187 |   52.1    1.7  0.092 |  17.5  21.0
r11__ftr3_exp2thr_both_e4_s0         ?        1.165   56.6   53.3   52.9    0.4   60.3   61.8  0.225 |   49.6    0.0  0.085 |  18.3  22.9
r11__ftr3_exp2thr_both_e4_s1         ?        1.169   56.5   52.1   51.7    0.4   60.4   61.8  0.196 |   49.2    0.0  0.082 |  19.4  23.8
r11__ftr3_exp2thr_both_e4_s2         ?        1.160   56.5   53.3   52.9    0.4   59.9   61.8  0.234 |   48.8    0.0  0.076 |  17.6  22.2
r11__ftr3_exp2thr_both_e4_s3         ?        1.177   55.8   54.5   53.3    1.2   58.7   61.8  0.222 |   49.6    0.0  0.073 |  19.5  23.9
r11__ftr8_exp2thr_both_e4_s0         ?        1.169   56.6   52.9   52.1    0.8   60.6   61.8  0.231 |   50.0    0.0  0.079 |  16.7  21.1
r11__ftr8_exp2thr_both_e4_s1         ?        1.169   56.0   52.9   52.1    0.8   59.9   61.8  0.218 |   50.8    0.0  0.082 |  15.8  19.7
r11__ftr8_exp2thr_both_e4_s2         ?        1.161   55.8   54.5   54.1    0.4   58.7   61.8  0.231 |   49.6    0.0  0.089 |  16.7  22.4
r11__ftr8_exp2thr_both_e4_s3         ?        1.180   55.4   55.0   53.7    1.2   58.0   61.8  0.225 |   49.2    0.0  0.089 |  16.0  19.8
r11__ftr8_exp2thr_rob_e4_s0          ?        1.156   56.6   53.7   52.9    0.8   59.9   61.8  0.228 |   48.8    0.0  0.089 |  17.1  20.7
r11__ftr8_exp2thr_rob_e4_s1          ?        1.166   56.8   53.3   52.1    1.2   60.6   61.8  0.199 |   48.3    0.0  0.089 |  16.8  21.2
r11__ftr8_exp2thr_rob_e4_s2          ?        1.166   56.6   52.9   51.7    1.2   61.2   61.8  0.225 |   47.5    0.4  0.089 |  17.1  21.3
r11__ftr8_exp2thr_rob_e4_s3          ?        1.182   55.2   52.9   51.7    1.2   59.3   61.8  0.218 |   47.9    0.0  0.095 |  18.3  22.2
r3__ft_comb1_e9_rob_ls2_s0           ?        1.542   50.2   44.6   43.0    1.7   58.5   61.8  0.250 |   44.2    0.4  0.092 |  17.5  20.9
r3__ft_comb1_e9_rob_ls2_s2           ?        1.562   51.6   44.2   42.6    1.7   60.4   61.8  0.244 |   44.2    0.4  0.066 |  19.0  22.9
r8__ft_comb1thr_e9_rob_ls2_s0        ?        1.567   49.8   44.6   43.8    0.8   57.4   61.8  0.259 |   43.4    0.8  0.101 |  18.2  21.4
r8__ft_comb1thr_e9_rob_ls2_s1        ?        1.564   50.0   43.4   42.6    0.8   58.7   61.8  0.263 |   45.9    0.0  0.076 |  17.0  19.9
r10__ftr3_exp2_e4_s0                 ?        1.158   57.6   53.7   52.1    1.7   61.4   61.8  0.237 |   47.1    0.0  0.092 |  17.8  22.6
r10__ftr3_exp2_e4_s1                 ?        1.149   58.5   51.7   51.2    0.4   62.8   61.8  0.206 |   46.7    0.0  0.089 |  17.6  21.0
r10__ftr3_exp2_e4_s2                 ?        1.164   56.9   52.9   51.2    1.7   61.0   61.8  0.218 |   47.9    0.0  0.089 |  16.9  20.1
r10__ftr3_exp2_e4_s3                 ?        1.170   56.3   53.7   52.5    1.2   59.9   61.8  0.225 |   48.3    0.0  0.089 |  17.1  23.5
r3__ft_comb1_e9_rob_ls2_alldata_s21  ?        1.577   49.1   45.0   42.6    2.5   56.6   61.8  0.294 |   44.2    3.3  0.089 |  17.4  21.9
  pilot jitter 0.101. same/wrong = of pilot-turn frames, % policy turned the same/opposite way; F = flight settings (mask + EMA 0.7).

### heldout_expert: robustness (acc / turn_same, raw network; static_hold = % frames flight would hold)
checkpoint                                    dark        bright           hue        chswap        static      scanline | lighting same   colour same   static same
r11__ftall_exp2thr_both_e12_s0        57.3 / 55.0  56.5 / 55.0  59.9 / 53.7  59.3 / 54.1  57.3 / 56.6  62.1 / 50.0 |          55.0          53.9          53.3
r11__ftall_exp2thr_both_e12_s1        56.8 / 53.3  59.0 / 54.5  59.5 / 52.5  60.1 / 52.9  58.8 / 54.1  62.8 / 48.3 |          53.9          52.7          51.2
r11__ftall_exp2thr_both_e12_s2        56.5 / 56.6  56.0 / 55.4  58.2 / 53.3  59.3 / 56.6  57.6 / 54.5  61.0 / 49.2 |          56.0          55.0          51.9
r11__ftall_exp2thr_both_e12_s3        57.3 / 55.8  57.4 / 57.0  57.9 / 52.9  59.5 / 55.4  58.4 / 54.5  62.5 / 48.3 |          56.4          54.1          51.4
r11__ftr3_exp2thr_both_e4_s0          56.5 / 51.7  55.8 / 54.1  58.4 / 48.3  55.7 / 50.8  58.4 / 50.0  62.6 / 44.6 |          52.9          49.6          47.3
r11__ftr3_exp2thr_both_e4_s1          56.3 / 49.2  56.0 / 54.1  58.8 / 50.4  56.5 / 48.8  57.6 / 49.2  63.9 / 45.0 |          51.7          49.6          47.1
r11__ftr3_exp2thr_both_e4_s2          55.2 / 51.7  55.5 / 53.7  57.4 / 50.0  55.2 / 50.8  57.3 / 50.0  62.5 / 43.8 |          52.7          50.4          46.9
r11__ftr3_exp2thr_both_e4_s3          53.9 / 52.1  55.2 / 55.0  56.3 / 50.8  54.4 / 50.4  57.4 / 49.2  61.8 / 44.6 |          53.5          50.6          46.9
r11__ftr8_exp2thr_both_e4_s0          56.3 / 51.7  56.8 / 55.0  56.8 / 50.8  55.2 / 51.2  58.2 / 51.2  62.5 / 43.8 |          53.3          51.0          47.5
r11__ftr8_exp2thr_both_e4_s1          54.4 / 50.4  55.0 / 53.3  56.9 / 52.9  55.5 / 50.4  57.9 / 49.2  63.1 / 45.0 |          51.9          51.7          47.1
r11__ftr8_exp2thr_both_e4_s2          54.4 / 52.1  54.7 / 53.7  56.5 / 53.7  54.9 / 52.5  58.0 / 50.4  62.5 / 44.6 |          52.9          53.1          47.5
r11__ftr8_exp2thr_both_e4_s3          53.2 / 52.9  55.5 / 54.1  54.4 / 54.1  53.8 / 52.1  56.9 / 50.4  61.4 / 45.0 |          53.5          53.1          47.7
r11__ftr8_exp2thr_rob_e4_s0           56.0 / 52.1  56.9 / 54.5  58.5 / 49.2  56.5 / 50.4  58.4 / 50.4  64.0 / 45.9 |          53.3          49.8          48.1
r11__ftr8_exp2thr_rob_e4_s1           56.9 / 51.7  55.7 / 54.5  58.2 / 48.8  57.9 / 50.4  58.8 / 50.0  64.5 / 44.2 |          53.1          49.6          47.1
r11__ftr8_exp2thr_rob_e4_s2           56.9 / 51.7  54.9 / 52.9  57.7 / 49.2  56.5 / 49.6  58.2 / 48.8  63.6 / 44.6 |          52.3          49.4          46.7
r11__ftr8_exp2thr_rob_e4_s3           55.4 / 50.8  56.2 / 52.9  54.6 / 50.8  53.9 / 50.8  57.9 / 49.6  61.7 / 45.0 |          51.9          50.8          47.3
r3__ft_comb1_e9_rob_ls2_s0            48.1 / 42.1  49.2 / 43.0  49.4 / 40.9  52.5 / 41.7  50.9 / 43.0  55.5 / 35.5 |          42.6          41.3          39.3
r3__ft_comb1_e9_rob_ls2_s2            48.1 / 43.0  49.5 / 43.0  50.3 / 40.1  52.5 / 43.4  51.4 / 43.0  55.0 / 36.0 |          43.0          41.7          39.5
r8__ft_comb1thr_e9_rob_ls2_s0         47.0 / 42.1  48.3 / 41.3  50.2 / 40.1  50.9 / 41.3  50.8 / 40.9  54.7 / 33.9 |          41.7          40.7          37.4
r8__ft_comb1thr_e9_rob_ls2_s1         47.2 / 43.0  49.5 / 40.5  49.8 / 39.7  51.4 / 40.9  51.4 / 40.9  54.1 / 33.1 |          41.7          40.3          37.0
r10__ftr3_exp2_e4_s0                  57.9 / 50.0  56.9 / 54.5  59.3 / 49.2  57.1 / 49.6  58.8 / 50.4  65.3 / 45.0 |          52.3          49.4          47.7
r10__ftr3_exp2_e4_s1                  57.9 / 49.2  56.9 / 53.3  59.9 / 49.6  58.2 / 50.8  59.9 / 48.8  64.0 / 42.6 |          51.2          50.2          45.7
r10__ftr3_exp2_e4_s2                  56.8 / 49.2  58.4 / 52.9  59.9 / 49.2  56.0 / 48.8  58.0 / 49.6  63.4 / 44.6 |          51.0          49.0          47.1
r10__ftr3_exp2_e4_s3                  55.8 / 49.2  56.6 / 55.8  57.3 / 48.8  56.2 / 50.4  58.4 / 49.6  63.9 / 43.4 |          52.5          49.6          46.5
r3__ft_comb1_e9_rob_ls2_alldata_s21   44.6 / 43.4  48.6 / 44.6  50.0 / 41.3  49.8 / 43.0  49.5 / 43.0  55.0 / 35.5 |          44.0          42.1          39.3
static_hold %: clean 0, dark 0, bright 0, hue 0, chswap 0, static 0, scanline 0

Ranking on heldout_expert (not SEEN), by net correct turns = sameF - wrongF (flight settings).
  Wrong-way alone would reward a model that never turns; COLLAPSE = turns on < half the pilot's turn frames.
  r11__ftall_exp2thr_both_e12_s2       net  52.5  sameF  52.9  wrongF   0.4  ?       
  r11__ftr8_exp2thr_both_e4_s1         net  50.8  sameF  50.8  wrongF   0.0  ?       
  r11__ftall_exp2thr_both_e12_s3       net  50.4  sameF  52.1  wrongF   1.7  ?       
  r11__ftall_exp2thr_both_e12_s1       net  50.0  sameF  50.0  wrongF   0.0  ?       
  r11__ftr8_exp2thr_both_e4_s0         net  50.0  sameF  50.0  wrongF   0.0  ?       
  r11__ftall_exp2thr_both_e12_s0       net  49.6  sameF  52.5  wrongF   2.9  ?       
  r11__ftr3_exp2thr_both_e4_s0         net  49.6  sameF  49.6  wrongF   0.0  ?       COLLAPSE
  r11__ftr3_exp2thr_both_e4_s3         net  49.6  sameF  49.6  wrongF   0.0  ?       COLLAPSE
  r11__ftr8_exp2thr_both_e4_s2         net  49.6  sameF  49.6  wrongF   0.0  ?       COLLAPSE
  r11__ftr3_exp2thr_both_e4_s1         net  49.2  sameF  49.2  wrongF   0.0  ?       COLLAPSE
  r11__ftr8_exp2thr_both_e4_s3         net  49.2  sameF  49.2  wrongF   0.0  ?       COLLAPSE
  r11__ftr3_exp2thr_both_e4_s2         net  48.8  sameF  48.8  wrongF   0.0  ?       COLLAPSE
  r11__ftr8_exp2thr_rob_e4_s0          net  48.8  sameF  48.8  wrongF   0.0  ?       COLLAPSE
  r11__ftr8_exp2thr_rob_e4_s1          net  48.3  sameF  48.3  wrongF   0.0  ?       COLLAPSE
  r10__ftr3_exp2_e4_s3                 net  48.3  sameF  48.3  wrongF   0.0  ?       COLLAPSE
```
