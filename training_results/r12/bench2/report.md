```

### heldout: clean
checkpoint             seen      loss    acc  turnR   same  wrong   fwdP  fwdGT    jit |  sameF wrongF   jitF |    ms   p95
r12__scr_b21t3_e12_s2           0.993   63.6   57.3   56.1    1.2   62.7   59.0  0.129 |   55.9    0.0  0.050 |     -     -
r12__kd_b22t3_e12_s2            0.971   65.0   56.3   55.9    0.4   64.4   59.0  0.088 |   57.1    0.0  0.035 |     -     -
r12__scr_b21t3_e12_s3           0.984   63.3   56.7   55.9    0.8   62.6   59.0  0.122 |   58.1    0.4  0.051 |     -     -
r12__kd_b22t3_e12_s3            0.969   64.6   54.5   53.9    0.6   65.3   59.0  0.094 |   56.7    0.0  0.040 |     -     -
  pilot jitter 0.058. same/wrong = of pilot-turn frames, % policy turned the same/opposite way; F = flight settings (mask + EMA 0.7).

### heldout: robustness (acc / turn_same, raw network; static_hold = % frames flight would hold)
checkpoint                      dark        bright           hue        chswap        static      scanline | lighting same   colour same   static same
r12__scr_b21t3_e12_s2   64.1 / 60.0  64.0 / 59.0  63.9 / 56.5  63.3 / 56.9  64.0 / 62.8  65.0 / 57.3 |          59.5          56.7          60.1
r12__kd_b22t3_e12_s2    65.6 / 59.2  65.5 / 60.0  65.4 / 59.0  65.1 / 57.7  66.0 / 61.2  66.4 / 56.1 |          59.6          58.4          58.7
r12__scr_b21t3_e12_s3   64.6 / 60.4  63.6 / 59.0  63.7 / 57.3  63.5 / 56.9  64.1 / 60.6  64.7 / 56.5 |          59.7          57.1          58.6
r12__kd_b22t3_e12_s3    64.0 / 56.9  66.2 / 60.0  65.0 / 57.3  64.6 / 55.9  64.8 / 60.4  65.1 / 55.5 |          58.5          56.6          57.9
static_hold %: clean 0, dark 0, bright 0, hue 0, chswap 0, static 0, scanline 0

Ranking on heldout (not SEEN), by net correct turns = sameF - wrongF (flight settings).
  Wrong-way alone would reward a model that never turns; COLLAPSE = turns on < half the pilot's turn frames.
  r12__scr_b21t3_e12_s3  net  57.7  sameF  58.1  wrongF   0.4          
  r12__kd_b22t3_e12_s2   net  57.1  sameF  57.1  wrongF   0.0          
  r12__kd_b22t3_e12_s3   net  56.7  sameF  56.7  wrongF   0.0          
  r12__scr_b21t3_e12_s2  net  55.9  sameF  55.9  wrongF   0.0          

### heldout_other: clean
checkpoint             seen      loss    acc  turnR   same  wrong   fwdP  fwdGT    jit |  sameF wrongF   jitF |    ms   p95
r12__scr_b21t3_e12_s2           1.001   66.6   70.2   68.6    1.6   56.0   55.1  0.142 |   70.5    0.9  0.055 |     -     -
r12__kd_b22t3_e12_s2            0.997   67.5   69.4   67.4    2.0   57.8   55.1  0.136 |   67.2    2.1  0.051 |     -     -
r12__scr_b21t3_e12_s3           1.004   67.0   71.4   69.1    2.2   55.3   55.1  0.143 |   70.5    1.5  0.060 |     -     -
r12__kd_b22t3_e12_s3            0.996   67.1   69.5   67.2    2.2   57.7   55.1  0.123 |   68.9    1.5  0.057 |     -     -
  pilot jitter 0.040. same/wrong = of pilot-turn frames, % policy turned the same/opposite way; F = flight settings (mask + EMA 0.7).

### heldout_other: robustness (acc / turn_same, raw network; static_hold = % frames flight would hold)
checkpoint                      dark        bright           hue        chswap        static      scanline | lighting same   colour same   static same
r12__scr_b21t3_e12_s2   66.0 / 68.4  67.5 / 66.4  66.1 / 65.4  64.8 / 65.5  67.3 / 67.8  62.6 / 56.5 |          67.4          65.4          62.1
r12__kd_b22t3_e12_s2    66.2 / 66.2  67.9 / 65.6  65.7 / 62.1  65.1 / 64.6  67.4 / 65.9  63.4 / 55.2 |          65.9          63.4          60.6
r12__scr_b21t3_e12_s3   66.3 / 68.9  66.8 / 64.8  66.0 / 66.2  65.2 / 66.5  66.8 / 66.5  62.4 / 55.9 |          66.8          66.4          61.2
r12__kd_b22t3_e12_s3    66.2 / 67.2  67.8 / 65.8  66.3 / 64.0  65.3 / 64.9  67.2 / 67.2  63.2 / 57.1 |          66.5          64.4          62.2
static_hold %: clean 0, dark 0, bright 0, hue 0, chswap 0, static 0, scanline 0

Ranking on heldout_other (not SEEN), by net correct turns = sameF - wrongF (flight settings).
  Wrong-way alone would reward a model that never turns; COLLAPSE = turns on < half the pilot's turn frames.
  r12__scr_b21t3_e12_s2  net  69.6  sameF  70.5  wrongF   0.9          
  r12__scr_b21t3_e12_s3  net  69.0  sameF  70.5  wrongF   1.5          
  r12__kd_b22t3_e12_s3   net  67.4  sameF  68.9  wrongF   1.5          
  r12__kd_b22t3_e12_s2   net  65.1  sameF  67.2  wrongF   2.1          

### heldout_third: clean
checkpoint             seen      loss    acc  turnR   same  wrong   fwdP  fwdGT    jit |  sameF wrongF   jitF |    ms   p95
r12__scr_b21t3_e12_s2           1.046   59.9   61.9   57.6    4.3   56.8   63.9  0.161 |   56.6    4.5  0.063 |     -     -
r12__kd_b22t3_e12_s2            1.058   59.9   67.6   62.4    5.2   53.0   63.9  0.167 |   63.6    5.7  0.072 |     -     -
r12__scr_b21t3_e12_s3           1.073   58.5   65.6   60.4    5.2   53.1   63.9  0.162 |   60.9    5.5  0.065 |     -     -
r12__kd_b22t3_e12_s3            1.060   59.4   67.7   62.4    5.3   52.5   63.9  0.171 |   62.7    5.5  0.085 |     -     -
  pilot jitter 0.113. same/wrong = of pilot-turn frames, % policy turned the same/opposite way; F = flight settings (mask + EMA 0.7).

### heldout_third: robustness (acc / turn_same, raw network; static_hold = % frames flight would hold)
checkpoint                      dark        bright           hue        chswap        static      scanline | lighting same   colour same   static same
r12__scr_b21t3_e12_s2   59.9 / 59.9  59.9 / 60.7  59.0 / 62.6  58.8 / 61.9  62.3 / 61.9  63.0 / 57.7 |          60.3          62.2          59.8
r12__kd_b22t3_e12_s2    60.0 / 65.4  60.8 / 64.2  58.5 / 64.4  58.5 / 64.6  61.2 / 65.4  61.8 / 63.4 |          64.8          64.5          64.4
r12__scr_b21t3_e12_s3   58.7 / 63.1  59.1 / 61.9  56.8 / 63.4  56.3 / 63.4  61.2 / 64.6  61.8 / 61.1 |          62.5          63.4          62.8
r12__kd_b22t3_e12_s3    59.3 / 64.9  60.7 / 63.2  58.3 / 64.9  58.3 / 63.9  61.1 / 64.1  62.8 / 62.1 |          64.1          64.4          63.1
static_hold %: clean 0, dark 0, bright 0, hue 0, chswap 0, static 0, scanline 0

Ranking on heldout_third (not SEEN), by net correct turns = sameF - wrongF (flight settings).
  Wrong-way alone would reward a model that never turns; COLLAPSE = turns on < half the pilot's turn frames.
  r12__kd_b22t3_e12_s2   net  57.9  sameF  63.6  wrongF   5.7          
  r12__kd_b22t3_e12_s3   net  57.2  sameF  62.7  wrongF   5.5          
  r12__scr_b21t3_e12_s3  net  55.4  sameF  60.9  wrongF   5.5          
  r12__scr_b21t3_e12_s2  net  52.1  sameF  56.6  wrongF   4.5          

### heldout_expert: clean
checkpoint             seen      loss    acc  turnR   same  wrong   fwdP  fwdGT    jit |  sameF wrongF   jitF |    ms   p95
r12__scr_b21t3_e12_s2  ?        1.178   56.6   57.9   55.4    2.5   58.2   61.8  0.212 |   51.2    0.8  0.114 |     -     -
r12__kd_b22t3_e12_s2   ?        1.147   58.5   54.5   53.3    1.2   61.0   61.8  0.152 |   48.3    0.0  0.079 |     -     -
r12__scr_b21t3_e12_s3  ?        1.183   57.3   58.3   56.2    2.1   57.9   61.8  0.212 |   49.2    0.4  0.098 |     -     -
r12__kd_b22t3_e12_s3   ?        1.141   59.1   55.0   54.5    0.4   61.0   61.8  0.158 |   48.3    0.0  0.092 |     -     -
  pilot jitter 0.101. same/wrong = of pilot-turn frames, % policy turned the same/opposite way; F = flight settings (mask + EMA 0.7).

### heldout_expert: robustness (acc / turn_same, raw network; static_hold = % frames flight would hold)
checkpoint                      dark        bright           hue        chswap        static      scanline | lighting same   colour same   static same
r12__scr_b21t3_e12_s2   56.3 / 54.5  55.2 / 54.1  58.2 / 50.8  56.3 / 51.7  57.3 / 55.8  59.3 / 48.8 |          54.3          51.2          52.3
r12__kd_b22t3_e12_s2    57.4 / 51.7  58.4 / 53.3  58.7 / 52.1  60.4 / 52.9  58.0 / 53.3  61.8 / 46.3 |          52.5          52.5          49.8
r12__scr_b21t3_e12_s3   55.7 / 55.8  55.2 / 54.5  56.5 / 53.3  57.7 / 54.1  58.0 / 56.2  58.4 / 50.8 |          55.2          53.7          53.5
r12__kd_b22t3_e12_s3    57.9 / 53.7  59.1 / 54.1  59.1 / 52.1  60.4 / 52.9  58.2 / 54.1  60.6 / 48.8 |          53.9          52.5          51.4
static_hold %: clean 0, dark 0, bright 0, hue 0, chswap 0, static 0, scanline 0

Ranking on heldout_expert (not SEEN), by net correct turns = sameF - wrongF (flight settings).
  Wrong-way alone would reward a model that never turns; COLLAPSE = turns on < half the pilot's turn frames.
  r12__scr_b21t3_e12_s2  net  50.4  sameF  51.2  wrongF   0.8  ?       
  r12__scr_b21t3_e12_s3  net  48.8  sameF  49.2  wrongF   0.4  ?       COLLAPSE
  r12__kd_b22t3_e12_s2   net  48.3  sameF  48.3  wrongF   0.0  ?       COLLAPSE
  r12__kd_b22t3_e12_s3   net  48.3  sameF  48.3  wrongF   0.0  ?       COLLAPSE
```
