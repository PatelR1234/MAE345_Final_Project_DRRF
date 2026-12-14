```

### heldout: clean
checkpoint                           seen      loss    acc  turnR   same  wrong   fwdP  fwdGT    jit |  sameF wrongF   jitF |    ms   p95
r14__scr_b21t3_e12_alldata_soup4              0.786   76.1   79.5   79.1    0.4   55.6   59.0  0.119 |   78.5    0.0  0.063 |     -     -
r14__scr_b21t3_e12_alldata_s20       SEEN     0.753   76.6   78.3   78.1    0.2   56.9   59.0  0.114 |   77.3    0.0  0.056 |     -     -
r14__scr_b21t3_e12_alldata_s21       SEEN     0.749   76.9   77.7   77.5    0.2   57.5   59.0  0.126 |   78.1    0.0  0.056 |     -     -
r14__scr_b21t3_e12_alldata_s22       SEEN     0.749   76.5   79.1   78.7    0.4   56.1   59.0  0.134 |   77.9    0.0  0.066 |     -     -
r14__scr_b21t3_e12_alldata_s23       SEEN     0.742   77.7   78.5   78.1    0.4   58.0   59.0  0.117 |   77.3    0.0  0.058 |     -     -
r14__soup_r12x4                               1.014   64.0   59.4   58.4    1.0   61.4   59.0  0.129 |   60.4    0.4  0.051 |     -     -
r14__soup_r12_alldata2                        0.782   76.2   79.5   79.1    0.4   55.7   59.0  0.122 |   78.5    0.0  0.055 |     -     -
r12__scr_b21t3_e12_alldata_s20       SEEN     0.753   76.6   78.3   78.1    0.2   56.9   59.0  0.114 |   77.3    0.0  0.056 |     -     -
r3__ft_comb1_e9_rob_ls2_alldata_s21  SEEN     1.147   69.7   67.4   67.2    0.2   56.1   59.0  0.175 |   73.2    0.0  0.053 |     -     -
r8__ft_comb1thr_e9_rob_ls2_s1                 1.306   62.6   53.5   53.5    0.0   60.8   59.0  0.166 |   58.8    0.0  0.041 |     -     -
  pilot jitter 0.058. same/wrong = of pilot-turn frames, % policy turned the same/opposite way; F = flight settings (mask + EMA 0.7).

### heldout: robustness (acc / turn_same, raw network; static_hold = % frames flight would hold)
checkpoint                                    dark        bright           hue        chswap        static      scanline | lighting same   colour same   static same
r14__scr_b21t3_e12_alldata_soup4      75.9 / 79.9  76.5 / 77.5  75.7 / 78.3  75.1 / 77.3  76.9 / 81.5  73.7 / 71.8 |          78.7          77.8          76.7
r14__scr_b21t3_e12_alldata_s20        77.3 / 79.5  75.4 / 74.8  76.2 / 76.9  75.4 / 76.3  77.0 / 80.9  73.9 / 71.0 |          77.2          76.6          76.0
r14__scr_b21t3_e12_alldata_s21        76.7 / 79.1  76.4 / 76.9  77.6 / 77.5  76.0 / 77.1  77.7 / 80.3  74.2 / 69.6 |          78.0          77.3          74.9
r14__scr_b21t3_e12_alldata_s22        77.8 / 80.3  77.0 / 76.1  78.0 / 77.7  76.9 / 76.9  77.2 / 81.3  74.8 / 70.8 |          78.2          77.3          76.1
r14__scr_b21t3_e12_alldata_s23        76.9 / 77.9  77.8 / 76.3  78.1 / 78.1  77.0 / 77.3  77.7 / 80.9  74.4 / 71.6 |          77.1          77.7          76.3
r14__soup_r12x4                       63.6 / 60.4  63.8 / 60.6  64.3 / 59.4  63.6 / 59.2  64.3 / 64.0  64.0 / 58.6 |          60.5          59.3          61.3
r14__soup_r12_alldata2                76.5 / 80.3  75.5 / 77.1  75.3 / 77.7  74.9 / 77.3  76.7 / 81.1  73.9 / 72.2 |          78.7          77.5          76.7
r12__scr_b21t3_e12_alldata_s20        77.3 / 79.5  75.4 / 74.8  76.2 / 76.9  75.4 / 76.3  77.0 / 80.9  73.9 / 71.0 |          77.2          76.6          76.0
r3__ft_comb1_e9_rob_ls2_alldata_s21   70.2 / 71.6  67.7 / 71.0  67.4 / 64.2  70.7 / 67.4  70.0 / 70.4  68.0 / 57.7 |          71.3          65.8          64.1
r8__ft_comb1thr_e9_rob_ls2_s1         62.5 / 54.5  60.0 / 53.1  61.7 / 49.5  61.8 / 50.1  63.6 / 56.9  63.1 / 49.5 |          53.8          49.8          53.2
static_hold %: clean 0, dark 0, bright 0, hue 0, chswap 0, static 0, scanline 0

Ranking on heldout (not SEEN), by net correct turns = sameF - wrongF (flight settings).
  Wrong-way alone would reward a model that never turns; COLLAPSE = turns on < half the pilot's turn frames.
  r14__scr_b21t3_e12_alldata_soup4     net  78.5  sameF  78.5  wrongF   0.0          
  r14__soup_r12_alldata2               net  78.5  sameF  78.5  wrongF   0.0          
  r14__soup_r12x4                      net  60.0  sameF  60.4  wrongF   0.4          
  r8__ft_comb1thr_e9_rob_ls2_s1        net  58.8  sameF  58.8  wrongF   0.0          

### heldout_other: clean
checkpoint                           seen      loss    acc  turnR   same  wrong   fwdP  fwdGT    jit |  sameF wrongF   jitF |    ms   p95
r14__scr_b21t3_e12_alldata_soup4              1.029   67.3   73.0   70.6    2.4   54.4   55.1  0.152 |   71.0    2.8  0.065 |     -     -
r14__scr_b21t3_e12_alldata_s20                0.992   66.6   69.6   67.5    2.1   56.3   55.1  0.142 |   67.0    2.2  0.055 |     -     -
r14__scr_b21t3_e12_alldata_s21                1.013   66.2   72.0   68.6    3.4   54.8   55.1  0.158 |   68.2    3.9  0.062 |     -     -
r14__scr_b21t3_e12_alldata_s22                0.990   67.8   70.5   68.6    1.9   56.6   55.1  0.145 |   69.6    2.2  0.060 |     -     -
r14__scr_b21t3_e12_alldata_s23                0.999   67.2   71.1   68.6    2.5   55.6   55.1  0.141 |   69.6    2.8  0.064 |     -     -
r14__soup_r12x4                               1.036   66.6   72.0   69.8    2.2   54.6   55.1  0.145 |   72.6    1.8  0.065 |     -     -
r14__soup_r12_alldata2                        1.026   66.6   72.4   69.8    2.6   54.2   55.1  0.144 |   70.4    2.8  0.064 |     -     -
r12__scr_b21t3_e12_alldata_s20                0.992   66.6   69.6   67.5    2.1   56.3   55.1  0.142 |   67.0    2.2  0.055 |     -     -
r3__ft_comb1_e9_rob_ls2_alldata_s21           1.343   63.5   65.6   60.4    5.2   53.4   55.1  0.230 |   65.5    5.8  0.070 |     -     -
r8__ft_comb1thr_e9_rob_ls2_s1                 1.357   62.3   62.5   58.4    4.1   53.8   55.1  0.232 |   66.1    4.6  0.061 |     -     -
  pilot jitter 0.040. same/wrong = of pilot-turn frames, % policy turned the same/opposite way; F = flight settings (mask + EMA 0.7).

### heldout_other: robustness (acc / turn_same, raw network; static_hold = % frames flight would hold)
checkpoint                                    dark        bright           hue        chswap        static      scanline | lighting same   colour same   static same
r14__scr_b21t3_e12_alldata_soup4      65.8 / 70.1  67.7 / 69.5  65.2 / 66.1  65.6 / 69.0  67.0 / 67.8  64.7 / 60.2 |          69.8          67.6          64.0
r14__scr_b21t3_e12_alldata_s20        65.2 / 66.9  67.9 / 67.5  64.7 / 64.4  66.5 / 67.9  67.2 / 65.4  65.2 / 57.2 |          67.2          66.1          61.3
r14__scr_b21t3_e12_alldata_s21        65.5 / 68.4  68.0 / 67.9  65.0 / 64.6  64.1 / 66.2  66.8 / 66.5  63.5 / 55.8 |          68.1          65.4          61.1
r14__scr_b21t3_e12_alldata_s22        66.5 / 69.2  68.9 / 68.1  66.2 / 64.9  66.5 / 68.0  68.1 / 67.6  65.2 / 59.1 |          68.7          66.4          63.4
r14__scr_b21t3_e12_alldata_s23        66.0 / 66.9  68.1 / 67.9  65.7 / 64.8  65.2 / 66.1  68.7 / 67.5  64.9 / 57.4 |          67.4          65.4          62.4
r14__soup_r12x4                       65.6 / 71.0  67.4 / 67.6  65.1 / 66.8  64.2 / 66.8  67.2 / 69.0  63.0 / 59.9 |          69.3          66.8          64.4
r14__soup_r12_alldata2                65.1 / 69.1  67.8 / 69.4  64.3 / 65.5  65.7 / 69.2  66.6 / 67.4  64.0 / 58.2 |          69.2          67.4          62.8
r12__scr_b21t3_e12_alldata_s20        65.2 / 66.9  67.9 / 67.5  64.7 / 64.4  66.5 / 67.9  67.2 / 65.4  65.2 / 57.2 |          67.2          66.1          61.3
r3__ft_comb1_e9_rob_ls2_alldata_s21   61.1 / 63.2  63.9 / 56.4  61.3 / 59.0  62.2 / 61.6  65.0 / 57.0  60.8 / 45.8 |          59.8          60.3          51.4
r8__ft_comb1thr_e9_rob_ls2_s1         60.4 / 61.9  62.5 / 53.5  59.7 / 57.4  61.0 / 60.4  64.3 / 57.1  60.3 / 45.2 |          57.7          58.9          51.2
static_hold %: clean 0, dark 0, bright 0, hue 0, chswap 0, static 0, scanline 0

Ranking on heldout_other (not SEEN), by net correct turns = sameF - wrongF (flight settings).
  Wrong-way alone would reward a model that never turns; COLLAPSE = turns on < half the pilot's turn frames.
  r14__soup_r12x4                      net  70.9  sameF  72.6  wrongF   1.8          
  r14__scr_b21t3_e12_alldata_soup4     net  68.2  sameF  71.0  wrongF   2.8          
  r14__soup_r12_alldata2               net  67.6  sameF  70.4  wrongF   2.8          
  r14__scr_b21t3_e12_alldata_s22       net  67.4  sameF  69.6  wrongF   2.2          
  r14__scr_b21t3_e12_alldata_s23       net  66.9  sameF  69.6  wrongF   2.8          
  r14__scr_b21t3_e12_alldata_s20       net  64.8  sameF  67.0  wrongF   2.2          
  r12__scr_b21t3_e12_alldata_s20       net  64.8  sameF  67.0  wrongF   2.2          
  r14__scr_b21t3_e12_alldata_s21       net  64.4  sameF  68.2  wrongF   3.9          
  r8__ft_comb1thr_e9_rob_ls2_s1        net  61.5  sameF  66.1  wrongF   4.6          
  r3__ft_comb1_e9_rob_ls2_alldata_s21  net  59.8  sameF  65.5  wrongF   5.8          

### heldout_third: clean
checkpoint                           seen      loss    acc  turnR   same  wrong   fwdP  fwdGT    jit |  sameF wrongF   jitF |    ms   p95
r14__scr_b21t3_e12_alldata_soup4              0.903   70.7   73.7   73.2    0.5   56.8   63.9  0.143 |   70.7    0.3  0.066 |     -     -
r14__scr_b21t3_e12_alldata_s20                0.864   71.3   70.4   69.9    0.5   59.7   63.9  0.129 |   68.2    0.2  0.059 |     -     -
r14__scr_b21t3_e12_alldata_s21                0.865   72.1   71.2   70.7    0.5   59.9   63.9  0.131 |   68.6    0.2  0.060 |     -     -
r14__scr_b21t3_e12_alldata_s22                0.865   70.8   70.2   69.7    0.5   59.1   63.9  0.130 |   68.9    0.3  0.059 |     -     -
r14__scr_b21t3_e12_alldata_s23                0.862   70.8   69.7   69.2    0.5   59.7   63.9  0.136 |   67.7    0.2  0.059 |     -     -
r14__soup_r12x4                               1.087   59.1   66.1   61.4    4.7   53.1   63.9  0.154 |   61.2    5.5  0.074 |     -     -
r14__soup_r12_alldata2                        0.901   70.6   73.5   73.0    0.5   56.9   63.9  0.139 |   71.9    0.3  0.062 |     -     -
r12__scr_b21t3_e12_alldata_s20                0.864   71.3   70.4   69.9    0.5   59.7   63.9  0.129 |   68.2    0.2  0.059 |     -     -
r3__ft_comb1_e9_rob_ls2_alldata_s21           1.506   48.7   63.4   56.4    7.0   42.4   63.9  0.305 |   56.6    9.5  0.093 |     -     -
r8__ft_comb1thr_e9_rob_ls2_s1        in-dist  1.390   54.6   70.2   65.6    4.7   44.6   63.9  0.227 |   68.6    6.2  0.075 |     -     -
  pilot jitter 0.113. same/wrong = of pilot-turn frames, % policy turned the same/opposite way; F = flight settings (mask + EMA 0.7).

### heldout_third: robustness (acc / turn_same, raw network; static_hold = % frames flight would hold)
checkpoint                                    dark        bright           hue        chswap        static      scanline | lighting same   colour same   static same
r14__scr_b21t3_e12_alldata_soup4      71.1 / 75.0  68.1 / 72.9  68.3 / 77.2  69.8 / 76.2  68.8 / 73.2  68.8 / 68.9 |          74.0          76.7          71.0
r14__scr_b21t3_e12_alldata_s20        72.1 / 72.5  68.8 / 70.2  69.5 / 73.7  70.1 / 72.4  70.0 / 71.5  68.6 / 67.1 |          71.4          73.0          69.3
r14__scr_b21t3_e12_alldata_s21        72.0 / 71.9  68.3 / 69.6  69.1 / 73.9  70.3 / 72.9  68.9 / 71.2  69.4 / 66.2 |          70.7          73.4          68.7
r14__scr_b21t3_e12_alldata_s22        71.3 / 73.2  68.4 / 70.7  69.4 / 74.5  69.9 / 73.7  69.0 / 70.5  69.0 / 65.7 |          72.0          74.1          68.1
r14__scr_b21t3_e12_alldata_s23        71.6 / 72.7  68.8 / 72.2  68.9 / 74.0  69.8 / 75.5  69.8 / 71.0  69.1 / 65.7 |          72.5          74.8          68.4
r14__soup_r12x4                       58.7 / 62.6  59.6 / 62.9  56.6 / 64.1  56.7 / 64.7  61.1 / 65.6  61.6 / 61.6 |          62.7          64.4          63.6
r14__soup_r12_alldata2                71.2 / 74.7  67.6 / 72.2  68.1 / 76.2  70.2 / 76.4  68.6 / 73.4  68.6 / 69.6 |          73.5          76.3          71.5
r12__scr_b21t3_e12_alldata_s20        72.1 / 72.5  68.8 / 70.2  69.5 / 73.7  70.1 / 72.4  70.0 / 71.5  68.6 / 67.1 |          71.4          73.0          69.3
r3__ft_comb1_e9_rob_ls2_alldata_s21   47.3 / 60.2  53.7 / 53.7  47.3 / 59.1  46.7 / 59.1  53.2 / 58.2  54.4 / 51.6 |          57.0          59.1          54.9
r8__ft_comb1thr_e9_rob_ls2_s1         55.0 / 69.4  55.0 / 60.2  49.9 / 67.4  50.5 / 69.2  57.7 / 64.9  57.8 / 61.1 |          64.8          68.3          63.0
static_hold %: clean 0, dark 0, bright 0, hue 0, chswap 0, static 0, scanline 0

Ranking on heldout_third (not SEEN), by net correct turns = sameF - wrongF (flight settings).
  Wrong-way alone would reward a model that never turns; COLLAPSE = turns on < half the pilot's turn frames.
  r14__soup_r12_alldata2               net  71.5  sameF  71.9  wrongF   0.3          
  r14__scr_b21t3_e12_alldata_soup4     net  70.4  sameF  70.7  wrongF   0.3          
  r14__scr_b21t3_e12_alldata_s22       net  68.6  sameF  68.9  wrongF   0.3          
  r14__scr_b21t3_e12_alldata_s21       net  68.4  sameF  68.6  wrongF   0.2          
  r14__scr_b21t3_e12_alldata_s20       net  68.1  sameF  68.2  wrongF   0.2          
  r12__scr_b21t3_e12_alldata_s20       net  68.1  sameF  68.2  wrongF   0.2          
  r14__scr_b21t3_e12_alldata_s23       net  67.6  sameF  67.7  wrongF   0.2          
  r8__ft_comb1thr_e9_rob_ls2_s1        net  62.4  sameF  68.6  wrongF   6.2  in-dist 
  r14__soup_r12x4                      net  55.7  sameF  61.2  wrongF   5.5          
  r3__ft_comb1_e9_rob_ls2_alldata_s21  net  47.1  sameF  56.6  wrongF   9.5          

### heldout_expert: clean
checkpoint                           seen      loss    acc  turnR   same  wrong   fwdP  fwdGT    jit |  sameF wrongF   jitF |    ms   p95
r14__scr_b21t3_e12_alldata_soup4     ?        1.092   62.3   69.4   68.6    0.8   53.6   61.8  0.203 |   66.9    0.0  0.101 |     -     -
r14__scr_b21t3_e12_alldata_s20       ?        1.052   64.2   69.4   68.2    1.2   55.8   61.8  0.184 |   66.1    0.0  0.101 |     -     -
r14__scr_b21t3_e12_alldata_s21       ?        1.056   62.9   69.0   69.0    0.0   54.9   61.8  0.180 |   65.3    0.0  0.114 |     -     -
r14__scr_b21t3_e12_alldata_s22       ?        1.085   59.8   64.0   62.8    1.2   55.4   61.8  0.228 |   56.6    0.0  0.098 |     -     -
r14__scr_b21t3_e12_alldata_s23       ?        1.067   62.1   66.1   65.3    0.8   55.8   61.8  0.196 |   62.0    0.0  0.092 |     -     -
r14__soup_r12x4                      ?        1.211   55.8   61.2   58.7    2.5   55.0   61.8  0.209 |   52.5    1.2  0.098 |     -     -
r14__soup_r12_alldata2               ?        1.076   62.5   70.7   69.4    1.2   53.8   61.8  0.206 |   67.8    0.0  0.104 |     -     -
r12__scr_b21t3_e12_alldata_s20       ?        1.052   64.2   69.4   68.2    1.2   55.8   61.8  0.184 |   66.1    0.0  0.101 |     -     -
r3__ft_comb1_e9_rob_ls2_alldata_s21  ?        1.577   49.1   45.0   42.6    2.5   56.6   61.8  0.294 |   44.2    3.3  0.089 |     -     -
r8__ft_comb1thr_e9_rob_ls2_s1        ?        1.564   50.0   43.4   42.6    0.8   58.7   61.8  0.263 |   45.9    0.0  0.076 |     -     -
  pilot jitter 0.101. same/wrong = of pilot-turn frames, % policy turned the same/opposite way; F = flight settings (mask + EMA 0.7).

### heldout_expert: robustness (acc / turn_same, raw network; static_hold = % frames flight would hold)
checkpoint                                    dark        bright           hue        chswap        static      scanline | lighting same   colour same   static same
r14__scr_b21t3_e12_alldata_soup4      62.6 / 69.4  59.5 / 67.4  61.0 / 59.9  61.5 / 64.9  62.5 / 73.1  64.4 / 60.7 |          68.4          62.4          66.9
r14__scr_b21t3_e12_alldata_s20        63.6 / 69.8  61.5 / 64.9  63.2 / 62.0  64.7 / 66.1  63.7 / 71.1  66.6 / 59.9 |          67.4          64.0          65.5
r14__scr_b21t3_e12_alldata_s21        63.2 / 68.2  61.0 / 64.9  62.9 / 58.7  63.1 / 66.1  64.8 / 69.8  65.8 / 57.9 |          66.5          62.4          63.8
r14__scr_b21t3_e12_alldata_s22        62.9 / 66.1  57.9 / 62.8  59.5 / 57.9  59.6 / 58.7  60.9 / 69.0  63.1 / 57.9 |          64.5          58.3          63.4
r14__scr_b21t3_e12_alldata_s23        62.6 / 67.8  59.5 / 62.0  61.8 / 55.8  61.2 / 59.9  63.7 / 71.1  65.3 / 59.5 |          64.9          57.9          65.3
r14__soup_r12x4                       55.2 / 57.9  54.6 / 56.2  55.7 / 51.7  56.5 / 55.0  56.5 / 57.4  57.9 / 49.2 |          57.0          53.3          53.3
r14__soup_r12_alldata2                62.9 / 70.7  60.1 / 67.8  62.9 / 63.2  63.1 / 67.8  63.4 / 72.7  64.8 / 59.1 |          69.2          65.5          65.9
r12__scr_b21t3_e12_alldata_s20        63.6 / 69.8  61.5 / 64.9  63.2 / 62.0  64.7 / 66.1  63.7 / 71.1  66.6 / 59.9 |          67.4          64.0          65.5
r3__ft_comb1_e9_rob_ls2_alldata_s21   44.6 / 43.4  48.6 / 44.6  50.0 / 41.3  49.8 / 43.0  49.5 / 43.0  55.0 / 35.5 |          44.0          42.1          39.3
r8__ft_comb1thr_e9_rob_ls2_s1         47.2 / 43.0  49.5 / 40.5  49.8 / 39.7  51.4 / 40.9  51.4 / 40.9  54.1 / 33.1 |          41.7          40.3          37.0
static_hold %: clean 0, dark 0, bright 0, hue 0, chswap 0, static 0, scanline 0

Ranking on heldout_expert (not SEEN), by net correct turns = sameF - wrongF (flight settings).
  Wrong-way alone would reward a model that never turns; COLLAPSE = turns on < half the pilot's turn frames.
  r14__soup_r12_alldata2               net  67.8  sameF  67.8  wrongF   0.0  ?       
  r14__scr_b21t3_e12_alldata_soup4     net  66.9  sameF  66.9  wrongF   0.0  ?       
  r14__scr_b21t3_e12_alldata_s20       net  66.1  sameF  66.1  wrongF   0.0  ?       
  r12__scr_b21t3_e12_alldata_s20       net  66.1  sameF  66.1  wrongF   0.0  ?       
  r14__scr_b21t3_e12_alldata_s21       net  65.3  sameF  65.3  wrongF   0.0  ?       
  r14__scr_b21t3_e12_alldata_s23       net  62.0  sameF  62.0  wrongF   0.0  ?       
  r14__scr_b21t3_e12_alldata_s22       net  56.6  sameF  56.6  wrongF   0.0  ?       
  r14__soup_r12x4                      net  51.2  sameF  52.5  wrongF   1.2  ?       
  r8__ft_comb1thr_e9_rob_ls2_s1        net  45.9  sameF  45.9  wrongF   0.0  ?       COLLAPSE
  r3__ft_comb1_e9_rob_ls2_alldata_s21  net  40.9  sameF  44.2  wrongF   3.3  ?       COLLAPSE
```
