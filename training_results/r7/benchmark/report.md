```

### heldout: clean
checkpoint                           seen      loss    acc  turnR   same  wrong   fwdP  fwdGT    jit |  sameF wrongF   jitF |    ms   p95
r7__ft_oth1_e15_rob_ls2_s0                    1.366   54.2   55.7   55.3    0.4   46.7   59.0  0.273 |   64.2    0.8  0.048 |  14.9  17.4
r7__ft_oth1_e15_rob_ls2_s1                    1.373   53.8   54.5   54.1    0.4   47.5   59.0  0.265 |   62.6    1.0  0.046 |  14.5  19.0
r7__ft_oth1_e9_rob_ls2_s0                     1.368   51.2   51.3   50.9    0.4   45.3   59.0  0.259 |   59.6    0.4  0.047 |  15.0  19.6
r7__ft_oth1_e9_rob_ls2_s1                     1.373   52.0   50.9   50.3    0.6   46.2   59.0  0.278 |   61.0    0.6  0.037 |  14.5  18.5
r7__ft_othown2_e9_rob_ls2_s0                  1.406   44.0   50.5   50.5    0.0   34.2   59.0  0.258 |   63.8    0.4  0.041 |  14.7  17.5
r7__ft_othown2_e9_rob_ls2_s1                  1.406   43.9   51.7   51.5    0.2   34.0   59.0  0.239 |   63.8    0.2  0.044 |  15.1  18.3
r3__ft_comb1_e9_rob_ls2_s0                    1.305   61.7   55.3   55.1    0.2   59.8   59.0  0.128 |   59.0    0.0  0.040 |  14.6  16.7
r3__ft_comb1_e9_rob_ls2_s2                    1.304   62.2   54.3   54.1    0.2   60.3   59.0  0.172 |   59.2    0.0  0.038 |  15.0  18.6
r6__ft_comb1_e15_rob_ls2_s0                   1.327   60.8   56.7   56.1    0.6   57.3   59.0  0.133 |   60.4    0.4  0.046 |  14.6  19.4
r6__ft_comb1_e15_rob_ls2_s1                   1.309   62.0   56.3   55.9    0.4   59.3   59.0  0.134 |   60.0    0.0  0.035 |  14.2  17.2
r5__ft_oth1own2_e9_r2c_s1                     1.383   35.4   49.3   49.3    0.0   23.7   59.0  0.184 |   64.8    0.0  0.042 |  14.1  19.7
r5__ft_oth1own2_e9_r2c_s14                    1.382   35.9   47.3   47.3    0.0   25.2   59.0  0.192 |   62.0    0.4  0.045 |  15.4  17.8
r3__ft_comb1_e9_rob_ls2_alldata_s21  SEEN     1.147   69.7   67.4   67.2    0.2   56.1   59.0  0.175 |   73.2    0.0  0.053 |  13.7  18.8
  pilot jitter 0.058. same/wrong = of pilot-turn frames, % policy turned the same/opposite way; F = flight settings (mask + EMA 0.7).

### heldout: robustness (acc / turn_same, raw network; static_hold = % frames flight would hold)
checkpoint                                    dark        bright           hue        chswap        static      scanline | lighting same   colour same   static same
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
r5__ft_oth1own2_e9_r2c_s1             32.2 / 49.5  33.3 / 51.7  34.7 / 49.5  33.2 / 49.1  33.1 / 52.7  32.5 / 44.5 |          50.6          49.3          48.6
r5__ft_oth1own2_e9_r2c_s14            33.1 / 48.7  32.6 / 49.9  36.1 / 48.1  34.3 / 48.3  34.1 / 52.5  34.5 / 43.9 |          49.3          48.2          48.2
r3__ft_comb1_e9_rob_ls2_alldata_s21   70.2 / 71.6  67.7 / 71.0  67.4 / 64.2  70.7 / 67.4  70.0 / 70.4  68.0 / 57.7 |          71.3          65.8          64.1
static_hold %: clean 0, dark 0, bright 0, hue 0, chswap 0, static 0, scanline 0

Ranking on heldout (not SEEN), by net correct turns = sameF - wrongF (flight settings).
  Wrong-way alone would reward a model that never turns; COLLAPSE = turns on < half the pilot's turn frames.
  r5__ft_oth1own2_e9_r2c_s1            net  64.8  sameF  64.8  wrongF   0.0          
  r7__ft_othown2_e9_rob_ls2_s1         net  63.6  sameF  63.8  wrongF   0.2          
  r7__ft_oth1_e15_rob_ls2_s0           net  63.4  sameF  64.2  wrongF   0.8          
  r7__ft_othown2_e9_rob_ls2_s0         net  63.4  sameF  63.8  wrongF   0.4          
  r7__ft_oth1_e15_rob_ls2_s1           net  61.6  sameF  62.6  wrongF   1.0          
  r5__ft_oth1own2_e9_r2c_s14           net  61.6  sameF  62.0  wrongF   0.4          
  r7__ft_oth1_e9_rob_ls2_s1            net  60.4  sameF  61.0  wrongF   0.6          
  r6__ft_comb1_e15_rob_ls2_s1          net  60.0  sameF  60.0  wrongF   0.0          
  r6__ft_comb1_e15_rob_ls2_s0          net  60.0  sameF  60.4  wrongF   0.4          
  r7__ft_oth1_e9_rob_ls2_s0            net  59.2  sameF  59.6  wrongF   0.4          
  r3__ft_comb1_e9_rob_ls2_s2           net  59.2  sameF  59.2  wrongF   0.0          
  r3__ft_comb1_e9_rob_ls2_s0           net  59.0  sameF  59.0  wrongF   0.0          

### heldout_other: clean
checkpoint                           seen      loss    acc  turnR   same  wrong   fwdP  fwdGT    jit |  sameF wrongF   jitF |    ms   p95
r7__ft_oth1_e15_rob_ls2_s0           in-dist  1.307   52.5   63.5   59.4    4.1   33.8   55.1  0.308 |   68.2    7.1  0.084 |  14.9  17.4
r7__ft_oth1_e15_rob_ls2_s1           in-dist  1.296   53.9   64.1   59.8    4.4   35.6   55.1  0.273 |   67.6    7.1  0.079 |  14.5  19.0
r7__ft_oth1_e9_rob_ls2_s0            in-dist  1.323   50.7   62.9   57.2    5.6   32.1   55.1  0.299 |   65.5   10.8  0.064 |  15.0  19.6
r7__ft_oth1_e9_rob_ls2_s1            in-dist  1.318   52.0   62.6   56.0    6.6   33.6   55.1  0.294 |   65.6   10.8  0.074 |  14.5  18.5
r7__ft_othown2_e9_rob_ls2_s0         in-dist  1.349   45.5   60.4   56.9    3.5   23.9   55.1  0.302 |   69.5    6.5  0.079 |  14.7  17.5
r7__ft_othown2_e9_rob_ls2_s1         in-dist  1.339   43.8   61.1   57.6    3.5   21.7   55.1  0.288 |   69.8    8.2  0.076 |  15.1  18.3
r3__ft_comb1_e9_rob_ls2_s0                    1.347   64.8   65.0   60.2    4.8   55.5   55.1  0.222 |   66.6    4.4  0.067 |  14.6  16.7
r3__ft_comb1_e9_rob_ls2_s2                    1.336   65.1   65.2   60.8    4.5   55.6   55.1  0.202 |   66.1    5.2  0.064 |  15.0  18.6
r6__ft_comb1_e15_rob_ls2_s0                   1.332   64.5   64.9   61.9    3.0   54.4   55.1  0.209 |   67.5    3.5  0.062 |  14.6  19.4
r6__ft_comb1_e15_rob_ls2_s1                   1.324   64.0   65.4   61.6    3.8   54.4   55.1  0.209 |   66.6    5.0  0.071 |  14.2  17.2
r5__ft_oth1own2_e9_r2c_s1            in-dist  1.341   41.0   62.5   59.4    3.1   17.4   55.1  0.232 |   69.2    9.9  0.066 |  14.1  19.7
r5__ft_oth1own2_e9_r2c_s14           in-dist  1.352   41.7   62.7   59.1    3.6   18.5   55.1  0.233 |   69.2    9.5  0.059 |  15.4  17.8
r3__ft_comb1_e9_rob_ls2_alldata_s21           1.343   63.5   65.6   60.4    5.2   53.4   55.1  0.230 |   65.5    5.8  0.070 |  13.7  18.8
  pilot jitter 0.040. same/wrong = of pilot-turn frames, % policy turned the same/opposite way; F = flight settings (mask + EMA 0.7).

### heldout_other: robustness (acc / turn_same, raw network; static_hold = % frames flight would hold)
checkpoint                                    dark        bright           hue        chswap        static      scanline | lighting same   colour same   static same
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
r5__ft_oth1own2_e9_r2c_s1             40.8 / 59.5  37.3 / 54.5  38.0 / 56.9  37.2 / 56.0  39.3 / 59.0  36.6 / 45.9 |          57.0          56.4          52.4
r5__ft_oth1own2_e9_r2c_s14            42.0 / 59.5  39.1 / 57.4  40.0 / 56.5  38.4 / 57.8  40.2 / 58.9  38.0 / 47.1 |          58.4          57.1          53.0
r3__ft_comb1_e9_rob_ls2_alldata_s21   61.1 / 63.2  63.9 / 56.4  61.3 / 59.0  62.2 / 61.6  65.0 / 57.0  60.8 / 45.8 |          59.8          60.3          51.4
static_hold %: clean 0, dark 0, bright 0, hue 0, chswap 0, static 0, scanline 0

Ranking on heldout_other (not SEEN), by net correct turns = sameF - wrongF (flight settings).
  Wrong-way alone would reward a model that never turns; COLLAPSE = turns on < half the pilot's turn frames.
  r6__ft_comb1_e15_rob_ls2_s0          net  64.0  sameF  67.5  wrongF   3.5          
  r7__ft_othown2_e9_rob_ls2_s0         net  63.0  sameF  69.5  wrongF   6.5  in-dist 
  r3__ft_comb1_e9_rob_ls2_s0           net  62.2  sameF  66.6  wrongF   4.4          
  r6__ft_comb1_e15_rob_ls2_s1          net  61.6  sameF  66.6  wrongF   5.0          
  r7__ft_othown2_e9_rob_ls2_s1         net  61.5  sameF  69.8  wrongF   8.2  in-dist 
  r7__ft_oth1_e15_rob_ls2_s0           net  61.1  sameF  68.2  wrongF   7.1  in-dist 
  r3__ft_comb1_e9_rob_ls2_s2           net  60.9  sameF  66.1  wrongF   5.2          
  r7__ft_oth1_e15_rob_ls2_s1           net  60.5  sameF  67.6  wrongF   7.1  in-dist 
  r5__ft_oth1own2_e9_r2c_s14           net  59.8  sameF  69.2  wrongF   9.5  in-dist 
  r3__ft_comb1_e9_rob_ls2_alldata_s21  net  59.8  sameF  65.5  wrongF   5.8          
  r5__ft_oth1own2_e9_r2c_s1            net  59.4  sameF  69.2  wrongF   9.9  in-dist 
  r7__ft_oth1_e9_rob_ls2_s1            net  54.9  sameF  65.6  wrongF  10.8  in-dist 
  r7__ft_oth1_e9_rob_ls2_s0            net  54.8  sameF  65.5  wrongF  10.8  in-dist 
```
