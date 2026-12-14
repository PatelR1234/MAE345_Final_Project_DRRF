```

### heldout: clean
checkpoint                             seen      loss    acc  turnR   same  wrong   fwdP  fwdGT    jit |  sameF wrongF   jitF |    ms   p95
r14__soup_r12x4                                 1.014   64.0   59.4   58.4    1.0   61.4   59.0  0.129 |   60.4    0.4  0.051 |     -     -
r14__soup_hw_b21t3_e12                          1.395   41.2   47.1   46.9    0.2   30.6   59.0  0.237 |   58.8    0.2  0.053 |     -     -
r14__soup_kdr8_b21t3_e12                        1.010   64.2   58.6   57.9    0.6   62.2   59.0  0.121 |   58.6    0.0  0.048 |     -     -
r14__soup_hw_b21t3_e12-kdr8_b21t3_e12           1.376   46.1   48.3   48.1    0.2   38.0   59.0  0.232 |   58.6    0.0  0.036 |     -     -
  pilot jitter 0.058. same/wrong = of pilot-turn frames, % policy turned the same/opposite way; F = flight settings (mask + EMA 0.7).

### heldout: robustness (acc / turn_same, raw network; static_hold = % frames flight would hold)
checkpoint                                      dark        bright           hue        chswap        static      scanline | lighting same   colour same   static same
r14__soup_r12x4                         63.6 / 60.4  63.8 / 60.6  64.3 / 59.4  63.6 / 59.2  64.3 / 64.0  64.0 / 58.6 |          60.5          59.3          61.3
r14__soup_hw_b21t3_e12                  40.3 / 46.9  38.4 / 48.1  37.5 / 43.3  39.2 / 45.1  37.9 / 50.9  35.0 / 41.2 |          47.5          44.2          46.1
r14__soup_kdr8_b21t3_e12                64.2 / 59.2  64.0 / 60.0  64.1 / 59.6  64.5 / 58.4  64.0 / 63.2  65.6 / 57.5 |          59.6          59.0          60.4
r14__soup_hw_b21t3_e12-kdr8_b21t3_e12   45.7 / 49.7  44.4 / 51.5  45.4 / 47.7  44.4 / 47.5  44.4 / 51.9  43.5 / 44.3 |          50.6          47.6          48.1
static_hold %: clean 0, dark 0, bright 0, hue 0, chswap 0, static 0, scanline 0

Ranking on heldout (not SEEN), by net correct turns = sameF - wrongF (flight settings).
  Wrong-way alone would reward a model that never turns; COLLAPSE = turns on < half the pilot's turn frames.
  r14__soup_r12x4                        net  60.0  sameF  60.4  wrongF   0.4          
  r14__soup_hw_b21t3_e12                 net  58.6  sameF  58.8  wrongF   0.2          
  r14__soup_kdr8_b21t3_e12               net  58.6  sameF  58.6  wrongF   0.0          
  r14__soup_hw_b21t3_e12-kdr8_b21t3_e12  net  58.6  sameF  58.6  wrongF   0.0          

### heldout_other: clean
checkpoint                             seen      loss    acc  turnR   same  wrong   fwdP  fwdGT    jit |  sameF wrongF   jitF |    ms   p95
r14__soup_r12x4                                 1.036   66.6   72.0   69.8    2.2   54.6   55.1  0.145 |   72.6    1.8  0.065 |     -     -
r14__soup_hw_b21t3_e12                          1.407   36.6   57.2   56.5    0.8   20.9   55.1  0.258 |   72.6    1.6  0.067 |     -     -
r14__soup_kdr8_b21t3_e12                        1.026   68.1   72.0   69.5    2.5   56.6   55.1  0.142 |   70.6    2.6  0.055 |     -     -
r14__soup_hw_b21t3_e12-kdr8_b21t3_e12           1.379   45.5   58.6   57.8    0.9   30.3   55.1  0.241 |   70.2    2.5  0.053 |     -     -
  pilot jitter 0.040. same/wrong = of pilot-turn frames, % policy turned the same/opposite way; F = flight settings (mask + EMA 0.7).

### heldout_other: robustness (acc / turn_same, raw network; static_hold = % frames flight would hold)
checkpoint                                      dark        bright           hue        chswap        static      scanline | lighting same   colour same   static same
r14__soup_r12x4                         65.6 / 71.0  67.4 / 67.6  65.1 / 66.8  64.2 / 66.8  67.2 / 69.0  63.0 / 59.9 |          69.3          66.8          64.4
r14__soup_hw_b21t3_e12                  38.1 / 55.5  35.7 / 50.9  35.5 / 52.1  35.7 / 55.0  37.2 / 53.4  33.9 / 41.6 |          53.2          53.6          47.5
r14__soup_kdr8_b21t3_e12                66.3 / 69.1  67.6 / 66.5  66.3 / 65.6  65.2 / 65.9  67.0 / 66.6  63.5 / 56.9 |          67.8          65.8          61.8
r14__soup_hw_b21t3_e12-kdr8_b21t3_e12   46.7 / 57.1  44.6 / 52.2  46.0 / 53.9  44.1 / 55.5  45.6 / 53.0  42.9 / 42.8 |          54.7          54.7          47.9
static_hold %: clean 0, dark 0, bright 0, hue 0, chswap 0, static 0, scanline 0

Ranking on heldout_other (not SEEN), by net correct turns = sameF - wrongF (flight settings).
  Wrong-way alone would reward a model that never turns; COLLAPSE = turns on < half the pilot's turn frames.
  r14__soup_hw_b21t3_e12                 net  71.0  sameF  72.6  wrongF   1.6          
  r14__soup_r12x4                        net  70.9  sameF  72.6  wrongF   1.8          
  r14__soup_kdr8_b21t3_e12               net  68.0  sameF  70.6  wrongF   2.6          
  r14__soup_hw_b21t3_e12-kdr8_b21t3_e12  net  67.8  sameF  70.2  wrongF   2.5          

### heldout_third: clean
checkpoint                             seen      loss    acc  turnR   same  wrong   fwdP  fwdGT    jit |  sameF wrongF   jitF |    ms   p95
r14__soup_r12x4                                 1.087   59.1   66.1   61.4    4.7   53.1   63.9  0.154 |   61.2    5.5  0.074 |     -     -
r14__soup_hw_b21t3_e12                          1.457   20.1   49.9   47.9    2.0    7.2   63.9  0.249 |   61.2    5.0  0.071 |     -     -
r14__soup_kdr8_b21t3_e12                        1.085   59.6   68.6   63.6    5.0   52.0   63.9  0.161 |   62.4    5.5  0.069 |     -     -
r14__soup_hw_b21t3_e12-kdr8_b21t3_e12           1.437   26.1   53.7   51.4    2.3   13.9   63.9  0.309 |   62.4    5.2  0.080 |     -     -
  pilot jitter 0.113. same/wrong = of pilot-turn frames, % policy turned the same/opposite way; F = flight settings (mask + EMA 0.7).

### heldout_third: robustness (acc / turn_same, raw network; static_hold = % frames flight would hold)
checkpoint                                      dark        bright           hue        chswap        static      scanline | lighting same   colour same   static same
r14__soup_r12x4                         58.7 / 62.6  59.6 / 62.9  56.6 / 64.1  56.7 / 64.7  61.1 / 65.6  61.6 / 61.6 |          62.7          64.4          63.6
r14__soup_hw_b21t3_e12                  22.1 / 51.1  19.6 / 47.1  18.0 / 48.9  20.1 / 50.9  25.1 / 52.6  23.3 / 46.9 |          49.1          49.9          49.8
r14__soup_kdr8_b21t3_e12                59.3 / 66.2  58.5 / 64.6  57.3 / 67.1  56.4 / 66.1  61.3 / 66.2  61.2 / 62.7 |          65.4          66.6          64.5
r14__soup_hw_b21t3_e12-kdr8_b21t3_e12   27.5 / 53.4  24.5 / 53.2  23.8 / 54.2  25.2 / 54.1  30.1 / 56.7  28.8 / 50.7 |          53.3          54.2          53.7
static_hold %: clean 0, dark 0, bright 0, hue 0, chswap 0, static 0, scanline 0

Ranking on heldout_third (not SEEN), by net correct turns = sameF - wrongF (flight settings).
  Wrong-way alone would reward a model that never turns; COLLAPSE = turns on < half the pilot's turn frames.
  r14__soup_hw_b21t3_e12-kdr8_b21t3_e12  net  57.2  sameF  62.4  wrongF   5.2          
  r14__soup_kdr8_b21t3_e12               net  56.9  sameF  62.4  wrongF   5.5          
  r14__soup_hw_b21t3_e12                 net  56.2  sameF  61.2  wrongF   5.0          
  r14__soup_r12x4                        net  55.7  sameF  61.2  wrongF   5.5          

### heldout_expert: clean
checkpoint                             seen      loss    acc  turnR   same  wrong   fwdP  fwdGT    jit |  sameF wrongF   jitF |    ms   p95
r14__soup_r12x4                        ?        1.211   55.8   61.2   58.7    2.5   55.0   61.8  0.209 |   52.5    1.2  0.098 |     -     -
r14__soup_hw_b21t3_e12                 ?        1.563   25.2   44.6   44.2    0.4   14.2   61.8  0.326 |   54.1    0.4  0.104 |     -     -
r14__soup_kdr8_b21t3_e12               ?        1.191   55.8   54.1   52.9    1.2   59.9   61.8  0.180 |   48.8    0.0  0.082 |     -     -
r14__soup_hw_b21t3_e12-kdr8_b21t3_e12  ?        1.535   36.3   45.5   45.0    0.4   29.5   61.8  0.329 |   48.8    0.0  0.079 |     -     -
  pilot jitter 0.101. same/wrong = of pilot-turn frames, % policy turned the same/opposite way; F = flight settings (mask + EMA 0.7).

### heldout_expert: robustness (acc / turn_same, raw network; static_hold = % frames flight would hold)
checkpoint                                      dark        bright           hue        chswap        static      scanline | lighting same   colour same   static same
r14__soup_r12x4                         55.2 / 57.9  54.6 / 56.2  55.7 / 51.7  56.5 / 55.0  56.5 / 57.4  57.9 / 49.2 |          57.0          53.3          53.3
r14__soup_hw_b21t3_e12                  24.1 / 45.0  25.6 / 43.4  27.0 / 41.7  24.0 / 44.6  26.7 / 45.9  27.9 / 38.8 |          44.2          43.2          42.4
r14__soup_kdr8_b21t3_e12                56.0 / 52.9  56.9 / 55.4  56.6 / 50.8  56.9 / 52.5  56.8 / 55.0  60.3 / 48.3 |          54.1          51.7          51.7
r14__soup_hw_b21t3_e12-kdr8_b21t3_e12   34.4 / 44.6  35.2 / 44.6  36.4 / 41.7  35.3 / 45.5  36.1 / 44.2  36.1 / 38.0 |          44.6          43.6          41.1
static_hold %: clean 0, dark 0, bright 0, hue 0, chswap 0, static 0, scanline 0

Ranking on heldout_expert (not SEEN), by net correct turns = sameF - wrongF (flight settings).
  Wrong-way alone would reward a model that never turns; COLLAPSE = turns on < half the pilot's turn frames.
  r14__soup_hw_b21t3_e12                 net  53.7  sameF  54.1  wrongF   0.4  ?       
  r14__soup_r12x4                        net  51.2  sameF  52.5  wrongF   1.2  ?       
  r14__soup_kdr8_b21t3_e12               net  48.8  sameF  48.8  wrongF   0.0  ?       COLLAPSE
  r14__soup_hw_b21t3_e12-kdr8_b21t3_e12  net  48.8  sameF  48.8  wrongF   0.0  ?       COLLAPSE
```
