```

### heldout: clean
checkpoint                      seen      loss    acc  turnR   same  wrong   fwdP  fwdGT    jit |  sameF wrongF   jitF |    ms   p95
r12__scr_b22t3_e12_s0                    0.982   64.4   55.1   54.3    0.8   64.7   59.0  0.104 |   53.7    0.0  0.040 |     -     -
r12__scr_b21t3_e12_s0                    0.991   64.4   58.1   57.3    0.8   62.6   59.0  0.126 |   59.2    0.4  0.048 |     -     -
r12__kd_b22t3_e12_s0                     0.957   65.9   56.3   55.7    0.6   65.1   59.0  0.112 |   55.9    0.0  0.040 |     -     -
r12__ftr8_b22t3_e5_s0                    0.988   64.5   55.9   55.5    0.4   64.0   59.0  0.112 |   55.1    0.0  0.046 |     -     -
r12__ftr8kd_b22t3_e5_s0                  0.993   65.2   56.3   56.1    0.2   64.6   59.0  0.094 |   55.3    0.0  0.030 |     -     -
r12__scr_b22t3_e12_s1                    0.972   63.6   53.9   53.1    0.8   64.8   59.0  0.106 |   53.7    0.0  0.040 |     -     -
r12__scr_b21t3_e12_s1                    0.986   64.7   56.5   55.5    1.0   64.1   59.0  0.111 |   57.1    0.0  0.041 |     -     -
r12__kd_b22t3_e12_s1                     0.963   64.7   55.3   54.7    0.6   65.0   59.0  0.099 |   55.3    0.0  0.035 |     -     -
r12__ftr8_b22t3_e5_s1                    0.999   63.6   55.5   54.9    0.6   63.6   59.0  0.106 |   55.7    0.0  0.043 |     -     -
r12__ftr8kd_b22t3_e5_s1                  0.993   64.4   56.1   55.9    0.2   64.1   59.0  0.093 |   55.7    0.0  0.031 |     -     -
r3__ft_comb1_e9_rob_ls2_s0               1.305   61.7   55.3   55.1    0.2   59.8   59.0  0.128 |   59.0    0.0  0.040 |     -     -
r3__ft_comb1_e9_rob_ls2_s2               1.304   62.2   54.3   54.1    0.2   60.3   59.0  0.172 |   59.2    0.0  0.038 |     -     -
r8__ft_comb1thr_e9_rob_ls2_s0            1.309   61.9   52.1   51.9    0.2   61.1   59.0  0.170 |   56.7    0.0  0.038 |     -     -
r8__ft_comb1thr_e9_rob_ls2_s1            1.306   62.6   53.5   53.5    0.0   60.8   59.0  0.166 |   58.8    0.0  0.041 |     -     -
r11__ftall_exp2thr_both_e12_s0           0.951   66.2   53.7   53.3    0.4   67.5   59.0  0.101 |   54.1    0.0  0.043 |     -     -
r11__ftr8_exp2thr_both_e4_s3             1.006   64.1   58.4   57.5    0.8   62.9   59.0  0.114 |   56.1    0.0  0.038 |     -     -
  pilot jitter 0.058. same/wrong = of pilot-turn frames, % policy turned the same/opposite way; F = flight settings (mask + EMA 0.7).

### heldout: robustness (acc / turn_same, raw network; static_hold = % frames flight would hold)
checkpoint                               dark        bright           hue        chswap        static      scanline | lighting same   colour same   static same
r12__scr_b22t3_e12_s0            64.2 / 56.1  64.7 / 58.1  64.6 / 55.9  64.0 / 54.9  64.7 / 59.8  64.6 / 56.1 |          57.1          55.4          57.9
r12__scr_b21t3_e12_s0            64.1 / 58.4  64.2 / 58.1  63.7 / 55.1  62.9 / 55.7  64.0 / 63.4  64.3 / 55.9 |          58.2          55.4          59.7
r12__kd_b22t3_e12_s0             65.4 / 57.1  66.4 / 60.4  65.6 / 57.5  65.6 / 57.3  65.8 / 60.4  65.7 / 55.1 |          58.8          57.4          57.7
r12__ftr8_b22t3_e5_s0            65.1 / 58.4  63.4 / 59.4  65.0 / 56.3  64.6 / 56.1  65.2 / 59.6  65.3 / 53.5 |          58.9          56.2          56.5
r12__ftr8kd_b22t3_e5_s0          64.5 / 56.5  64.0 / 57.1  65.0 / 54.3  64.4 / 53.1  65.5 / 57.3  65.0 / 49.9 |          56.8          53.7          53.6
r12__scr_b22t3_e12_s1            63.4 / 55.3  64.8 / 58.4  64.1 / 54.5  64.1 / 54.1  64.6 / 60.0  64.9 / 55.7 |          56.8          54.3          57.8
r12__scr_b21t3_e12_s1            63.6 / 56.5  63.8 / 59.0  64.9 / 56.9  64.8 / 57.3  64.1 / 61.2  64.9 / 58.4 |          57.7          57.1          59.8
r12__kd_b22t3_e12_s1             65.3 / 58.1  66.0 / 59.8  65.5 / 56.5  65.9 / 56.5  65.4 / 60.8  66.2 / 55.1 |          59.0          56.5          57.9
r12__ftr8_b22t3_e5_s1            63.8 / 57.7  63.3 / 59.6  64.1 / 57.1  63.6 / 56.3  65.0 / 60.2  64.7 / 54.7 |          58.7          56.7          57.4
r12__ftr8kd_b22t3_e5_s1          65.0 / 58.6  65.5 / 59.6  64.1 / 56.3  64.6 / 55.5  64.6 / 58.1  65.5 / 51.3 |          59.1          55.9          54.7
r3__ft_comb1_e9_rob_ls2_s0       62.3 / 55.7  60.4 / 58.4  61.0 / 53.3  60.7 / 53.7  62.9 / 58.4  63.0 / 50.3 |          57.0          53.5          54.3
r3__ft_comb1_e9_rob_ls2_s2       62.2 / 55.7  60.3 / 57.9  60.5 / 53.5  61.2 / 52.3  63.7 / 60.0  63.4 / 51.1 |          56.8          52.9          55.5
r8__ft_comb1thr_e9_rob_ls2_s0    61.3 / 53.7  60.0 / 53.3  59.9 / 49.5  61.3 / 49.3  63.1 / 55.5  62.9 / 47.7 |          53.5          49.4          51.6
r8__ft_comb1thr_e9_rob_ls2_s1    62.5 / 54.5  60.0 / 53.1  61.7 / 49.5  61.8 / 50.1  63.6 / 56.9  63.1 / 49.5 |          53.8          49.8          53.2
r11__ftall_exp2thr_both_e12_s0   67.3 / 55.7  66.9 / 55.7  65.4 / 54.7  66.0 / 54.7  65.4 / 56.9  66.8 / 54.5 |          55.7          54.7          55.7
r11__ftr8_exp2thr_both_e4_s3     62.2 / 58.1  62.4 / 61.0  63.1 / 56.7  63.5 / 56.3  63.5 / 56.9  64.4 / 50.7 |          59.6          56.5          53.8
static_hold %: clean 0, dark 0, bright 0, hue 0, chswap 0, static 0, scanline 0

Ranking on heldout (not SEEN), by net correct turns = sameF - wrongF (flight settings).
  Wrong-way alone would reward a model that never turns; COLLAPSE = turns on < half the pilot's turn frames.
  r3__ft_comb1_e9_rob_ls2_s2      net  59.2  sameF  59.2  wrongF   0.0          
  r3__ft_comb1_e9_rob_ls2_s0      net  59.0  sameF  59.0  wrongF   0.0          
  r12__scr_b21t3_e12_s0           net  58.8  sameF  59.2  wrongF   0.4          
  r8__ft_comb1thr_e9_rob_ls2_s1   net  58.8  sameF  58.8  wrongF   0.0          
  r12__scr_b21t3_e12_s1           net  57.1  sameF  57.1  wrongF   0.0          
  r8__ft_comb1thr_e9_rob_ls2_s0   net  56.7  sameF  56.7  wrongF   0.0          
  r11__ftr8_exp2thr_both_e4_s3    net  56.1  sameF  56.1  wrongF   0.0          
  r12__kd_b22t3_e12_s0            net  55.9  sameF  55.9  wrongF   0.0          
  r12__ftr8_b22t3_e5_s1           net  55.7  sameF  55.7  wrongF   0.0          
  r12__ftr8kd_b22t3_e5_s1         net  55.7  sameF  55.7  wrongF   0.0          
  r12__ftr8kd_b22t3_e5_s0         net  55.3  sameF  55.3  wrongF   0.0          
  r12__kd_b22t3_e12_s1            net  55.3  sameF  55.3  wrongF   0.0          
  r12__ftr8_b22t3_e5_s0           net  55.1  sameF  55.1  wrongF   0.0          
  r11__ftall_exp2thr_both_e12_s0  net  54.1  sameF  54.1  wrongF   0.0          
  r12__scr_b22t3_e12_s0           net  53.7  sameF  53.7  wrongF   0.0          

### heldout_other: clean
checkpoint                      seen      loss    acc  turnR   same  wrong   fwdP  fwdGT    jit |  sameF wrongF   jitF |    ms   p95
r12__scr_b22t3_e12_s0                    0.990   66.9   68.9   67.0    1.9   57.1   55.1  0.132 |   69.9    1.0  0.051 |     -     -
r12__scr_b21t3_e12_s0                    0.995   67.2   70.5   68.8    1.8   56.6   55.1  0.139 |   69.4    1.2  0.059 |     -     -
r12__kd_b22t3_e12_s0                     0.989   68.0   67.6   66.2    1.4   58.8   55.1  0.117 |   65.6    1.6  0.047 |     -     -
r12__ftr8_b22t3_e5_s0                    1.022   64.7   70.5   66.2    4.2   55.3   55.1  0.170 |   67.8    3.4  0.071 |     -     -
r12__ftr8kd_b22t3_e5_s0                  1.013   66.5   66.4   63.4    3.0   59.6   55.1  0.156 |   65.8    2.4  0.060 |     -     -
r12__scr_b22t3_e12_s1                    1.003   67.1   70.1   68.1    2.0   56.4   55.1  0.144 |   69.6    0.9  0.048 |     -     -
r12__scr_b21t3_e12_s1                    1.000   67.0   71.4   69.1    2.2   55.1   55.1  0.126 |   71.6    2.2  0.056 |     -     -
r12__kd_b22t3_e12_s1                     0.994   67.6   69.4   67.8    1.6   57.5   55.1  0.118 |   67.8    2.1  0.051 |     -     -
r12__ftr8_b22t3_e5_s1                    1.029   64.0   70.5   67.9    2.6   54.6   55.1  0.169 |   69.2    2.5  0.065 |     -     -
r12__ftr8kd_b22t3_e5_s1                  1.024   65.7   68.2   65.2    3.0   58.0   55.1  0.150 |   68.5    2.2  0.057 |     -     -
r3__ft_comb1_e9_rob_ls2_s0               1.347   64.8   65.0   60.2    4.8   55.5   55.1  0.222 |   66.6    4.4  0.067 |     -     -
r3__ft_comb1_e9_rob_ls2_s2               1.336   65.1   65.2   60.8    4.5   55.6   55.1  0.202 |   66.1    5.2  0.064 |     -     -
r8__ft_comb1thr_e9_rob_ls2_s0            1.357   63.4   61.3   57.0    4.2   56.2   55.1  0.209 |   63.7    4.4  0.063 |     -     -
r8__ft_comb1thr_e9_rob_ls2_s1            1.357   62.3   62.5   58.4    4.1   53.8   55.1  0.232 |   66.1    4.6  0.061 |     -     -
r11__ftall_exp2thr_both_e12_s0           0.997   65.1   66.0   63.0    3.0   58.5   55.1  0.139 |   62.7    2.9  0.054 |     -     -
r11__ftr8_exp2thr_both_e4_s3             1.017   63.3   69.6   64.8    4.9   54.8   55.1  0.162 |   66.2    4.9  0.073 |     -     -
  pilot jitter 0.040. same/wrong = of pilot-turn frames, % policy turned the same/opposite way; F = flight settings (mask + EMA 0.7).

### heldout_other: robustness (acc / turn_same, raw network; static_hold = % frames flight would hold)
checkpoint                               dark        bright           hue        chswap        static      scanline | lighting same   colour same   static same
r12__scr_b22t3_e12_s0            64.8 / 65.1  68.1 / 67.8  65.0 / 62.5  64.4 / 63.7  67.0 / 66.2  64.0 / 57.2 |          66.4          63.1          61.8
r12__scr_b21t3_e12_s0            64.9 / 68.1  66.7 / 65.0  64.9 / 63.2  64.8 / 65.0  67.5 / 67.5  63.0 / 57.1 |          66.6          64.1          62.3
r12__kd_b22t3_e12_s0             67.2 / 67.1  67.8 / 66.2  65.9 / 61.9  65.8 / 64.1  67.9 / 64.6  63.8 / 55.1 |          66.7          63.0          59.9
r12__ftr8_b22t3_e5_s0            64.2 / 66.6  66.2 / 66.1  63.3 / 63.4  63.7 / 63.4  66.1 / 63.0  62.8 / 53.9 |          66.4          63.4          58.4
r12__ftr8kd_b22t3_e5_s0          65.4 / 61.6  67.2 / 60.4  63.8 / 60.1  64.4 / 61.0  69.3 / 60.4  65.3 / 50.4 |          61.0          60.6          55.4
r12__scr_b22t3_e12_s1            65.8 / 67.5  67.4 / 68.1  64.7 / 63.2  64.6 / 64.4  66.4 / 66.0  63.1 / 57.9 |          67.8          63.8          61.9
r12__scr_b21t3_e12_s1            66.8 / 69.9  67.4 / 66.9  65.3 / 65.2  64.7 / 66.2  67.1 / 67.6  63.3 / 58.9 |          68.4          65.8          63.2
r12__kd_b22t3_e12_s1             67.1 / 68.0  68.4 / 67.6  66.0 / 63.6  65.6 / 64.4  67.7 / 66.0  63.3 / 57.0 |          67.8          64.0          61.5
r12__ftr8_b22t3_e5_s1            64.4 / 68.4  65.6 / 67.6  61.6 / 64.0  62.2 / 64.5  65.4 / 65.5  62.0 / 54.2 |          68.0          64.2          59.9
r12__ftr8kd_b22t3_e5_s1          64.8 / 66.0  66.5 / 64.1  64.2 / 62.7  64.0 / 64.2  67.0 / 64.2  63.0 / 52.8 |          65.1          63.5          58.5
r3__ft_comb1_e9_rob_ls2_s0       62.1 / 62.9  64.7 / 56.6  62.1 / 57.8  63.1 / 61.9  65.1 / 58.5  60.6 / 45.9 |          59.8          59.8          52.2
r3__ft_comb1_e9_rob_ls2_s2       63.0 / 62.6  64.9 / 57.1  61.9 / 59.1  63.2 / 62.5  65.7 / 57.2  60.6 / 44.6 |          59.9          60.8          50.9
r8__ft_comb1thr_e9_rob_ls2_s0    60.9 / 61.4  62.1 / 54.1  60.6 / 56.8  62.0 / 58.0  63.5 / 55.6  60.3 / 43.6 |          57.8          57.4          49.6
r8__ft_comb1thr_e9_rob_ls2_s1    60.4 / 61.9  62.5 / 53.5  59.7 / 57.4  61.0 / 60.4  64.3 / 57.1  60.3 / 45.2 |          57.7          58.9          51.2
r11__ftall_exp2thr_both_e12_s0   64.2 / 62.9  66.0 / 63.6  64.0 / 59.4  63.1 / 61.8  65.4 / 63.0  63.0 / 55.6 |          63.2          60.6          59.3
r11__ftr8_exp2thr_both_e4_s3     63.1 / 65.6  65.2 / 64.1  61.0 / 61.5  61.3 / 62.3  65.4 / 62.4  62.3 / 52.1 |          64.9          61.9          57.2
static_hold %: clean 0, dark 0, bright 0, hue 0, chswap 0, static 0, scanline 0

Ranking on heldout_other (not SEEN), by net correct turns = sameF - wrongF (flight settings).
  Wrong-way alone would reward a model that never turns; COLLAPSE = turns on < half the pilot's turn frames.
  r12__scr_b21t3_e12_s1           net  69.4  sameF  71.6  wrongF   2.2          
  r12__scr_b22t3_e12_s0           net  68.9  sameF  69.9  wrongF   1.0          
  r12__scr_b22t3_e12_s1           net  68.8  sameF  69.6  wrongF   0.9          
  r12__scr_b21t3_e12_s0           net  68.1  sameF  69.4  wrongF   1.2          
  r12__ftr8_b22t3_e5_s1           net  66.8  sameF  69.2  wrongF   2.5          
  r12__ftr8kd_b22t3_e5_s1         net  66.2  sameF  68.5  wrongF   2.2          
  r12__kd_b22t3_e12_s1            net  65.6  sameF  67.8  wrongF   2.1          
  r12__ftr8_b22t3_e5_s0           net  64.4  sameF  67.8  wrongF   3.4          
  r12__kd_b22t3_e12_s0            net  64.0  sameF  65.6  wrongF   1.6          
  r12__ftr8kd_b22t3_e5_s0         net  63.4  sameF  65.8  wrongF   2.4          
  r3__ft_comb1_e9_rob_ls2_s0      net  62.2  sameF  66.6  wrongF   4.4          
  r8__ft_comb1thr_e9_rob_ls2_s1   net  61.5  sameF  66.1  wrongF   4.6          
  r11__ftr8_exp2thr_both_e4_s3    net  61.4  sameF  66.2  wrongF   4.9          
  r3__ft_comb1_e9_rob_ls2_s2      net  60.9  sameF  66.1  wrongF   5.2          
  r11__ftall_exp2thr_both_e12_s0  net  59.9  sameF  62.7  wrongF   2.9          

### heldout_third: clean
checkpoint                      seen      loss    acc  turnR   same  wrong   fwdP  fwdGT    jit |  sameF wrongF   jitF |    ms   p95
r12__scr_b22t3_e12_s0                    1.061   58.8   63.9   58.4    5.5   54.6   63.9  0.180 |   57.6    6.0  0.080 |     -     -
r12__scr_b21t3_e12_s0                    1.047   59.7   63.6   58.1    5.5   55.8   63.9  0.169 |   57.2    5.8  0.066 |     -     -
r12__kd_b22t3_e12_s0                     1.051   61.0   68.1   63.1    5.0   53.7   63.9  0.165 |   62.1    4.7  0.078 |     -     -
r12__ftr8_b22t3_e5_s0                    1.061   60.4   67.6   62.1    5.5   53.9   63.9  0.186 |   59.6    6.5  0.068 |     -     -
r12__ftr8kd_b22t3_e5_s0                  1.061   61.3   67.1   61.9    5.2   54.9   63.9  0.169 |   62.6    6.7  0.077 |     -     -
r12__scr_b22t3_e12_s1                    1.048   60.1   65.4   60.9    4.5   54.4   63.9  0.180 |   59.9    5.0  0.089 |     -     -
r12__scr_b21t3_e12_s1                    1.062   59.6   63.2   58.2    5.0   55.9   63.9  0.169 |   57.1    5.3  0.072 |     -     -
r12__kd_b22t3_e12_s1                     1.058   59.9   67.4   61.7    5.7   53.4   63.9  0.176 |   60.6    5.8  0.087 |     -     -
r12__ftr8_b22t3_e5_s1                    1.066   59.3   67.4   62.2    5.2   52.6   63.9  0.186 |   60.7    5.7  0.074 |     -     -
r12__ftr8kd_b22t3_e5_s1                  1.067   60.1   69.4   63.6    5.8   52.5   63.9  0.194 |   64.2    6.2  0.074 |     -     -
r3__ft_comb1_e9_rob_ls2_s0               1.494   50.5   62.6   53.9    8.7   46.5   63.9  0.288 |   53.7    9.3  0.077 |     -     -
r3__ft_comb1_e9_rob_ls2_s2               1.475   53.1   61.9   53.6    8.3   49.5   63.9  0.259 |   54.6    8.2  0.084 |     -     -
r8__ft_comb1thr_e9_rob_ls2_s0   in-dist  1.368   56.1   66.1   62.2    3.8   48.3   63.9  0.244 |   64.7    6.0  0.071 |     -     -
r8__ft_comb1thr_e9_rob_ls2_s1   in-dist  1.390   54.6   70.2   65.6    4.7   44.6   63.9  0.227 |   68.6    6.2  0.075 |     -     -
r11__ftall_exp2thr_both_e12_s0  in-dist  1.068   59.3   69.4   62.4    7.0   51.9   63.9  0.192 |   61.9    6.3  0.079 |     -     -
r11__ftr8_exp2thr_both_e4_s3    in-dist  1.049   60.5   64.2   57.9    6.3   56.4   63.9  0.183 |   60.4    6.8  0.064 |     -     -
  pilot jitter 0.113. same/wrong = of pilot-turn frames, % policy turned the same/opposite way; F = flight settings (mask + EMA 0.7).

### heldout_third: robustness (acc / turn_same, raw network; static_hold = % frames flight would hold)
checkpoint                               dark        bright           hue        chswap        static      scanline | lighting same   colour same   static same
r12__scr_b22t3_e12_s0            57.9 / 61.2  60.4 / 60.1  56.7 / 60.4  56.9 / 61.6  60.5 / 61.2  62.2 / 60.6 |          60.6          61.0          60.9
r12__scr_b21t3_e12_s0            60.5 / 60.6  60.9 / 60.2  58.2 / 62.4  58.1 / 62.4  61.2 / 63.9  62.4 / 61.4 |          60.4          62.4          62.6
r12__kd_b22t3_e12_s0             60.6 / 64.6  61.1 / 63.1  58.7 / 65.2  59.9 / 64.2  61.4 / 63.9  63.2 / 61.6 |          63.8          64.7          62.7
r12__ftr8_b22t3_e5_s0            59.5 / 65.6  59.0 / 59.4  56.2 / 65.6  56.5 / 65.1  61.2 / 61.6  62.6 / 56.7 |          62.5          65.3          59.2
r12__ftr8kd_b22t3_e5_s0          61.2 / 66.6  59.8 / 61.9  59.3 / 65.6  58.7 / 66.4  62.7 / 60.7  63.6 / 58.7 |          64.2          66.0          59.7
r12__scr_b22t3_e12_s1            59.4 / 60.7  59.3 / 62.7  56.0 / 63.7  56.9 / 63.4  60.9 / 61.2  62.1 / 56.9 |          61.7          63.6          59.1
r12__scr_b21t3_e12_s1            58.8 / 61.9  60.8 / 60.6  57.7 / 62.7  57.3 / 61.9  61.0 / 64.4  62.7 / 59.9 |          61.2          62.3          62.1
r12__kd_b22t3_e12_s1             59.9 / 63.9  59.9 / 61.1  57.8 / 62.4  58.5 / 63.4  61.1 / 62.7  62.6 / 60.7 |          62.5          62.9          61.7
r12__ftr8_b22t3_e5_s1            60.1 / 65.9  57.9 / 60.6  56.8 / 65.6  56.3 / 66.4  61.4 / 61.6  62.6 / 57.2 |          63.2          66.0          59.4
r12__ftr8kd_b22t3_e5_s1          60.3 / 67.6  59.3 / 61.9  57.8 / 67.1  56.8 / 67.6  62.0 / 62.7  63.3 / 60.4 |          64.7          67.3          61.6
r3__ft_comb1_e9_rob_ls2_s0       49.9 / 58.4  55.9 / 50.1  47.8 / 55.7  47.8 / 55.9  55.8 / 55.4  56.8 / 48.9 |          54.2          55.8          52.2
r3__ft_comb1_e9_rob_ls2_s2       51.7 / 58.7  56.2 / 49.8  49.8 / 58.7  48.4 / 55.4  57.1 / 56.1  56.6 / 48.8 |          54.2          57.1          52.4
r8__ft_comb1thr_e9_rob_ls2_s0    56.1 / 69.6  55.9 / 59.4  52.1 / 66.2  51.8 / 67.6  59.9 / 63.9  58.8 / 57.6 |          64.5          66.9          60.7
r8__ft_comb1thr_e9_rob_ls2_s1    55.0 / 69.4  55.0 / 60.2  49.9 / 67.4  50.5 / 69.2  57.7 / 64.9  57.8 / 61.1 |          64.8          68.3          63.0
r11__ftall_exp2thr_both_e12_s0   58.1 / 63.1  58.8 / 58.9  54.2 / 64.7  56.8 / 64.6  60.2 / 61.4  63.1 / 56.9 |          61.0          64.6          59.2
r11__ftr8_exp2thr_both_e4_s3     60.2 / 61.6  59.9 / 58.7  59.0 / 61.7  59.0 / 64.2  63.4 / 57.2  63.2 / 54.4 |          60.1          63.0          55.8
static_hold %: clean 0, dark 0, bright 0, hue 0, chswap 0, static 0, scanline 0

Ranking on heldout_third (not SEEN), by net correct turns = sameF - wrongF (flight settings).
  Wrong-way alone would reward a model that never turns; COLLAPSE = turns on < half the pilot's turn frames.
  r8__ft_comb1thr_e9_rob_ls2_s1   net  62.4  sameF  68.6  wrongF   6.2  in-dist 
  r8__ft_comb1thr_e9_rob_ls2_s0   net  58.7  sameF  64.7  wrongF   6.0  in-dist 
  r12__ftr8kd_b22t3_e5_s1         net  58.1  sameF  64.2  wrongF   6.2          
  r12__kd_b22t3_e12_s0            net  57.4  sameF  62.1  wrongF   4.7          
  r12__ftr8kd_b22t3_e5_s0         net  55.9  sameF  62.6  wrongF   6.7          
  r11__ftall_exp2thr_both_e12_s0  net  55.6  sameF  61.9  wrongF   6.3  in-dist 
  r12__ftr8_b22t3_e5_s1           net  55.1  sameF  60.7  wrongF   5.7          
  r12__scr_b22t3_e12_s1           net  54.9  sameF  59.9  wrongF   5.0          
  r12__kd_b22t3_e12_s1            net  54.7  sameF  60.6  wrongF   5.8          
  r11__ftr8_exp2thr_both_e4_s3    net  53.6  sameF  60.4  wrongF   6.8  in-dist 
  r12__ftr8_b22t3_e5_s0           net  53.1  sameF  59.6  wrongF   6.5          
  r12__scr_b21t3_e12_s1           net  51.7  sameF  57.1  wrongF   5.3          
  r12__scr_b22t3_e12_s0           net  51.6  sameF  57.6  wrongF   6.0          
  r12__scr_b21t3_e12_s0           net  51.4  sameF  57.2  wrongF   5.8          
  r3__ft_comb1_e9_rob_ls2_s2      net  46.4  sameF  54.6  wrongF   8.2          

### heldout_expert: clean
checkpoint                      seen      loss    acc  turnR   same  wrong   fwdP  fwdGT    jit |  sameF wrongF   jitF |    ms   p95
r12__scr_b22t3_e12_s0           ?        1.156   57.4   58.7   54.5    4.1   57.7   61.8  0.231 |   50.0    3.3  0.120 |     -     -
r12__scr_b21t3_e12_s0           ?        1.185   56.8   59.5   57.0    2.5   56.6   61.8  0.209 |   52.1    1.7  0.104 |     -     -
r12__kd_b22t3_e12_s0            ?        1.140   58.2   54.5   52.5    2.1   61.0   61.8  0.161 |   50.0    0.0  0.082 |     -     -
r12__ftr8_b22t3_e5_s0           ?        1.178   55.7   54.5   52.9    1.7   59.8   61.8  0.209 |   47.5    0.0  0.095 |     -     -
r12__ftr8kd_b22t3_e5_s0         ?        1.168   57.6   47.5   47.1    0.4   65.3   61.8  0.165 |   46.3    0.0  0.073 |     -     -
r12__scr_b22t3_e12_s1           ?        1.136   58.4   57.4   55.0    2.5   59.0   61.8  0.225 |   50.0    2.1  0.114 |     -     -
r12__scr_b21t3_e12_s1           ?        1.174   57.1   56.2   54.5    1.7   58.8   61.8  0.190 |   48.8    0.0  0.089 |     -     -
r12__kd_b22t3_e12_s1            ?        1.127   58.7   52.9   52.5    0.4   61.8   61.8  0.161 |   48.3    0.0  0.070 |     -     -
r12__ftr8_b22t3_e5_s1           ?        1.170   55.8   56.2   55.0    1.2   58.4   61.8  0.206 |   50.0    0.0  0.114 |     -     -
r12__ftr8kd_b22t3_e5_s1         ?        1.170   57.1   52.9   52.5    0.4   61.4   61.8  0.171 |   48.8    0.0  0.070 |     -     -
r3__ft_comb1_e9_rob_ls2_s0      ?        1.542   50.2   44.6   43.0    1.7   58.5   61.8  0.250 |   44.2    0.4  0.092 |     -     -
r3__ft_comb1_e9_rob_ls2_s2      ?        1.562   51.6   44.2   42.6    1.7   60.4   61.8  0.244 |   44.2    0.4  0.066 |     -     -
r8__ft_comb1thr_e9_rob_ls2_s0   ?        1.567   49.8   44.6   43.8    0.8   57.4   61.8  0.259 |   43.4    0.8  0.101 |     -     -
r8__ft_comb1thr_e9_rob_ls2_s1   ?        1.564   50.0   43.4   42.6    0.8   58.7   61.8  0.263 |   45.9    0.0  0.076 |     -     -
r11__ftall_exp2thr_both_e12_s0  ?        1.132   59.9   62.0   58.3    3.7   57.4   61.8  0.212 |   52.5    2.9  0.098 |     -     -
r11__ftr8_exp2thr_both_e4_s3    ?        1.180   55.4   55.0   53.7    1.2   58.0   61.8  0.225 |   49.2    0.0  0.089 |     -     -
  pilot jitter 0.101. same/wrong = of pilot-turn frames, % policy turned the same/opposite way; F = flight settings (mask + EMA 0.7).

### heldout_expert: robustness (acc / turn_same, raw network; static_hold = % frames flight would hold)
checkpoint                               dark        bright           hue        chswap        static      scanline | lighting same   colour same   static same
r12__scr_b22t3_e12_s0            57.1 / 56.6  57.3 / 56.6  59.6 / 55.0  58.5 / 55.0  55.4 / 54.1  60.9 / 49.6 |          56.6          55.0          51.9
r12__scr_b21t3_e12_s0            55.0 / 55.8  57.1 / 55.0  57.9 / 52.1  56.9 / 54.1  56.5 / 57.4  58.4 / 48.3 |          55.4          53.1          52.9
r12__kd_b22t3_e12_s0             58.2 / 52.5  59.1 / 53.3  59.8 / 52.9  59.3 / 52.5  58.4 / 52.1  61.4 / 46.7 |          52.9          52.7          49.4
r12__ftr8_b22t3_e5_s0            56.2 / 51.2  53.9 / 55.0  55.8 / 50.0  56.2 / 50.8  57.1 / 51.2  62.1 / 45.0 |          53.1          50.4          48.1
r12__ftr8kd_b22t3_e5_s0          57.1 / 46.7  55.0 / 45.9  58.7 / 44.6  58.2 / 44.6  57.1 / 43.8  62.1 / 39.3 |          46.3          44.6          41.5
r12__scr_b22t3_e12_s1            57.6 / 54.5  56.0 / 56.6  59.8 / 52.1  59.6 / 54.1  57.7 / 53.7  59.5 / 53.7 |          55.6          53.1          53.7
r12__scr_b21t3_e12_s1            54.7 / 52.9  53.6 / 55.4  56.5 / 49.2  58.0 / 51.2  55.7 / 54.1  59.9 / 50.0 |          54.1          50.2          52.1
r12__kd_b22t3_e12_s1             58.4 / 51.2  58.7 / 54.1  58.4 / 50.8  59.9 / 50.8  58.0 / 52.5  61.5 / 46.3 |          52.7          50.8          49.4
r12__ftr8_b22t3_e5_s1            56.8 / 56.2  54.6 / 54.1  55.5 / 53.3  54.6 / 52.5  56.5 / 51.7  60.9 / 47.9 |          55.2          52.9          49.8
r12__ftr8kd_b22t3_e5_s1          55.0 / 51.2  56.0 / 52.1  57.3 / 47.5  57.4 / 50.4  56.5 / 48.8  61.2 / 43.8 |          51.7          49.0          46.3
r3__ft_comb1_e9_rob_ls2_s0       48.1 / 42.1  49.2 / 43.0  49.4 / 40.9  52.5 / 41.7  50.9 / 43.0  55.5 / 35.5 |          42.6          41.3          39.3
r3__ft_comb1_e9_rob_ls2_s2       48.1 / 43.0  49.5 / 43.0  50.3 / 40.1  52.5 / 43.4  51.4 / 43.0  55.0 / 36.0 |          43.0          41.7          39.5
r8__ft_comb1thr_e9_rob_ls2_s0    47.0 / 42.1  48.3 / 41.3  50.2 / 40.1  50.9 / 41.3  50.8 / 40.9  54.7 / 33.9 |          41.7          40.7          37.4
r8__ft_comb1thr_e9_rob_ls2_s1    47.2 / 43.0  49.5 / 40.5  49.8 / 39.7  51.4 / 40.9  51.4 / 40.9  54.1 / 33.1 |          41.7          40.3          37.0
r11__ftall_exp2thr_both_e12_s0   57.3 / 55.0  56.5 / 55.0  59.9 / 53.7  59.3 / 54.1  57.3 / 56.6  62.1 / 50.0 |          55.0          53.9          53.3
r11__ftr8_exp2thr_both_e4_s3     53.2 / 52.9  55.5 / 54.1  54.4 / 54.1  53.8 / 52.1  56.9 / 50.4  61.4 / 45.0 |          53.5          53.1          47.7
static_hold %: clean 0, dark 0, bright 0, hue 0, chswap 0, static 0, scanline 0

Ranking on heldout_expert (not SEEN), by net correct turns = sameF - wrongF (flight settings).
  Wrong-way alone would reward a model that never turns; COLLAPSE = turns on < half the pilot's turn frames.
  r12__scr_b21t3_e12_s0           net  50.4  sameF  52.1  wrongF   1.7  ?       
  r12__kd_b22t3_e12_s0            net  50.0  sameF  50.0  wrongF   0.0  ?       
  r12__ftr8_b22t3_e5_s1           net  50.0  sameF  50.0  wrongF   0.0  ?       
  r11__ftall_exp2thr_both_e12_s0  net  49.6  sameF  52.5  wrongF   2.9  ?       
  r11__ftr8_exp2thr_both_e4_s3    net  49.2  sameF  49.2  wrongF   0.0  ?       COLLAPSE
  r12__scr_b21t3_e12_s1           net  48.8  sameF  48.8  wrongF   0.0  ?       COLLAPSE
  r12__ftr8kd_b22t3_e5_s1         net  48.8  sameF  48.8  wrongF   0.0  ?       COLLAPSE
  r12__kd_b22t3_e12_s1            net  48.3  sameF  48.3  wrongF   0.0  ?       COLLAPSE
  r12__scr_b22t3_e12_s1           net  47.9  sameF  50.0  wrongF   2.1  ?       
  r12__ftr8_b22t3_e5_s0           net  47.5  sameF  47.5  wrongF   0.0  ?       COLLAPSE
  r12__scr_b22t3_e12_s0           net  46.7  sameF  50.0  wrongF   3.3  ?       
  r12__ftr8kd_b22t3_e5_s0         net  46.3  sameF  46.3  wrongF   0.0  ?       COLLAPSE
  r8__ft_comb1thr_e9_rob_ls2_s1   net  45.9  sameF  45.9  wrongF   0.0  ?       COLLAPSE
  r3__ft_comb1_e9_rob_ls2_s0      net  43.8  sameF  44.2  wrongF   0.4  ?       COLLAPSE
  r3__ft_comb1_e9_rob_ls2_s2      net  43.8  sameF  44.2  wrongF   0.4  ?       COLLAPSE
```
