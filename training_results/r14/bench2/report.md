```

### heldout: clean
checkpoint                           seen      loss    acc  turnR   same  wrong   fwdP  fwdGT    jit |  sameF wrongF   jitF |    ms   p95
r14__hw_b21t3_e12_s2                          1.396   41.7   47.1   47.1    0.0   30.6   59.0  0.227 |   58.4    0.2  0.060 |     -     -
r14__kdr8_b21t3_e12_s2                        0.975   64.9   57.1   56.5    0.6   63.9   59.0  0.112 |   56.9    0.0  0.036 |     -     -
r14__hw_b21t3_e12-kdr8_b21t3_e12_s2           1.368   46.2   48.7   48.5    0.2   37.5   59.0  0.251 |   58.8    0.2  0.048 |     -     -
r14__hw_b21t3_e12_s3                          1.392   40.9   47.7   47.5    0.2   29.3   59.0  0.239 |   57.5    0.4  0.048 |     -     -
r14__kdr8_b21t3_e12_s3                        0.978   64.6   56.3   55.9    0.4   64.1   59.0  0.108 |   57.5    0.0  0.036 |     -     -
r14__hw_b21t3_e12-kdr8_b21t3_e12_s3           1.362   46.6   46.5   46.3    0.2   38.7   59.0  0.242 |   57.5    0.0  0.040 |     -     -
r14__hw_b21t3_e12-kdr8_b21t3_e12_s0           1.375   46.2   49.1   49.1    0.0   37.3   59.0  0.220 |   58.6    0.0  0.045 |     -     -
r14__hw_b21t3_e12-kdr8_b21t3_e12_s1           1.375   45.7   47.3   47.3    0.0   37.3   59.0  0.209 |   58.8    0.0  0.045 |     -     -
  pilot jitter 0.058. same/wrong = of pilot-turn frames, % policy turned the same/opposite way; F = flight settings (mask + EMA 0.7).

### heldout: robustness (acc / turn_same, raw network; static_hold = % frames flight would hold)
checkpoint                                    dark        bright           hue        chswap        static      scanline | lighting same   colour same   static same
r14__hw_b21t3_e12_s2                  39.7 / 45.5  39.5 / 47.7  38.7 / 42.5  40.6 / 45.5  39.2 / 49.7  34.8 / 39.8 |          46.6          44.0          44.8
r14__kdr8_b21t3_e12_s2                65.3 / 58.6  64.4 / 58.6  64.9 / 58.4  64.7 / 55.5  65.0 / 60.8  65.9 / 54.9 |          58.6          56.9          57.8
r14__hw_b21t3_e12-kdr8_b21t3_e12_s2   45.3 / 47.3  44.7 / 51.1  45.6 / 47.3  45.8 / 48.1  44.7 / 51.9  43.9 / 42.9 |          49.2          47.7          47.4
r14__hw_b21t3_e12_s3                  40.2 / 47.1  39.2 / 48.7  36.2 / 43.9  38.7 / 45.1  37.0 / 50.3  33.9 / 41.0 |          47.9          44.5          45.7
r14__kdr8_b21t3_e12_s3                65.1 / 57.5  64.8 / 60.8  65.0 / 57.7  65.1 / 56.7  64.3 / 61.6  66.1 / 56.7 |          59.2          57.2          59.2
r14__hw_b21t3_e12-kdr8_b21t3_e12_s3   46.8 / 46.7  45.4 / 51.3  45.3 / 44.9  46.6 / 46.7  46.4 / 51.5  44.7 / 43.3 |          49.0          45.8          47.4
r14__hw_b21t3_e12-kdr8_b21t3_e12_s0   45.5 / 49.7  45.0 / 50.9  44.8 / 47.3  45.0 / 47.9  44.5 / 52.1  42.9 / 45.1 |          50.3          47.6          48.6
r14__hw_b21t3_e12-kdr8_b21t3_e12_s1   46.2 / 49.9  44.5 / 50.3  45.3 / 48.5  44.4 / 47.3  44.4 / 52.1  44.3 / 43.9 |          50.1          47.9          48.0
static_hold %: clean 0, dark 0, bright 0, hue 0, chswap 0, static 0, scanline 0

Ranking on heldout (not SEEN), by net correct turns = sameF - wrongF (flight settings).
  Wrong-way alone would reward a model that never turns; COLLAPSE = turns on < half the pilot's turn frames.
  r14__hw_b21t3_e12-kdr8_b21t3_e12_s1  net  58.8  sameF  58.8  wrongF   0.0          
  r14__hw_b21t3_e12-kdr8_b21t3_e12_s2  net  58.6  sameF  58.8  wrongF   0.2          
  r14__hw_b21t3_e12-kdr8_b21t3_e12_s0  net  58.6  sameF  58.6  wrongF   0.0          
  r14__hw_b21t3_e12_s2                 net  58.1  sameF  58.4  wrongF   0.2          
  r14__kdr8_b21t3_e12_s3               net  57.5  sameF  57.5  wrongF   0.0          
  r14__hw_b21t3_e12-kdr8_b21t3_e12_s3  net  57.5  sameF  57.5  wrongF   0.0          
  r14__hw_b21t3_e12_s3                 net  57.1  sameF  57.5  wrongF   0.4          
  r14__kdr8_b21t3_e12_s2               net  56.9  sameF  56.9  wrongF   0.0          

### heldout_other: clean
checkpoint                           seen      loss    acc  turnR   same  wrong   fwdP  fwdGT    jit |  sameF wrongF   jitF |    ms   p95
r14__hw_b21t3_e12_s2                          1.396   36.6   56.5   55.9    0.6   21.1   55.1  0.241 |   71.5    0.9  0.060 |     -     -
r14__kdr8_b21t3_e12_s2                        1.000   67.7   69.1   67.0    2.1   58.3   55.1  0.122 |   68.4    2.5  0.053 |     -     -
r14__hw_b21t3_e12-kdr8_b21t3_e12_s2           1.377   44.7   57.4   56.4    1.0   30.3   55.1  0.254 |   69.2    2.6  0.053 |     -     -
r14__hw_b21t3_e12_s3                          1.408   35.1   56.0   55.1    0.9   20.2   55.1  0.259 |   72.2    1.6  0.066 |     -     -
r14__kdr8_b21t3_e12_s3                        0.999   67.2   70.8   68.6    2.1   57.3   55.1  0.136 |   69.4    2.5  0.063 |     -     -
r14__hw_b21t3_e12-kdr8_b21t3_e12_s3           1.380   46.1   58.2   57.4    0.9   32.2   55.1  0.241 |   70.6    2.5  0.056 |     -     -
r14__hw_b21t3_e12-kdr8_b21t3_e12_s0           1.379   45.2   58.1   57.1    1.0   30.1   55.1  0.249 |   70.4    1.8  0.056 |     -     -
r14__hw_b21t3_e12-kdr8_b21t3_e12_s1           1.372   45.8   58.2   57.4    0.9   30.8   55.1  0.232 |   69.4    2.2  0.056 |     -     -
  pilot jitter 0.040. same/wrong = of pilot-turn frames, % policy turned the same/opposite way; F = flight settings (mask + EMA 0.7).

### heldout_other: robustness (acc / turn_same, raw network; static_hold = % frames flight would hold)
checkpoint                                    dark        bright           hue        chswap        static      scanline | lighting same   colour same   static same
r14__hw_b21t3_e12_s2                  37.6 / 54.9  35.6 / 51.2  34.9 / 52.4  35.3 / 54.4  37.4 / 53.6  34.0 / 41.8 |          53.1          53.4          47.7
r14__kdr8_b21t3_e12_s2                66.6 / 67.5  68.0 / 64.5  66.6 / 64.0  65.3 / 63.5  67.6 / 65.2  64.0 / 54.5 |          66.0          63.8          59.9
r14__hw_b21t3_e12-kdr8_b21t3_e12_s2   46.1 / 54.1  42.9 / 50.5  45.4 / 52.2  43.4 / 54.0  45.2 / 53.0  43.0 / 42.6 |          52.3          53.1          47.8
r14__hw_b21t3_e12_s3                  39.0 / 55.8  33.5 / 48.2  34.1 / 51.2  33.7 / 53.8  36.2 / 51.2  32.7 / 40.4 |          52.0          52.5          45.8
r14__kdr8_b21t3_e12_s3                66.1 / 68.8  67.1 / 66.0  66.1 / 65.2  65.1 / 65.9  67.1 / 65.5  63.1 / 55.6 |          67.4          65.6          60.6
r14__hw_b21t3_e12-kdr8_b21t3_e12_s3   45.8 / 56.0  44.8 / 53.4  46.0 / 53.9  44.5 / 55.5  46.4 / 53.0  43.4 / 42.5 |          54.7          54.7          47.8
r14__hw_b21t3_e12-kdr8_b21t3_e12_s0   47.2 / 58.4  45.4 / 51.0  43.7 / 54.0  43.3 / 55.9  45.7 / 53.9  42.3 / 43.6 |          54.7          54.9          48.8
r14__hw_b21t3_e12-kdr8_b21t3_e12_s1   46.3 / 56.8  45.1 / 51.7  45.2 / 54.1  44.5 / 55.6  46.5 / 53.4  42.9 / 42.2 |          54.2          54.9          47.8
static_hold %: clean 0, dark 0, bright 0, hue 0, chswap 0, static 0, scanline 0

Ranking on heldout_other (not SEEN), by net correct turns = sameF - wrongF (flight settings).
  Wrong-way alone would reward a model that never turns; COLLAPSE = turns on < half the pilot's turn frames.
  r14__hw_b21t3_e12_s2                 net  70.6  sameF  71.5  wrongF   0.9          
  r14__hw_b21t3_e12_s3                 net  70.6  sameF  72.2  wrongF   1.6          
  r14__hw_b21t3_e12-kdr8_b21t3_e12_s0  net  68.6  sameF  70.4  wrongF   1.8          
  r14__hw_b21t3_e12-kdr8_b21t3_e12_s3  net  68.1  sameF  70.6  wrongF   2.5          
  r14__hw_b21t3_e12-kdr8_b21t3_e12_s1  net  67.1  sameF  69.4  wrongF   2.2          
  r14__kdr8_b21t3_e12_s3               net  66.9  sameF  69.4  wrongF   2.5          
  r14__hw_b21t3_e12-kdr8_b21t3_e12_s2  net  66.6  sameF  69.2  wrongF   2.6          
  r14__kdr8_b21t3_e12_s2               net  65.9  sameF  68.4  wrongF   2.5          

### heldout_third: clean
checkpoint                           seen      loss    acc  turnR   same  wrong   fwdP  fwdGT    jit |  sameF wrongF   jitF |    ms   p95
r14__hw_b21t3_e12_s2                          1.447   20.3   48.9   46.9    2.0    8.2   63.9  0.273 |   57.9    4.7  0.063 |     -     -
r14__kdr8_b21t3_e12_s2                        1.053   61.0   67.1   61.9    5.2   54.6   63.9  0.172 |   60.4    4.3  0.063 |     -     -
r14__hw_b21t3_e12-kdr8_b21t3_e12_s2           1.434   24.2   51.4   49.4    2.0   12.0   63.9  0.279 |   60.4    4.3  0.068 |     -     -
r14__hw_b21t3_e12_s3                          1.464   19.9   49.6   47.4    2.2    7.4   63.9  0.253 |   61.7    6.2  0.062 |     -     -
r14__kdr8_b21t3_e12_s3                        1.057   60.0   65.6   60.4    5.2   54.7   63.9  0.168 |   58.7    5.8  0.065 |     -     -
r14__hw_b21t3_e12-kdr8_b21t3_e12_s3           1.433   25.7   52.1   49.6    2.5   14.1   63.9  0.295 |   58.9    5.5  0.064 |     -     -
r14__hw_b21t3_e12-kdr8_b21t3_e12_s0           1.433   26.0   53.7   51.2    2.5   13.2   63.9  0.309 |   62.7    5.3  0.071 |     -     -
r14__hw_b21t3_e12-kdr8_b21t3_e12_s1           1.438   25.8   52.6   50.4    2.2   13.3   63.9  0.299 |   61.2    5.3  0.068 |     -     -
  pilot jitter 0.113. same/wrong = of pilot-turn frames, % policy turned the same/opposite way; F = flight settings (mask + EMA 0.7).

### heldout_third: robustness (acc / turn_same, raw network; static_hold = % frames flight would hold)
checkpoint                                    dark        bright           hue        chswap        static      scanline | lighting same   colour same   static same
r14__hw_b21t3_e12_s2                  22.7 / 50.1  19.0 / 45.1  18.8 / 48.9  19.7 / 49.8  25.3 / 50.1  23.7 / 43.6 |          47.6          49.3          46.8
r14__kdr8_b21t3_e12_s2                60.3 / 63.6  59.5 / 61.9  58.8 / 65.6  57.7 / 63.9  61.5 / 64.7  62.1 / 61.4 |          62.7          64.7          63.1
r14__hw_b21t3_e12-kdr8_b21t3_e12_s2   26.6 / 53.1  23.0 / 49.9  22.5 / 53.1  23.9 / 53.2  27.2 / 55.4  26.3 / 48.9 |          51.5          53.2          52.2
r14__hw_b21t3_e12_s3                  22.7 / 50.1  19.8 / 49.3  18.3 / 48.8  20.0 / 50.2  24.7 / 53.6  22.5 / 45.1 |          49.7          49.5          49.3
r14__kdr8_b21t3_e12_s3                59.7 / 62.1  59.0 / 62.2  58.4 / 65.9  56.6 / 63.9  62.0 / 63.7  62.5 / 61.2 |          62.1          64.9          62.5
r14__hw_b21t3_e12-kdr8_b21t3_e12_s3   26.7 / 50.6  23.7 / 50.9  22.2 / 50.9  23.5 / 52.2  29.4 / 53.4  28.2 / 48.6 |          50.7          51.6          51.0
r14__hw_b21t3_e12-kdr8_b21t3_e12_s0   27.8 / 54.6  23.6 / 52.9  24.2 / 53.9  25.4 / 54.9  30.6 / 57.2  29.1 / 50.4 |          53.7          54.4          53.8
r14__hw_b21t3_e12-kdr8_b21t3_e12_s1   27.7 / 52.7  24.1 / 51.7  24.5 / 53.7  24.3 / 52.2  28.8 / 56.4  27.8 / 49.1 |          52.2          53.0          52.7
static_hold %: clean 0, dark 0, bright 0, hue 0, chswap 0, static 0, scanline 0

Ranking on heldout_third (not SEEN), by net correct turns = sameF - wrongF (flight settings).
  Wrong-way alone would reward a model that never turns; COLLAPSE = turns on < half the pilot's turn frames.
  r14__hw_b21t3_e12-kdr8_b21t3_e12_s0  net  57.4  sameF  62.7  wrongF   5.3          
  r14__kdr8_b21t3_e12_s2               net  56.1  sameF  60.4  wrongF   4.3          
  r14__hw_b21t3_e12-kdr8_b21t3_e12_s2  net  56.1  sameF  60.4  wrongF   4.3          
  r14__hw_b21t3_e12-kdr8_b21t3_e12_s1  net  55.9  sameF  61.2  wrongF   5.3          
  r14__hw_b21t3_e12_s3                 net  55.6  sameF  61.7  wrongF   6.2          
  r14__hw_b21t3_e12-kdr8_b21t3_e12_s3  net  53.4  sameF  58.9  wrongF   5.5          
  r14__hw_b21t3_e12_s2                 net  53.2  sameF  57.9  wrongF   4.7          
  r14__kdr8_b21t3_e12_s3               net  52.9  sameF  58.7  wrongF   5.8          

### heldout_expert: clean
checkpoint                           seen      loss    acc  turnR   same  wrong   fwdP  fwdGT    jit |  sameF wrongF   jitF |    ms   p95
r14__hw_b21t3_e12_s2                 ?        1.554   22.6   42.1   41.7    0.4   12.3   61.8  0.339 |   51.7    1.2  0.114 |     -     -
r14__kdr8_b21t3_e12_s2               ?        1.157   57.7   52.5   51.2    1.2   62.3   61.8  0.171 |   47.5    0.0  0.073 |     -     -
r14__hw_b21t3_e12-kdr8_b21t3_e12_s2  ?        1.529   36.0   44.6   44.2    0.4   27.4   61.8  0.323 |   48.8    0.0  0.082 |     -     -
r14__hw_b21t3_e12_s3                 ?        1.566   24.8   43.0   43.0    0.0   13.6   61.8  0.297 |   55.0    0.8  0.108 |     -     -
r14__kdr8_b21t3_e12_s3               ?        1.188   56.3   54.1   52.1    2.1   60.4   61.8  0.187 |   49.2    0.0  0.076 |     -     -
r14__hw_b21t3_e12-kdr8_b21t3_e12_s3  ?        1.543   37.5   44.2   43.8    0.4   31.4   61.8  0.316 |   48.3    0.0  0.073 |     -     -
r14__hw_b21t3_e12-kdr8_b21t3_e12_s0  ?        1.532   35.0   44.2   44.2    0.0   27.6   61.8  0.326 |   49.6    0.0  0.092 |     -     -
r14__hw_b21t3_e12-kdr8_b21t3_e12_s1  ?        1.531   37.1   44.6   44.6    0.0   30.0   61.8  0.304 |   48.8    0.0  0.073 |     -     -
  pilot jitter 0.101. same/wrong = of pilot-turn frames, % policy turned the same/opposite way; F = flight settings (mask + EMA 0.7).

### heldout_expert: robustness (acc / turn_same, raw network; static_hold = % frames flight would hold)
checkpoint                                    dark        bright           hue        chswap        static      scanline | lighting same   colour same   static same
r14__hw_b21t3_e12_s2                  21.6 / 42.1  23.7 / 42.1  23.5 / 39.7  21.8 / 40.1  24.4 / 43.4  25.6 / 36.8 |          42.1          39.9          40.1
r14__kdr8_b21t3_e12_s2                56.6 / 50.4  57.9 / 53.3  57.9 / 48.3  57.3 / 49.6  57.1 / 50.0  60.9 / 45.0 |          51.9          49.0          47.5
r14__hw_b21t3_e12-kdr8_b21t3_e12_s2   33.8 / 42.6  34.2 / 42.6  36.9 / 42.1  35.0 / 42.6  35.2 / 43.4  35.6 / 36.8 |          42.6          42.4          40.1
r14__hw_b21t3_e12_s3                  24.1 / 45.0  23.8 / 43.4  25.1 / 42.6  24.1 / 45.9  26.2 / 46.3  26.8 / 38.8 |          44.2          44.2          42.6
r14__kdr8_b21t3_e12_s3                56.0 / 52.1  56.9 / 56.2  57.3 / 49.6  56.9 / 51.7  57.1 / 54.5  60.6 / 47.5 |          54.1          50.6          51.0
r14__hw_b21t3_e12-kdr8_b21t3_e12_s3   35.3 / 43.8  33.3 / 43.4  37.4 / 41.7  34.7 / 44.2  35.6 / 43.0  36.6 / 38.0 |          43.6          43.0          40.5
r14__hw_b21t3_e12-kdr8_b21t3_e12_s0   32.5 / 43.8  34.7 / 41.3  35.8 / 42.6  33.4 / 43.4  33.8 / 43.8  35.6 / 38.8 |          42.6          43.0          41.3
r14__hw_b21t3_e12-kdr8_b21t3_e12_s1   34.2 / 41.7  36.1 / 43.0  36.1 / 41.7  35.5 / 44.2  36.1 / 43.4  34.9 / 36.4 |          42.4          43.0          39.9
static_hold %: clean 0, dark 0, bright 0, hue 0, chswap 0, static 0, scanline 0

Ranking on heldout_expert (not SEEN), by net correct turns = sameF - wrongF (flight settings).
  Wrong-way alone would reward a model that never turns; COLLAPSE = turns on < half the pilot's turn frames.
  r14__hw_b21t3_e12_s3                 net  54.1  sameF  55.0  wrongF   0.8  ?       
  r14__hw_b21t3_e12_s2                 net  50.4  sameF  51.7  wrongF   1.2  ?       
  r14__hw_b21t3_e12-kdr8_b21t3_e12_s0  net  49.6  sameF  49.6  wrongF   0.0  ?       COLLAPSE
  r14__kdr8_b21t3_e12_s3               net  49.2  sameF  49.2  wrongF   0.0  ?       COLLAPSE
  r14__hw_b21t3_e12-kdr8_b21t3_e12_s2  net  48.8  sameF  48.8  wrongF   0.0  ?       COLLAPSE
  r14__hw_b21t3_e12-kdr8_b21t3_e12_s1  net  48.8  sameF  48.8  wrongF   0.0  ?       COLLAPSE
  r14__hw_b21t3_e12-kdr8_b21t3_e12_s3  net  48.3  sameF  48.3  wrongF   0.0  ?       COLLAPSE
  r14__kdr8_b21t3_e12_s2               net  47.5  sameF  47.5  wrongF   0.0  ?       COLLAPSE
```
