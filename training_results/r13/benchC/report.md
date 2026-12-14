```

### heldout: clean
checkpoint               seen      loss    acc  turnR   same  wrong   fwdP  fwdGT    jit |  sameF wrongF   jitF |    ms   p95
r13__mnv3l_b21t3_e15_s2           1.016   63.6   59.0   58.4    0.6   60.4   59.0  0.144 |   57.7    0.6  0.063 |     -     -
r13__mnv3l_b21t3_e15_s3           1.104   62.5   57.7   56.9    0.8   59.9   59.0  0.119 |   56.7    0.8  0.061 |     -     -
  pilot jitter 0.058. same/wrong = of pilot-turn frames, % policy turned the same/opposite way; F = flight settings (mask + EMA 0.7).

### heldout: robustness (acc / turn_same, raw network; static_hold = % frames flight would hold)
checkpoint                        dark        bright           hue        chswap        static      scanline | lighting same   colour same   static same
r13__mnv3l_b21t3_e15_s2   65.0 / 57.3  65.0 / 56.3  64.6 / 58.1  64.4 / 59.2  63.6 / 56.7  64.5 / 54.1 |          56.8          58.7          55.4
r13__mnv3l_b21t3_e15_s3   61.9 / 55.5  60.6 / 55.1  61.5 / 56.7  62.0 / 54.5  61.3 / 56.5  63.6 / 54.7 |          55.3          55.6          55.6
static_hold %: clean 0, dark 0, bright 0, hue 0, chswap 0, static 0, scanline 0

Ranking on heldout (not SEEN), by net correct turns = sameF - wrongF (flight settings).
  Wrong-way alone would reward a model that never turns; COLLAPSE = turns on < half the pilot's turn frames.
  r13__mnv3l_b21t3_e15_s2  net  57.1  sameF  57.7  wrongF   0.6          
  r13__mnv3l_b21t3_e15_s3  net  55.9  sameF  56.7  wrongF   0.8          

### heldout_other: clean
checkpoint               seen      loss    acc  turnR   same  wrong   fwdP  fwdGT    jit |  sameF wrongF   jitF |    ms   p95
r13__mnv3l_b21t3_e15_s2           0.957   66.3   61.8   61.1    0.6   64.5   55.1  0.141 |   61.6    0.1  0.052 |     -     -
r13__mnv3l_b21t3_e15_s3           0.966   67.4   69.6   68.6    1.0   58.0   55.1  0.141 |   69.5    1.2  0.063 |     -     -
  pilot jitter 0.040. same/wrong = of pilot-turn frames, % policy turned the same/opposite way; F = flight settings (mask + EMA 0.7).

### heldout_other: robustness (acc / turn_same, raw network; static_hold = % frames flight would hold)
checkpoint                        dark        bright           hue        chswap        static      scanline | lighting same   colour same   static same
r13__mnv3l_b21t3_e15_s2   65.7 / 60.0  66.1 / 56.4  67.5 / 62.7  66.2 / 58.9  66.6 / 60.1  66.8 / 51.6 |          58.2          60.8          55.9
r13__mnv3l_b21t3_e15_s3   67.5 / 66.1  68.0 / 64.5  67.6 / 66.9  67.0 / 67.6  66.9 / 65.4  66.7 / 58.8 |          65.3          67.2          62.1
static_hold %: clean 0, dark 0, bright 0, hue 0, chswap 0, static 0, scanline 0

Ranking on heldout_other (not SEEN), by net correct turns = sameF - wrongF (flight settings).
  Wrong-way alone would reward a model that never turns; COLLAPSE = turns on < half the pilot's turn frames.
  r13__mnv3l_b21t3_e15_s3  net  68.2  sameF  69.5  wrongF   1.2          
  r13__mnv3l_b21t3_e15_s2  net  61.5  sameF  61.6  wrongF   0.1          

### heldout_third: clean
checkpoint               seen      loss    acc  turnR   same  wrong   fwdP  fwdGT    jit |  sameF wrongF   jitF |    ms   p95
r13__mnv3l_b21t3_e15_s2           1.074   60.8   56.9   53.1    3.8   61.1   63.9  0.165 |   51.6    5.3  0.074 |     -     -
r13__mnv3l_b21t3_e15_s3           1.089   59.1   57.2   54.1    3.2   58.7   63.9  0.151 |   50.6    2.3  0.069 |     -     -
  pilot jitter 0.113. same/wrong = of pilot-turn frames, % policy turned the same/opposite way; F = flight settings (mask + EMA 0.7).

### heldout_third: robustness (acc / turn_same, raw network; static_hold = % frames flight would hold)
checkpoint                        dark        bright           hue        chswap        static      scanline | lighting same   colour same   static same
r13__mnv3l_b21t3_e15_s2   60.8 / 51.2  60.8 / 50.4  59.7 / 53.2  58.5 / 53.6  60.2 / 50.1  58.8 / 52.1 |          50.8          53.4          51.1
r13__mnv3l_b21t3_e15_s3   59.9 / 54.6  60.6 / 51.4  59.6 / 57.4  59.7 / 55.7  61.1 / 53.6  62.1 / 54.1 |          53.0          56.6          53.8
static_hold %: clean 0, dark 0, bright 0, hue 0, chswap 0, static 0, scanline 0

Ranking on heldout_third (not SEEN), by net correct turns = sameF - wrongF (flight settings).
  Wrong-way alone would reward a model that never turns; COLLAPSE = turns on < half the pilot's turn frames.
  r13__mnv3l_b21t3_e15_s3  net  48.3  sameF  50.6  wrongF   2.3          
  r13__mnv3l_b21t3_e15_s2  net  46.3  sameF  51.6  wrongF   5.3          

### heldout_expert: clean
checkpoint               seen      loss    acc  turnR   same  wrong   fwdP  fwdGT    jit |  sameF wrongF   jitF |    ms   p95
r13__mnv3l_b21t3_e15_s2  ?        1.126   61.4   60.7   58.7    2.1   59.6   61.8  0.182 |   52.5    0.0  0.097 |     -     -
r13__mnv3l_b21t3_e15_s3  ?        1.136   60.3   60.7   58.7    2.1   59.1   61.8  0.188 |   57.4    1.7  0.090 |     -     -
  pilot jitter 0.101. same/wrong = of pilot-turn frames, % policy turned the same/opposite way; F = flight settings (mask + EMA 0.7).

### heldout_expert: robustness (acc / turn_same, raw network; static_hold = % frames flight would hold)
checkpoint                        dark        bright           hue        chswap        static      scanline | lighting same   colour same   static same
r13__mnv3l_b21t3_e15_s2   61.4 / 57.4  61.4 / 55.8  61.2 / 59.5  61.4 / 59.1  60.4 / 57.9  59.9 / 54.5 |          56.6          59.3          56.2
r13__mnv3l_b21t3_e15_s3   59.1 / 62.4  59.6 / 58.3  60.7 / 62.4  61.2 / 61.6  59.1 / 62.8  60.1 / 55.4 |          60.3          62.0          59.1
static_hold %: clean 0, dark 0, bright 0, hue 0, chswap 0, static 0, scanline 0

Ranking on heldout_expert (not SEEN), by net correct turns = sameF - wrongF (flight settings).
  Wrong-way alone would reward a model that never turns; COLLAPSE = turns on < half the pilot's turn frames.
  r13__mnv3l_b21t3_e15_s3  net  55.8  sameF  57.4  wrongF   1.7  ?       
  r13__mnv3l_b21t3_e15_s2  net  52.5  sameF  52.5  wrongF   0.0  ?       

#### r13__mnv3l_b21t3_e15_s2 on heldout, clean: per class (vx, vy, vz, yaw)
class                    prec recall  pred% pilot%   confusion (rows pilot, cols policy)
(+0.0,-0.2,+0.0,+0)      41.7   20.4    2.0    4.0      10     0     0     4    35     0
(+0.0,+0.0,+0.0,+0)         -      -    0.0    0.0       0     0     0     0     0     0
(+0.0,+0.2,+0.0,+0)      63.6   40.8    5.4    8.5       2     0    42     0    34    25
(+0.2,-0.2,+0.0,+0)      29.1   37.4    9.6    7.5       8     0     0    34    49     0
(+0.2,+0.0,+0.0,+0)      72.2   73.9   60.4   59.0       3     0    14    79   529    91
(+0.2,+0.2,+0.0,+0)      57.5   61.8   22.5   20.9       1     0    10     0    86   157

#### r13__mnv3l_b21t3_e15_s2 on heldout_other, clean: per class (vx, vy, vz, yaw)
class                    prec recall  pred% pilot%   confusion (rows pilot, cols policy)
(+0.0,-0.2,+0.0,+0)      23.4   58.0    9.6    3.9      40     0     2     0    27     0
(+0.0,+0.0,+0.0,+0)         -      -    0.0    0.0       0     0     0     0     0     0
(+0.0,+0.2,+0.0,+0)      49.6   87.5    7.1    4.0       0     0    63     0     4     5
(+0.2,-0.2,+0.0,+0)      70.8   29.4    8.7   20.8     115     0     3   109   144     0
(+0.2,+0.0,+0.0,+0)      73.3   85.9   64.5   55.1      16     0    29    45   842    48
(+0.2,+0.2,+0.0,+0)      70.6   44.1   10.1   16.2       0     0    30     0   131   127

#### r13__mnv3l_b21t3_e15_s2 on heldout_third, clean: per class (vx, vy, vz, yaw)
class                    prec recall  pred% pilot%   confusion (rows pilot, cols policy)
(+0.0,-0.2,+0.0,+0)      80.0   22.9    0.6    2.1       8     0     0    19     8     0
(+0.0,+0.0,+0.0,+0)         -      -    0.0    0.0       0     0     0     0     0     0
(+0.0,+0.2,+0.0,+0)      57.1   15.7    0.8    3.1       0     0     8     2     1    40
(+0.2,-0.2,+0.0,+0)      36.0   32.3   11.8   13.2       1     0     0    71   135    13
(+0.2,+0.0,+0.0,+0)      74.5   71.2   61.1   63.9       1     0     2    97   757   206
(+0.2,+0.2,+0.0,+0)      39.3   56.9   25.7   17.7       0     0     4     8   115   168

#### r13__mnv3l_b21t3_e15_s2 on heldout_expert, clean: per class (vx, vy, vz, yaw)
class                    prec recall  pred% pilot%   confusion (rows pilot, cols policy)
(+0.0,-0.2,+0.0,+0)      50.0   51.2    6.9    6.8      22     0     0    13     8     0
(+0.0,+0.0,+0.0,+0)         -      -    0.0    0.0       0     0     0     0     0     0
(+0.0,+0.2,+0.0,+0)      46.7   38.9    2.4    2.8       0     0     7     0     8     3
(+0.2,-0.2,+0.0,+0)      24.4   22.6   13.6   14.7      16     0     0    21    55     1
(+0.2,+0.0,+0.0,+0)      74.9   72.2   59.6   61.8       6     0     4    48   283    51
(+0.2,+0.2,+0.0,+0)      50.5   63.6   17.5   13.9       0     0     4     4    24    56

#### r13__mnv3l_b21t3_e15_s3 on heldout, clean: per class (vx, vy, vz, yaw)
class                    prec recall  pred% pilot%   confusion (rows pilot, cols policy)
(+0.0,-0.2,+0.0,+0)      46.7   14.3    1.2    4.0       7     0     0     2    40     0
(+0.0,+0.0,+0.0,+0)         -      -    0.0    0.0       0     0     0     0     0     0
(+0.0,+0.2,+0.0,+0)      58.4   50.5    7.3    8.5       2     0    52     0    23    26
(+0.2,-0.2,+0.0,+0)      21.9   25.3    8.7    7.5       3     0     0    23    65     0
(+0.2,+0.0,+0.0,+0)      71.1   72.2   59.9   59.0       2     0    26    79   517    92
(+0.2,+0.2,+0.0,+0)      57.4   62.6   22.8   20.9       1     0    11     1    82   159

#### r13__mnv3l_b21t3_e15_s3 on heldout_other, clean: per class (vx, vy, vz, yaw)
class                    prec recall  pred% pilot%   confusion (rows pilot, cols policy)
(+0.0,-0.2,+0.0,+0)      24.6   71.0   11.2    3.9      49     0     0     3    15     2
(+0.0,+0.0,+0.0,+0)         -      -    0.0    0.0       0     0     0     0     0     0
(+0.0,+0.2,+0.0,+0)      61.9   83.3    5.4    4.0       0     0    60     0     3     9
(+0.2,-0.2,+0.0,+0)      68.7   36.1   11.0   20.8     114     0     0   134   118     5
(+0.2,+0.0,+0.0,+0)      76.5   80.6   58.0   55.1      35     0    23    58   790    74
(+0.2,+0.2,+0.0,+0)      64.8   57.6   14.4   16.2       1     0    14     0   107   166

#### r13__mnv3l_b21t3_e15_s3 on heldout_third, clean: per class (vx, vy, vz, yaw)
class                    prec recall  pred% pilot%   confusion (rows pilot, cols policy)
(+0.0,-0.2,+0.0,+0)      90.0   25.7    0.6    2.1       9     0     0    14    12     0
(+0.0,+0.0,+0.0,+0)         -      -    0.0    0.0       0     0     0     0     0     0
(+0.0,+0.2,+0.0,+0)      46.2   11.8    0.8    3.1       0     0     6     0     3    42
(+0.2,-0.2,+0.0,+0)      33.7   25.0    9.8   13.2       1     0     0    55   151    13
(+0.2,+0.0,+0.0,+0)      73.7   67.7   58.7   63.9       0     0     3    88   720   252
(+0.2,+0.2,+0.0,+0)      38.7   65.8   30.1   17.7       0     0     4     6    91   194

#### r13__mnv3l_b21t3_e15_s3 on heldout_expert, clean: per class (vx, vy, vz, yaw)
class                    prec recall  pred% pilot%   confusion (rows pilot, cols policy)
(+0.0,-0.2,+0.0,+0)      33.9   48.8    9.8    6.8      21     0     1    13     8     0
(+0.0,+0.0,+0.0,+0)         -      -    0.0    0.0       0     0     0     0     0     0
(+0.0,+0.2,+0.0,+0)      81.8   50.0    1.7    2.8       0     0     9     0     6     3
(+0.2,-0.2,+0.0,+0)      22.8   14.0    9.0   14.7      23     0     0    13    53     4
(+0.2,+0.0,+0.0,+0)      74.7   71.4   59.1   61.8      18     0     0    31   280    63
(+0.2,+0.2,+0.0,+0)      45.7   67.0   20.3   13.9       0     0     1     0    28    59
```
