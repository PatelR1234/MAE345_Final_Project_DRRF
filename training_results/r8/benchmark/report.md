```

### heldout: clean
checkpoint                           seen      loss    acc  turnR   same  wrong   fwdP  fwdGT    jit |  sameF wrongF   jitF |    ms   p95
r8__ft_comb1thr_e9_rob_ls2_s0                 1.309   61.9   52.1   51.9    0.2   61.1   59.0  0.170 |   56.7    0.0  0.038 |  18.9  22.5
r8__ft_comb1thr_e9_rob_ls2_s1                 1.306   62.6   53.5   53.5    0.0   60.8   59.0  0.166 |   58.8    0.0  0.041 |  18.7  23.1
r8__ft_oth1thr_e9_rob_ls2_s0                  1.382   49.5   50.1   49.9    0.2   43.0   59.0  0.279 |   58.1    0.6  0.044 |  18.0  21.4
r8__ft_oth1thr_e9_rob_ls2_s1                  1.385   48.4   50.5   50.1    0.4   41.4   59.0  0.253 |   61.2    0.6  0.041 |  18.7  24.8
r7__ft_oth1_e15_rob_ls2_s0                    1.366   54.2   55.7   55.3    0.4   46.7   59.0  0.273 |   64.2    0.8  0.048 |  18.5  23.3
r7__ft_oth1_e15_rob_ls2_s1                    1.373   53.8   54.5   54.1    0.4   47.5   59.0  0.265 |   62.6    1.0  0.046 |  18.7  23.9
r7__ft_oth1_e9_rob_ls2_s0                     1.368   51.2   51.3   50.9    0.4   45.3   59.0  0.259 |   59.6    0.4  0.047 |  20.7  27.9
r7__ft_oth1_e9_rob_ls2_s1                     1.373   52.0   50.9   50.3    0.6   46.2   59.0  0.278 |   61.0    0.6  0.037 |  20.1  27.7
r7__ft_othown2_e9_rob_ls2_s0                  1.406   44.0   50.5   50.5    0.0   34.2   59.0  0.258 |   63.8    0.4  0.041 |  24.2  31.4
r7__ft_othown2_e9_rob_ls2_s1                  1.406   43.9   51.7   51.5    0.2   34.0   59.0  0.239 |   63.8    0.2  0.044 |  23.4  26.1
r3__ft_comb1_e9_rob_ls2_s0                    1.305   61.7   55.3   55.1    0.2   59.8   59.0  0.128 |   59.0    0.0  0.040 |  24.1  26.5
r3__ft_comb1_e9_rob_ls2_s2                    1.304   62.2   54.3   54.1    0.2   60.3   59.0  0.172 |   59.2    0.0  0.038 |  22.8  26.3
r6__ft_comb1_e15_rob_ls2_s0                   1.327   60.8   56.7   56.1    0.6   57.3   59.0  0.133 |   60.4    0.4  0.046 |  23.5  25.3
r6__ft_comb1_e15_rob_ls2_s1                   1.309   62.0   56.3   55.9    0.4   59.3   59.0  0.134 |   60.0    0.0  0.035 |  23.1  25.3
r4__ft_comb1_e9_rob2_cons_s10                 1.292   63.6   55.1   55.1    0.0   61.9   59.0  0.157 |   58.8    0.0  0.046 |  19.9  24.0
r4__ft_comb1_e9_rob2_cons_s13                 1.290   63.0   56.1   56.1    0.0   60.7   59.0  0.162 |   61.4    0.0  0.058 |  18.1  21.7
r5__ft_oth1own2_e9_r2c_s1                     1.383   35.4   49.3   49.3    0.0   23.7   59.0  0.184 |   64.8    0.0  0.042 |  17.5  20.2
r3__ft_comb1_e9_rob_ls2_alldata_s21  SEEN     1.147   69.7   67.4   67.2    0.2   56.1   59.0  0.175 |   73.2    0.0  0.053 |  19.3  22.0
  pilot jitter 0.058. same/wrong = of pilot-turn frames, % policy turned the same/opposite way; F = flight settings (mask + EMA 0.7).

### heldout: robustness (acc / turn_same, raw network; static_hold = % frames flight would hold)
checkpoint                                    dark        bright           hue        chswap        static      scanline | lighting same   colour same   static same
r8__ft_comb1thr_e9_rob_ls2_s0         61.3 / 53.7  60.0 / 53.3  59.9 / 49.5  61.3 / 49.3  63.1 / 55.5  62.9 / 47.7 |          53.5          49.4          51.6
r8__ft_comb1thr_e9_rob_ls2_s1         62.5 / 54.5  60.0 / 53.1  61.7 / 49.5  61.8 / 50.1  63.6 / 56.9  63.1 / 49.5 |          53.8          49.8          53.2
r8__ft_oth1thr_e9_rob_ls2_s0          44.1 / 48.9  46.0 / 46.3  48.5 / 50.5  47.7 / 49.3  47.1 / 51.5  49.2 / 37.4 |          47.6          49.9          44.5
r8__ft_oth1thr_e9_rob_ls2_s1          43.2 / 48.7  45.8 / 48.1  47.4 / 49.5  45.9 / 48.7  45.8 / 51.1  47.4 / 37.4 |          48.4          49.1          44.3
r7__ft_oth1_e15_rob_ls2_s0            50.0 / 54.5  52.4 / 53.9  52.5 / 54.7  53.0 / 56.7  53.1 / 58.6  54.9 / 44.3 |          54.2          55.7          51.4
r7__ft_oth1_e15_rob_ls2_s1            50.9 / 53.3  52.2 / 53.1  53.4 / 57.1  52.8 / 56.3  54.4 / 55.7  54.4 / 40.2 |          53.2          56.7          48.0
r7__ft_oth1_e9_rob_ls2_s0             46.9 / 49.7  49.8 / 49.3  49.6 / 51.9  49.1 / 51.5  50.8 / 54.5  51.9 / 38.4 |          49.5          51.7          46.5
r7__ft_oth1_e9_rob_ls2_s1             46.9 / 50.1  49.5 / 47.3  49.5 / 53.9  48.7 / 51.7  49.1 / 52.9  51.9 / 38.0 |          48.7          52.8          45.5
r7__ft_othown2_e9_rob_ls2_s0          38.9 / 48.5  41.6 / 48.9  42.0 / 50.5  41.9 / 49.9  39.6 / 54.7  41.3 / 38.8 |          48.7          50.2          46.8
r7__ft_othown2_e9_rob_ls2_s1          39.9 / 48.5  42.0 / 50.5  43.0 / 51.1  41.3 / 51.7  42.0 / 54.5  42.0 / 39.6 |          49.5          51.4          47.1
r3__ft_comb1_e9_rob_ls2_s0            62.3 / 55.7  60.4 / 58.4  61.0 / 53.3  60.7 / 53.7  62.9 / 58.4  63.0 / 50.3 |          57.0          53.5          54.3
r3__ft_comb1_e9_rob_ls2_s2            62.2 / 55.7  60.3 / 57.9  60.5 / 53.5  61.2 / 52.3  63.7 / 60.0  63.4 / 51.1 |          56.8          52.9          55.5
r6__ft_comb1_e15_rob_ls2_s0           61.3 / 55.5  58.7 / 57.9  59.9 / 56.5  60.1 / 55.9  62.3 / 60.2  63.4 / 51.1 |          56.7          56.2          55.6
r6__ft_comb1_e15_rob_ls2_s1           63.1 / 57.3  60.3 / 57.7  60.7 / 56.7  61.8 / 55.7  63.0 / 60.4  64.3 / 51.9 |          57.5          56.2          56.1
r4__ft_comb1_e9_rob2_cons_s10         63.4 / 55.7  62.7 / 55.9  62.7 / 54.3  64.9 / 55.5  62.7 / 60.4  63.3 / 54.1 |          55.8          54.9          57.2
r4__ft_comb1_e9_rob2_cons_s13         63.8 / 57.5  63.1 / 57.3  63.2 / 53.7  64.6 / 53.7  62.9 / 60.0  63.9 / 53.5 |          57.4          53.7          56.7
r5__ft_oth1own2_e9_r2c_s1             32.2 / 49.5  33.3 / 51.7  34.7 / 49.5  33.2 / 49.1  33.1 / 52.7  32.5 / 44.5 |          50.6          49.3          48.6
r3__ft_comb1_e9_rob_ls2_alldata_s21   70.2 / 71.6  67.7 / 71.0  67.4 / 64.2  70.7 / 67.4  70.0 / 70.4  68.0 / 57.7 |          71.3          65.8          64.1
static_hold %: clean 0, dark 0, bright 0, hue 0, chswap 0, static 0, scanline 0

Ranking on heldout (not SEEN), by net correct turns = sameF - wrongF (flight settings).
  Wrong-way alone would reward a model that never turns; COLLAPSE = turns on < half the pilot's turn frames.
  r5__ft_oth1own2_e9_r2c_s1            net  64.8  sameF  64.8  wrongF   0.0          
  r7__ft_othown2_e9_rob_ls2_s1         net  63.6  sameF  63.8  wrongF   0.2          
  r7__ft_oth1_e15_rob_ls2_s0           net  63.4  sameF  64.2  wrongF   0.8          
  r7__ft_othown2_e9_rob_ls2_s0         net  63.4  sameF  63.8  wrongF   0.4          
  r7__ft_oth1_e15_rob_ls2_s1           net  61.6  sameF  62.6  wrongF   1.0          
  r4__ft_comb1_e9_rob2_cons_s13        net  61.4  sameF  61.4  wrongF   0.0          
  r8__ft_oth1thr_e9_rob_ls2_s1         net  60.6  sameF  61.2  wrongF   0.6          
  r7__ft_oth1_e9_rob_ls2_s1            net  60.4  sameF  61.0  wrongF   0.6          
  r6__ft_comb1_e15_rob_ls2_s1          net  60.0  sameF  60.0  wrongF   0.0          
  r6__ft_comb1_e15_rob_ls2_s0          net  60.0  sameF  60.4  wrongF   0.4          
  r7__ft_oth1_e9_rob_ls2_s0            net  59.2  sameF  59.6  wrongF   0.4          
  r3__ft_comb1_e9_rob_ls2_s2           net  59.2  sameF  59.2  wrongF   0.0          
  r3__ft_comb1_e9_rob_ls2_s0           net  59.0  sameF  59.0  wrongF   0.0          
  r8__ft_comb1thr_e9_rob_ls2_s1        net  58.8  sameF  58.8  wrongF   0.0          
  r4__ft_comb1_e9_rob2_cons_s10        net  58.8  sameF  58.8  wrongF   0.0          

### heldout_other: clean
checkpoint                           seen      loss    acc  turnR   same  wrong   fwdP  fwdGT    jit |  sameF wrongF   jitF |    ms   p95
r8__ft_comb1thr_e9_rob_ls2_s0                 1.357   63.4   61.3   57.0    4.2   56.2   55.1  0.209 |   63.7    4.4  0.063 |  18.9  22.5
r8__ft_comb1thr_e9_rob_ls2_s1                 1.357   62.3   62.5   58.4    4.1   53.8   55.1  0.232 |   66.1    4.6  0.061 |  18.7  23.1
r8__ft_oth1thr_e9_rob_ls2_s0         in-dist  1.330   48.1   61.0   56.2    4.8   29.2   55.1  0.306 |   66.6    8.9  0.073 |  18.0  21.4
r8__ft_oth1thr_e9_rob_ls2_s1         in-dist  1.338   48.0   61.4   56.4    5.0   28.4   55.1  0.280 |   66.1    9.9  0.059 |  18.7  24.8
r7__ft_oth1_e15_rob_ls2_s0           in-dist  1.307   52.5   63.5   59.4    4.1   33.8   55.1  0.308 |   68.2    7.1  0.084 |  18.5  23.3
r7__ft_oth1_e15_rob_ls2_s1           in-dist  1.296   53.9   64.1   59.8    4.4   35.6   55.1  0.273 |   67.6    7.1  0.079 |  18.7  23.9
r7__ft_oth1_e9_rob_ls2_s0            in-dist  1.323   50.7   62.9   57.2    5.6   32.1   55.1  0.299 |   65.5   10.8  0.064 |  20.7  27.9
r7__ft_oth1_e9_rob_ls2_s1            in-dist  1.318   52.0   62.6   56.0    6.6   33.6   55.1  0.294 |   65.6   10.8  0.074 |  20.1  27.7
r7__ft_othown2_e9_rob_ls2_s0         in-dist  1.349   45.5   60.4   56.9    3.5   23.9   55.1  0.302 |   69.5    6.5  0.079 |  24.2  31.4
r7__ft_othown2_e9_rob_ls2_s1         in-dist  1.339   43.8   61.1   57.6    3.5   21.7   55.1  0.288 |   69.8    8.2  0.076 |  23.4  26.1
r3__ft_comb1_e9_rob_ls2_s0                    1.347   64.8   65.0   60.2    4.8   55.5   55.1  0.222 |   66.6    4.4  0.067 |  24.1  26.5
r3__ft_comb1_e9_rob_ls2_s2                    1.336   65.1   65.2   60.8    4.5   55.6   55.1  0.202 |   66.1    5.2  0.064 |  22.8  26.3
r6__ft_comb1_e15_rob_ls2_s0                   1.332   64.5   64.9   61.9    3.0   54.4   55.1  0.209 |   67.5    3.5  0.062 |  23.5  25.3
r6__ft_comb1_e15_rob_ls2_s1                   1.324   64.0   65.4   61.6    3.8   54.4   55.1  0.209 |   66.6    5.0  0.071 |  23.1  25.3
r4__ft_comb1_e9_rob2_cons_s10                 1.363   63.7   64.9   59.1    5.8   56.0   55.1  0.194 |   63.1    6.4  0.057 |  19.9  24.0
r4__ft_comb1_e9_rob2_cons_s13                 1.357   63.5   64.6   57.5    7.1   56.8   55.1  0.184 |   60.6    8.2  0.060 |  18.1  21.7
r5__ft_oth1own2_e9_r2c_s1            in-dist  1.341   41.0   62.5   59.4    3.1   17.4   55.1  0.232 |   69.2    9.9  0.066 |  17.5  20.2
r3__ft_comb1_e9_rob_ls2_alldata_s21           1.343   63.5   65.6   60.4    5.2   53.4   55.1  0.230 |   65.5    5.8  0.070 |  19.3  22.0
  pilot jitter 0.040. same/wrong = of pilot-turn frames, % policy turned the same/opposite way; F = flight settings (mask + EMA 0.7).

### heldout_other: robustness (acc / turn_same, raw network; static_hold = % frames flight would hold)
checkpoint                                    dark        bright           hue        chswap        static      scanline | lighting same   colour same   static same
r8__ft_comb1thr_e9_rob_ls2_s0         60.9 / 61.4  62.1 / 54.1  60.6 / 56.8  62.0 / 58.0  63.5 / 55.6  60.3 / 43.6 |          57.8          57.4          49.6
r8__ft_comb1thr_e9_rob_ls2_s1         60.4 / 61.9  62.5 / 53.5  59.7 / 57.4  61.0 / 60.4  64.3 / 57.1  60.3 / 45.2 |          57.7          58.9          51.2
r8__ft_oth1thr_e9_rob_ls2_s0          47.2 / 56.5  47.6 / 57.8  46.7 / 52.1  45.6 / 52.6  46.9 / 52.5  44.6 / 38.4 |          57.1          52.4          45.4
r8__ft_oth1thr_e9_rob_ls2_s1          47.6 / 57.0  48.2 / 58.5  46.9 / 52.9  46.9 / 54.0  47.2 / 53.4  44.9 / 40.6 |          57.8          53.4          47.0
r7__ft_oth1_e15_rob_ls2_s0            52.0 / 58.5  53.5 / 60.1  50.6 / 54.5  49.8 / 56.1  51.2 / 56.0  50.1 / 42.8 |          59.3          55.3          49.4
r7__ft_oth1_e15_rob_ls2_s1            52.7 / 58.9  54.8 / 60.4  51.5 / 55.4  50.4 / 55.5  53.2 / 54.8  50.7 / 40.9 |          59.6          55.4          47.8
r7__ft_oth1_e9_rob_ls2_s0             50.1 / 57.4  53.4 / 58.6  49.1 / 53.2  47.8 / 54.9  50.7 / 53.2  48.4 / 38.9 |          58.0          54.1          46.1
r7__ft_oth1_e9_rob_ls2_s1             49.9 / 57.5  53.3 / 57.5  48.8 / 52.5  48.4 / 54.1  51.2 / 52.0  48.9 / 37.9 |          57.5          53.3          44.9
r7__ft_othown2_e9_rob_ls2_s0          44.5 / 58.1  43.4 / 55.8  43.3 / 53.9  42.4 / 53.5  42.5 / 53.1  38.3 / 35.4 |          56.9          53.7          44.2
r7__ft_othown2_e9_rob_ls2_s1          43.5 / 58.6  44.7 / 57.1  42.1 / 54.4  41.2 / 55.1  42.5 / 54.9  39.0 / 36.6 |          57.9          54.8          45.8
r3__ft_comb1_e9_rob_ls2_s0            62.1 / 62.9  64.7 / 56.6  62.1 / 57.8  63.1 / 61.9  65.1 / 58.5  60.6 / 45.9 |          59.8          59.8          52.2
r3__ft_comb1_e9_rob_ls2_s2            63.0 / 62.6  64.9 / 57.1  61.9 / 59.1  63.2 / 62.5  65.7 / 57.2  60.6 / 44.6 |          59.9          60.8          50.9
r6__ft_comb1_e15_rob_ls2_s0           63.1 / 63.7  65.8 / 58.9  62.5 / 59.9  62.2 / 63.2  65.2 / 59.6  61.3 / 47.6 |          61.3          61.6          53.6
r6__ft_comb1_e15_rob_ls2_s1           62.8 / 62.9  64.5 / 57.0  62.7 / 60.8  62.5 / 61.8  65.2 / 59.0  62.5 / 47.8 |          59.9          61.3          53.4
r4__ft_comb1_e9_rob2_cons_s10         62.7 / 62.0  63.9 / 53.2  64.1 / 59.5  64.0 / 62.1  64.2 / 58.1  61.7 / 50.1 |          57.6          60.8          54.1
r4__ft_comb1_e9_rob2_cons_s13         62.0 / 61.3  63.2 / 53.0  63.5 / 59.4  63.0 / 59.1  65.1 / 56.2  61.6 / 50.2 |          57.1          59.2          53.2
r5__ft_oth1own2_e9_r2c_s1             40.8 / 59.5  37.3 / 54.5  38.0 / 56.9  37.2 / 56.0  39.3 / 59.0  36.6 / 45.9 |          57.0          56.4          52.4
r3__ft_comb1_e9_rob_ls2_alldata_s21   61.1 / 63.2  63.9 / 56.4  61.3 / 59.0  62.2 / 61.6  65.0 / 57.0  60.8 / 45.8 |          59.8          60.3          51.4
static_hold %: clean 0, dark 0, bright 0, hue 0, chswap 0, static 0, scanline 0

Ranking on heldout_other (not SEEN), by net correct turns = sameF - wrongF (flight settings).
  Wrong-way alone would reward a model that never turns; COLLAPSE = turns on < half the pilot's turn frames.
  r6__ft_comb1_e15_rob_ls2_s0          net  64.0  sameF  67.5  wrongF   3.5          
  r7__ft_othown2_e9_rob_ls2_s0         net  63.0  sameF  69.5  wrongF   6.5  in-dist 
  r3__ft_comb1_e9_rob_ls2_s0           net  62.2  sameF  66.6  wrongF   4.4          
  r6__ft_comb1_e15_rob_ls2_s1          net  61.6  sameF  66.6  wrongF   5.0          
  r8__ft_comb1thr_e9_rob_ls2_s1        net  61.5  sameF  66.1  wrongF   4.6          
  r7__ft_othown2_e9_rob_ls2_s1         net  61.5  sameF  69.8  wrongF   8.2  in-dist 
  r7__ft_oth1_e15_rob_ls2_s0           net  61.1  sameF  68.2  wrongF   7.1  in-dist 
  r3__ft_comb1_e9_rob_ls2_s2           net  60.9  sameF  66.1  wrongF   5.2          
  r7__ft_oth1_e15_rob_ls2_s1           net  60.5  sameF  67.6  wrongF   7.1  in-dist 
  r3__ft_comb1_e9_rob_ls2_alldata_s21  net  59.8  sameF  65.5  wrongF   5.8          
  r5__ft_oth1own2_e9_r2c_s1            net  59.4  sameF  69.2  wrongF   9.9  in-dist 
  r8__ft_comb1thr_e9_rob_ls2_s0        net  59.4  sameF  63.7  wrongF   4.4          
  r8__ft_oth1thr_e9_rob_ls2_s0         net  57.8  sameF  66.6  wrongF   8.9  in-dist 
  r4__ft_comb1_e9_rob2_cons_s10        net  56.8  sameF  63.1  wrongF   6.4          
  r8__ft_oth1thr_e9_rob_ls2_s1         net  56.2  sameF  66.1  wrongF   9.9  in-dist 

### heldout_third: clean
checkpoint                           seen      loss    acc  turnR   same  wrong   fwdP  fwdGT    jit |  sameF wrongF   jitF |    ms   p95
r8__ft_comb1thr_e9_rob_ls2_s0        in-dist  1.368   56.1   66.1   62.2    3.8   48.3   63.9  0.244 |   64.7    6.0  0.071 |  18.9  22.5
r8__ft_comb1thr_e9_rob_ls2_s1        in-dist  1.390   54.6   70.2   65.6    4.7   44.6   63.9  0.227 |   68.6    6.2  0.075 |  18.7  23.1
r8__ft_oth1thr_e9_rob_ls2_s0         in-dist  1.413   35.2   52.7   51.1    1.7   24.6   63.9  0.344 |   59.9    4.3  0.057 |  18.0  21.4
r8__ft_oth1thr_e9_rob_ls2_s1         in-dist  1.417   34.4   54.7   52.9    1.8   23.5   63.9  0.332 |   60.4    4.3  0.064 |  18.7  24.8
r7__ft_oth1_e15_rob_ls2_s0                    1.578   38.4   53.2   47.6    5.7   32.4   63.9  0.361 |   54.1    9.5  0.092 |  18.5  23.3
r7__ft_oth1_e15_rob_ls2_s1                    1.572   35.8   50.4   46.6    3.8   29.4   63.9  0.366 |   54.9    8.5  0.097 |  18.7  23.9
r7__ft_oth1_e9_rob_ls2_s0                     1.555   33.9   53.1   48.1    5.0   26.6   63.9  0.328 |   56.1    9.0  0.093 |  20.7  27.9
r7__ft_oth1_e9_rob_ls2_s1                     1.583   32.5   52.7   47.8    5.0   23.9   63.9  0.384 |   55.7    9.5  0.101 |  20.1  27.7
r7__ft_othown2_e9_rob_ls2_s0                  1.617   21.8   49.1   44.9    4.2   11.7   63.9  0.316 |   56.7    8.8  0.110 |  24.2  31.4
r7__ft_othown2_e9_rob_ls2_s1                  1.608   24.0   49.4   45.4    4.0   14.3   63.9  0.324 |   56.6    8.5  0.116 |  23.4  26.1
r3__ft_comb1_e9_rob_ls2_s0                    1.494   50.5   62.6   53.9    8.7   46.5   63.9  0.288 |   53.7    9.3  0.077 |  24.1  26.5
r3__ft_comb1_e9_rob_ls2_s2                    1.475   53.1   61.9   53.6    8.3   49.5   63.9  0.259 |   54.6    8.2  0.084 |  22.8  26.3
r6__ft_comb1_e15_rob_ls2_s0                   1.503   51.2   62.7   53.9    8.8   47.1   63.9  0.280 |   54.9   10.1  0.109 |  23.5  25.3
r6__ft_comb1_e15_rob_ls2_s1                   1.470   55.2   59.4   51.9    7.5   52.8   63.9  0.270 |   52.6    7.3  0.095 |  23.1  25.3
r4__ft_comb1_e9_rob2_cons_s10                 1.495   47.7   68.1   61.2    6.8   39.2   63.9  0.313 |   61.4    9.8  0.100 |  19.9  24.0
r4__ft_comb1_e9_rob2_cons_s13                 1.471   52.6   64.2   58.2    6.0   46.8   63.9  0.260 |   57.9    9.0  0.080 |  18.1  21.7
r5__ft_oth1own2_e9_r2c_s1                     1.597   18.8   56.6   51.1    5.5    5.0   63.9  0.252 |   61.4    9.8  0.113 |  17.5  20.2
r3__ft_comb1_e9_rob_ls2_alldata_s21           1.506   48.7   63.4   56.4    7.0   42.4   63.9  0.305 |   56.6    9.5  0.093 |  19.3  22.0
  pilot jitter 0.113. same/wrong = of pilot-turn frames, % policy turned the same/opposite way; F = flight settings (mask + EMA 0.7).

### heldout_third: robustness (acc / turn_same, raw network; static_hold = % frames flight would hold)
checkpoint                                    dark        bright           hue        chswap        static      scanline | lighting same   colour same   static same
r8__ft_comb1thr_e9_rob_ls2_s0         56.1 / 69.6  55.9 / 59.4  52.1 / 66.2  51.8 / 67.6  59.9 / 63.9  58.8 / 57.6 |          64.5          66.9          60.7
r8__ft_comb1thr_e9_rob_ls2_s1         55.0 / 69.4  55.0 / 60.2  49.9 / 67.4  50.5 / 69.2  57.7 / 64.9  57.8 / 61.1 |          64.8          68.3          63.0
r8__ft_oth1thr_e9_rob_ls2_s0          39.4 / 53.1  37.1 / 48.6  30.0 / 54.1  32.8 / 54.6  44.4 / 49.3  44.7 / 41.9 |          50.8          54.3          45.6
r8__ft_oth1thr_e9_rob_ls2_s1          39.2 / 53.6  34.3 / 51.4  30.7 / 54.6  32.4 / 53.1  42.5 / 51.6  42.8 / 45.3 |          52.5          53.8          48.4
r7__ft_oth1_e15_rob_ls2_s0            40.6 / 48.3  40.2 / 48.4  34.5 / 48.6  35.5 / 50.2  44.6 / 47.8  46.7 / 42.9 |          48.3          49.4          45.3
r7__ft_oth1_e15_rob_ls2_s1            38.1 / 49.6  36.1 / 50.2  33.7 / 49.3  33.6 / 48.3  42.8 / 48.1  45.0 / 41.3 |          49.9          48.8          44.7
r7__ft_oth1_e9_rob_ls2_s0             36.0 / 50.1  38.6 / 49.8  31.6 / 49.1  32.9 / 49.4  40.9 / 48.8  43.0 / 43.6 |          49.9          49.3          46.2
r7__ft_oth1_e9_rob_ls2_s1             33.6 / 49.4  34.9 / 50.1  30.0 / 48.1  31.4 / 48.3  40.6 / 47.8  42.2 / 41.4 |          49.8          48.2          44.6
r7__ft_othown2_e9_rob_ls2_s0          24.0 / 49.1  23.6 / 47.3  19.1 / 43.8  22.2 / 45.8  29.1 / 46.8  28.3 / 39.8 |          48.2          44.8          43.3
r7__ft_othown2_e9_rob_ls2_s1          26.0 / 48.9  26.6 / 46.1  21.8 / 45.6  23.7 / 46.6  29.7 / 48.4  32.2 / 42.9 |          47.5          46.1          45.7
r3__ft_comb1_e9_rob_ls2_s0            49.9 / 58.4  55.9 / 50.1  47.8 / 55.7  47.8 / 55.9  55.8 / 55.4  56.8 / 48.9 |          54.2          55.8          52.2
r3__ft_comb1_e9_rob_ls2_s2            51.7 / 58.7  56.2 / 49.8  49.8 / 58.7  48.4 / 55.4  57.1 / 56.1  56.6 / 48.8 |          54.2          57.1          52.4
r6__ft_comb1_e15_rob_ls2_s0           49.8 / 56.1  54.8 / 50.7  46.5 / 55.7  46.8 / 56.4  54.4 / 53.4  55.9 / 49.9 |          53.4          56.1          51.7
r6__ft_comb1_e15_rob_ls2_s1           52.7 / 56.6  56.9 / 49.6  50.8 / 56.7  50.6 / 57.6  57.2 / 55.6  58.9 / 51.1 |          53.1          57.2          53.3
r4__ft_comb1_e9_rob2_cons_s10         44.8 / 63.1  51.8 / 58.6  44.5 / 64.4  43.6 / 64.1  50.5 / 61.9  51.5 / 59.7 |          60.8          64.2          60.8
r4__ft_comb1_e9_rob2_cons_s13         50.6 / 62.1  55.8 / 55.7  47.6 / 60.9  48.0 / 61.7  54.8 / 59.1  56.1 / 56.7 |          58.9          61.3          57.9
r5__ft_oth1own2_e9_r2c_s1             20.1 / 52.9  19.1 / 51.2  18.1 / 50.9  18.6 / 51.1  21.5 / 50.1  21.6 / 47.8 |          52.1          51.0          48.9
r3__ft_comb1_e9_rob_ls2_alldata_s21   47.3 / 60.2  53.7 / 53.7  47.3 / 59.1  46.7 / 59.1  53.2 / 58.2  54.4 / 51.6 |          57.0          59.1          54.9
static_hold %: clean 0, dark 0, bright 0, hue 0, chswap 0, static 0, scanline 0

Ranking on heldout_third (not SEEN), by net correct turns = sameF - wrongF (flight settings).
  Wrong-way alone would reward a model that never turns; COLLAPSE = turns on < half the pilot's turn frames.
  r8__ft_comb1thr_e9_rob_ls2_s1        net  62.4  sameF  68.6  wrongF   6.2  in-dist 
  r8__ft_comb1thr_e9_rob_ls2_s0        net  58.7  sameF  64.7  wrongF   6.0  in-dist 
  r8__ft_oth1thr_e9_rob_ls2_s1         net  56.1  sameF  60.4  wrongF   4.3  in-dist 
  r8__ft_oth1thr_e9_rob_ls2_s0         net  55.6  sameF  59.9  wrongF   4.3  in-dist 
  r4__ft_comb1_e9_rob2_cons_s10        net  51.6  sameF  61.4  wrongF   9.8          
  r5__ft_oth1own2_e9_r2c_s1            net  51.6  sameF  61.4  wrongF   9.8          
  r4__ft_comb1_e9_rob2_cons_s13        net  48.9  sameF  57.9  wrongF   9.0          
  r7__ft_othown2_e9_rob_ls2_s1         net  48.1  sameF  56.6  wrongF   8.5          
  r7__ft_othown2_e9_rob_ls2_s0         net  47.9  sameF  56.7  wrongF   8.8          
  r3__ft_comb1_e9_rob_ls2_alldata_s21  net  47.1  sameF  56.6  wrongF   9.5          
  r7__ft_oth1_e9_rob_ls2_s0            net  47.1  sameF  56.1  wrongF   9.0          
  r7__ft_oth1_e15_rob_ls2_s1           net  46.4  sameF  54.9  wrongF   8.5          
  r3__ft_comb1_e9_rob_ls2_s2           net  46.4  sameF  54.6  wrongF   8.2          
  r7__ft_oth1_e9_rob_ls2_s1            net  46.3  sameF  55.7  wrongF   9.5          
  r6__ft_comb1_e15_rob_ls2_s1          net  45.3  sameF  52.6  wrongF   7.3          
```
