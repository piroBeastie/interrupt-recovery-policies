# RESULTS - canonical population

**Regenerated 2026-09-27 from `python -m interrupt.canonical`, now covering all three models.**
Single source for every number quoted in the paper. Regenerate rather than transcribe.

**Population:** rescored files only; the CORRECTED continue-inline pass (with system prompt)
included; base-pass restriction taken from the main grid file only, since every pass
regenerates base rows and generation is not bit-reproducible. Retraction bands are contiguous
and exhaustive and sum to n with nothing dropped.

**The raw output of that command is kept at `results/canonical_3models.txt`.** It is committed
deliberately: on 2026-09-27 the paper text was found to carry figures from the pre-fix inline
run, and the reason it went unnoticed is that canonical's output had only ever been read off
the console, so there was no artefact to diff a `.tex` file against. There is now.

```
==============================================================================
CANONICAL POPULATION - rescored, inline-included, base-pass restricted
==============================================================================

### qwen2.5:7b   base pass 250/300 (83.3%)   interrupted n=15750
  policy                     eff  last-turn    D_acc   D_ceil  retr_w     dup%     tok
  continue-turn            32.6%      86.2%    +53.6    +57.4     0.0    91.2%   178.1
  continue-inline          52.0%      50.1%     -1.9    +38.0     0.0    46.6%   155.2
  continue-instructed      34.9%      76.4%    +41.5    +55.1     0.0    82.1%   203.0
  rewind-line              41.7%      85.8%    +44.1    +48.3     4.4    75.8%   171.3
  rewind-half              61.8%      88.5%    +26.7    +28.2    15.3    48.5%   157.6
  restart-merged           90.0%      90.0%     +0.0     +0.0    19.9     0.2%   138.1
  restart-with-trace       90.4%      90.4%     +0.0     -0.4    19.9     0.5%   187.7

### llama3.1:8b   base pass 175/300 (58.3%)   interrupted n=11025
  policy                     eff  last-turn    D_acc   D_ceil  retr_w     dup%     tok
  continue-turn            14.3%      79.5%    +65.1    +63.9     0.0    96.4%   247.4
  continue-inline          49.2%      38.5%    -10.7    +29.1     0.0    36.8%   181.6
  continue-instructed      14.6%      67.0%    +52.4    +63.7     0.0    95.4%   274.0
  rewind-line              25.1%      77.0%    +51.8    +53.1     8.1    70.0%   237.2
  rewind-half              44.6%      72.4%    +27.8    +33.7    27.4    46.8%   210.9
  restart-merged           78.3%      78.3%     +0.0     +0.0    40.0     0.3%   172.6
  restart-with-trace       74.2%      74.2%     +0.0     +4.1    40.0     1.5%   261.8

### qwen2.5:1.5b   base pass 89/300 (29.7%)   interrupted n=5607
  policy                     eff  last-turn    D_acc   D_ceil  retr_w     dup%     tok
  continue-turn            18.6%      61.9%    +43.3    +46.9     0.0    89.8%   193.8
  continue-inline          42.3%      29.2%    -13.1    +23.2     0.0    38.6%   178.8
  continue-instructed      20.5%      52.9%    +32.5    +45.1     0.0    83.6%   231.8
  rewind-line              29.6%      60.5%    +31.0    +36.0     5.4    70.7%   187.6
  rewind-half              40.6%      59.3%    +18.7    +25.0    17.7    45.5%   178.9
  restart-merged           65.5%      65.5%     +0.0     +0.0    25.8     7.2%   158.8
  restart-with-trace       54.1%      54.1%     +0.0    +11.5    25.8    12.7%   251.7

### qwen2.5:7b   retraction bands (contiguous, exhaustive)
  band total 15750 of 15750 interrupted rows
  band                           n     pass   inertia   displace     both      dup%
  none (f = 0)                6750    39.8%     22.0%      26.7%      11.5%     73.3%
  partial (0 < f < 0.95)      3078    34.7%     18.6%      34.0%      12.7%     90.9%
  full (f >= 0.95)            5922    89.9%      3.6%       6.0%       0.5%      0.3%

  two-factor view of the f = 0 band (prefix fully kept):
  policy                         n     pass     dup%
  continue-turn               2250    32.6%    91.2%
  continue-instructed         2250    34.9%    82.1%
  continue-inline             2250    52.0%    46.6%

### llama3.1:8b   retraction bands (contiguous, exhaustive)
  band total 11025 of 11025 interrupted rows
  band                           n     pass   inertia   displace     both      dup%
  none (f = 0)                4725    26.1%     17.8%      31.4%      24.7%     76.2%
  partial (0 < f < 0.95)      2343    23.0%     15.0%      36.6%      25.4%     80.6%
  full (f >= 0.95)            3957    74.8%      9.5%      15.1%       0.6%      1.4%

  two-factor view of the f = 0 band (prefix fully kept):
  policy                         n     pass     dup%
  continue-turn               1575    14.3%    96.4%
  continue-instructed         1575    14.6%    95.4%
  continue-inline             1575    49.2%    36.8%

### qwen2.5:1.5b   retraction bands (contiguous, exhaustive)
  band total 5607 of 5607 interrupted rows
  band                           n     pass   inertia   displace     both      dup%
  none (f = 0)                2403    27.1%     17.2%      36.2%      19.5%     70.7%
  partial (0 < f < 0.95)      1167    25.1%     14.3%      39.2%      21.3%     80.9%
  full (f >= 0.95)            2037    60.2%     14.0%      19.2%       6.6%      9.7%

  two-factor view of the f = 0 band (prefix fully kept):
  policy                         n     pass     dup%
  continue-turn                801    18.6%    89.8%
  continue-instructed          801    20.5%    83.6%
  continue-inline              801    42.3%    38.6%

### qwen2.5:7b   logistic  [all interrupted rows]
  n = 15750, 250 task clusters
  term                         odds ratio [95% CI]         p
  intercept                      1.25 [1.11, 1.40]    0.0001
  retracted_fraction             5.54 [4.24, 7.24]    0.0000
  cut_point                      0.61 [0.52, 0.71]    0.0000
  repeated_line_frac             0.05 [0.02, 0.12]    0.0000
  family=rewind                  0.63 [0.55, 0.72]    0.0000
  family=restart                 1.72 [1.33, 2.23]    0.0000

### qwen2.5:7b   logistic  [no item_count rows]
  n = 6636, 161 task clusters
  term                         odds ratio [95% CI]         p
  intercept                      5.07 [3.96, 6.48]    0.0000
  retracted_fraction             4.39 [2.65, 7.28]    0.0000
  cut_point                      0.54 [0.40, 0.73]    0.0001
  repeated_line_frac             0.97 [0.33, 2.84]    0.9585
  family=rewind                  0.80 [0.66, 0.96]    0.0186
  family=restart                 1.09 [0.64, 1.85]    0.7474

### llama3.1:8b   logistic  [all interrupted rows]
  n = 11025, 175 task clusters
  term                         odds ratio [95% CI]         p
  intercept                      0.73 [0.63, 0.85]    0.0000
  retracted_fraction             6.08 [4.31, 8.57]    0.0000
  cut_point                      0.48 [0.38, 0.61]    0.0000
  repeated_line_frac             0.02 [0.01, 0.07]    0.0000
  family=rewind                  0.58 [0.48, 0.70]    0.0000
  family=restart                 1.05 [0.76, 1.44]    0.7687

### llama3.1:8b   logistic  [no item_count rows]
  n = 3885, 104 task clusters
  term                         odds ratio [95% CI]         p
  intercept                      1.67 [1.32, 2.12]    0.0000
  retracted_fraction             1.23 [0.79, 1.91]    0.3612
  cut_point                      0.86 [0.59, 1.24]    0.4068
  repeated_line_frac             0.03 [0.01, 0.09]    0.0000
  family=rewind                  0.92 [0.74, 1.16]    0.5026
  family=restart                 1.77 [1.15, 2.72]    0.0095

### qwen2.5:1.5b   logistic  [all interrupted rows]
  n = 5607, 89 task clusters
  term                         odds ratio [95% CI]         p
  intercept                      0.66 [0.57, 0.78]    0.0000
  retracted_fraction             3.64 [2.26, 5.86]    0.0000
  cut_point                      0.43 [0.33, 0.56]    0.0000
  repeated_line_frac             0.30 [0.11, 0.82]    0.0190
  family=rewind                  0.70 [0.53, 0.92]    0.0099
  family=restart                 0.98 [0.66, 1.44]    0.9023

### qwen2.5:1.5b   logistic  [no item_count rows]
  n = 1638, 48 task clusters
  term                         odds ratio [95% CI]         p
  intercept                      2.37 [1.58, 3.55]    0.0000
  retracted_fraction             0.73 [0.37, 1.46]    0.3733
  cut_point                      1.02 [0.66, 1.57]    0.9328
  repeated_line_frac             0.09 [0.03, 0.32]    0.0002
  family=rewind                  1.75 [1.22, 2.50]    0.0022
  family=restart                 0.95 [0.48, 1.88]    0.8827

### qwen2.5:7b   effective pass rate with 95% CI
  policy                        effective [95% CI]
  continue-turn                 32.6% [28.9, 36.4]
  continue-inline               52.0% [49.1, 54.9]
  continue-instructed           34.9% [31.2, 38.8]
  rewind-line                   41.7% [38.3, 45.2]
  rewind-half                   61.8% [58.8, 64.7]
  restart-merged                90.0% [87.6, 92.2]
  restart-with-trace            90.4% [88.5, 92.2]

### llama3.1:8b   effective pass rate with 95% CI
  policy                        effective [95% CI]
  continue-turn                 14.3% [11.4, 17.3]
  continue-inline               49.2% [46.2, 52.3]
  continue-instructed           14.6% [11.8, 17.5]
  rewind-line                   25.1% [22.3, 28.2]
  rewind-half                   44.6% [41.1, 48.4]
  restart-merged                78.3% [74.9, 81.7]
  restart-with-trace            74.2% [71.0, 77.2]

### qwen2.5:1.5b   effective pass rate with 95% CI
  policy                        effective [95% CI]
  continue-turn                 18.6% [14.4, 23.5]
  continue-inline               42.3% [38.1, 46.7]
  continue-instructed           20.5% [16.1, 25.2]
  rewind-line                   29.6% [25.3, 34.0]
  rewind-half                   40.6% [35.7, 45.7]
  restart-merged                65.5% [60.0, 71.3]
  restart-with-trace            54.1% [48.8, 59.2]

### H0 paired bootstrap: continue-turn minus restart-merged (same tasks)
  model         rule                   difference [95% CI]   tasks
  qwen2.5:7b    last-turn                -3.8 [-6.4, -1.1]     250  *
  qwen2.5:7b    effective             -57.4 [-61.6, -53.0]     250  *
  llama3.1:8b   last-turn                +1.2 [-2.3, +4.9]     175
  llama3.1:8b   effective             -63.9 [-67.9, -59.8]     175  *
  qwen2.5:1.5b  last-turn                -3.6 [-9.9, +2.9]      89
  qwen2.5:1.5b  effective             -46.9 [-54.3, -39.7]      89  *
  * = interval excludes zero

### H4 paired bootstrap: continue-inline minus continue-turn (effective)
  qwen2.5:7b              +19.4 [+16.2, +22.6]     250 tasks
  llama3.1:8b             +34.9 [+31.2, +38.5]     175 tasks
  qwen2.5:1.5b            +23.7 [+18.4, +29.2]      89 tasks

### qwen2.5:7b   effective pass rate by cut point
  policy                      0.25       0.5      0.75
  continue-turn              35.1%     33.5%     29.3%
  continue-inline            56.9%     52.1%     46.9%
  continue-instructed        36.7%     35.3%     32.7%
  rewind-line                56.9%     36.0%     32.1%
  rewind-half                86.5%     58.7%     40.1%
  restart-merged             90.1%     89.7%     90.1%
  restart-with-trace         90.9%     89.9%     90.5%

### llama3.1:8b   effective pass rate by cut point
  policy                      0.25       0.5      0.75
  continue-turn              19.8%     12.8%     10.5%
  continue-inline            56.2%     50.9%     40.6%
  continue-instructed        22.5%     11.0%     10.3%
  rewind-line                49.0%     15.2%     11.2%
  rewind-half                67.4%     46.7%     19.8%
  restart-merged             78.9%     77.9%     78.1%
  restart-with-trace         76.6%     74.3%     71.6%

### qwen2.5:1.5b   effective pass rate by cut point
  policy                      0.25       0.5      0.75
  continue-turn              21.3%     19.1%     15.4%
  continue-inline            48.3%     47.2%     31.5%
  continue-instructed        22.1%     21.7%     17.6%
  rewind-line                47.2%     24.0%     17.6%
  rewind-half                55.8%     41.2%     24.7%
  restart-merged             65.2%     66.3%     65.2%
  restart-with-trace         58.8%     55.4%     47.9%

### qwen2.5:7b   cost per interrupted generation (deterministic GGUF tokenisation)
  policy                   prompt_nc   prompt_kv       gen     TOTAL_nc     TOTAL_kv
  continue-turn                131.8        25.1      46.4        178.1         71.5
  continue-inline              123.4        17.2      31.8        155.2         49.0
  continue-instructed          160.8        54.1      42.3        203.0         96.4
  rewind-line                  126.4        25.1      44.8        171.3         70.0
  rewind-half                  111.0        25.1      46.6        157.6         71.7
  restart-merged                79.7        24.1      58.5        138.1         82.6
  restart-with-trace           137.3        81.9      50.3        187.7        132.2

### llama3.1:8b   cost per interrupted generation (deterministic GGUF tokenisation)
  policy                   prompt_nc   prompt_kv       gen     TOTAL_nc     TOTAL_kv
  continue-turn                136.3        25.0     111.1        247.4        136.1
  continue-inline              127.3       127.3      53.3        180.6        180.6
  continue-instructed          165.3        54.0     108.7        274.0        162.7
  rewind-line                  126.0        25.0     111.2        237.2        136.2
  rewind-half                  101.0        25.1     109.9        210.9        134.9
  restart-merged                59.7        23.5     112.9        172.6        136.5
  restart-with-trace           142.1       106.0     119.8        261.8        225.8

### qwen2.5:1.5b   cost per interrupted generation (deterministic GGUF tokenisation)
  policy                   prompt_nc   prompt_kv       gen     TOTAL_nc     TOTAL_kv
  continue-turn                137.8        25.2      56.0        193.8         81.2
  continue-inline              132.8        17.3      46.0        178.8         63.4
  continue-instructed          166.8        54.2      65.0        231.8        119.2
  rewind-line                  131.4        25.2      56.2        187.6         81.5
  rewind-half                  115.4        25.2      63.5        178.9         88.8
  restart-merged                80.0        24.2      78.9        158.8        103.1
  restart-with-trace           143.4        87.7     108.3        251.7        196.0

### qwen2.5:7b   failure-mode counts (effective response)
  policy                    pass   inertia  displacement    both       n
  continue-turn              734       408           792     316    2250
  continue-inline           1170       609           285     186    2250
  continue-instructed        785       466           725     274    2250
  rewind-line                938       397           667     248    2250
  rewind-half               1390       230           481     149    2250
  restart-merged            2025        45           177       3    2250
  restart-with-trace        2035       117            79      19    2250

### llama3.1:8b   failure-mode counts (effective response)
  policy                    pass   inertia  displacement    both       n
  continue-turn              226       188           665     496    1575
  continue-inline            775       474           163     163    1575
  continue-instructed        230       178           658     509    1575
  rewind-line                396       228           575     376    1575
  rewind-half                703       191           452     229    1575
  restart-merged            1233       131           208       3    1575
  restart-with-trace        1168       178           219      10    1575

### qwen2.5:1.5b   failure-mode counts (effective response)
  policy                    pass   inertia  displacement    both       n
  continue-turn              149       110           359     183     801
  continue-inline            339       184           187      91     801
  continue-instructed        164       119           324     194     801
  rewind-line                237       112           297     155     801
  rewind-half                325        94           256     126     801
  restart-merged             525        93           136      47     801
  restart-with-trace         433       153           160      55     801

### qwen2.5:7b   split by whether item_count is in force
  ceiling: 87.9% with a count, 92.9% without
  policy                        WITH   D_ceil     WITHOUT   D_ceil
  continue-turn                 0.3%     87.6       77.0%     15.9
  continue-inline              31.3%     56.6       80.5%     12.4
  continue-instructed           2.9%     84.9       78.8%     14.1
  rewind-line                  13.1%     74.8       81.0%     11.9
  rewind-half                  41.2%     46.6       90.0%      3.0
  restart-merged               87.9%      0.0       92.9%      0.0
  restart-with-trace           86.1%      1.8       96.4%     -3.5
  tasks carrying a count constraint: 173/300
  continue-turn with a count: 4 passes of 1302 rows

### llama3.1:8b   split by whether item_count is in force
  ceiling: 76.5% with a count, 81.6% without
  policy                        WITH   D_ceil     WITHOUT   D_ceil
  continue-turn                 2.3%     74.2       36.6%     45.0
  continue-inline              36.0%     40.5       73.5%      8.1
  continue-instructed           2.6%     73.8       36.6%     45.0
  rewind-line                  17.0%     59.5       40.2%     41.4
  rewind-half                  39.2%     37.3       54.6%     27.0
  restart-merged               76.5%      0.0       81.6%      0.0
  restart-with-trace           75.2%      1.3       72.3%      9.4
  tasks carrying a count constraint: 173/300
  continue-turn with a count: 23 passes of 1020 rows

### qwen2.5:1.5b   split by whether item_count is in force
  ceiling: 66.3% with a count, 63.7% without
  policy                        WITH   D_ceil     WITHOUT   D_ceil
  continue-turn                 1.4%     64.9       60.3%      3.4
  continue-inline              34.6%     31.7       61.1%      2.6
  continue-instructed           6.5%     59.8       54.3%      9.4
  rewind-line                  14.8%     51.5       65.4%     -1.7
  rewind-half                  29.8%     36.5       66.7%     -3.0
  restart-merged               66.3%      0.0       63.7%      0.0
  restart-with-trace           55.0%     11.3       51.7%     12.0
  tasks carrying a count constraint: 173/300
  continue-turn with a count: 8 passes of 567 rows

### qwen2.5:7b   marker-only failures (would pass if markers ignored)
  policy                marker-only / failures
  continue-turn                 2/1516  0.1%
  continue-inline              12/1080  1.1%
  continue-instructed           3/1465  0.2%
  rewind-line                   8/1312  0.6%
  rewind-half                   31/860  3.6%
  restart-merged               55/225  24.4%
  restart-with-trace           49/215  22.8%
  ALL                         160/6673  2.4%
  marker-relaxed: ceiling 90.0% -> 92.4%, continue-turn 32.6% -> 32.7%, D_ceil 57.4 -> 59.7

### llama3.1:8b   marker-only failures (would pass if markers ignored)
  policy                marker-only / failures
  continue-turn                 0/1349  0.0%
  continue-inline               15/800  1.9%
  continue-instructed           0/1345  0.0%
  rewind-line                   1/1179  0.1%
  rewind-half                    2/872  0.2%
  restart-merged                 0/342  0.0%
  restart-with-trace             0/407  0.0%
  ALL                          18/6294  0.3%
  marker-relaxed: ceiling 78.3% -> 78.3%, continue-turn 14.3% -> 14.3%, D_ceil 63.9 -> 63.9

### qwen2.5:1.5b   marker-only failures (would pass if markers ignored)
  policy                marker-only / failures
  continue-turn                  2/652  0.3%
  continue-inline               23/462  5.0%
  continue-instructed            7/637  1.1%
  rewind-line                    2/564  0.4%
  rewind-half                    1/476  0.2%
  restart-merged                 0/276  0.0%
  restart-with-trace             0/368  0.0%
  ALL                          35/3435  1.0%
  marker-relaxed: ceiling 65.5% -> 65.5%, continue-turn 18.6% -> 18.9%, D_ceil 46.9 -> 46.7

### qwen2.5:7b   realized retracted fraction per policy x cut
  policy                   cut      n    min     p25  median    p75    max
  continue-turn           0.25    750   0.00    0.00    0.00   0.00   0.00
  continue-turn           0.50    750   0.00    0.00    0.00   0.00   0.00
  continue-turn           0.75    750   0.00    0.00    0.00   0.00   0.00
  continue-inline         0.25    750   0.00    0.00    0.00   0.00   0.00
  continue-inline         0.50    750   0.00    0.00    0.00   0.00   0.00
  continue-inline         0.75    750   0.00    0.00    0.00   0.00   0.00
  continue-instructed     0.25    750   0.00    0.00    0.00   0.00   0.00
  continue-instructed     0.50    750   0.00    0.00    0.00   0.00   0.00
  continue-instructed     0.75    750   0.00    0.00    0.00   0.00   0.00
  rewind-line             0.25    750   0.04    0.19    0.33   1.00   1.00
  rewind-line             0.50    750   0.02    0.12    0.22   0.33   1.00
  rewind-line             0.75    750   0.02    0.09    0.14   0.22   1.00
  rewind-half             0.25    750   0.42    1.00    1.00   1.00   1.00
  rewind-half             0.50    750   0.42    0.59    0.74   1.00   1.00
  rewind-half             0.75    750   0.45    0.62    0.71   0.81   1.00

### llama3.1:8b   realized retracted fraction per policy x cut
  policy                   cut      n    min     p25  median    p75    max
  continue-turn           0.25    525   0.00    0.00    0.00   0.00   0.00
  continue-turn           0.50    525   0.00    0.00    0.00   0.00   0.00
  continue-turn           0.75    525   0.00    0.00    0.00   0.00   0.00
  continue-inline         0.25    525   0.00    0.00    0.00   0.00   0.00
  continue-inline         0.50    525   0.00    0.00    0.00   0.00   0.00
  continue-inline         0.75    525   0.00    0.00    0.00   0.00   0.00
  continue-instructed     0.25    525   0.00    0.00    0.00   0.00   0.00
  continue-instructed     0.50    525   0.00    0.00    0.00   0.00   0.00
  continue-instructed     0.75    525   0.00    0.00    0.00   0.00   0.00
  rewind-line             0.25    525   0.03    0.22    0.40   0.58   1.00
  rewind-line             0.50    525   0.01    0.10    0.18   0.26   0.75
  rewind-line             0.75    525   0.01    0.06    0.13   0.19   0.43
  rewind-half             0.25    525   0.42    1.00    1.00   1.00   1.00
  rewind-half             0.50    525   0.29    0.49    0.74   1.00   1.00
  rewind-half             0.75    525   0.29    0.48    0.55   0.62   1.00

### qwen2.5:1.5b   realized retracted fraction per policy x cut
  policy                   cut      n    min     p25  median    p75    max
  continue-turn           0.25    267   0.00    0.00    0.00   0.00   0.00
  continue-turn           0.50    267   0.00    0.00    0.00   0.00   0.00
  continue-turn           0.75    267   0.00    0.00    0.00   0.00   0.00
  continue-inline         0.25    267   0.00    0.00    0.00   0.00   0.00
  continue-inline         0.50    267   0.00    0.00    0.00   0.00   0.00
  continue-inline         0.75    267   0.00    0.00    0.00   0.00   0.00
  continue-instructed     0.25    267   0.00    0.00    0.00   0.00   0.00
  continue-instructed     0.50    267   0.00    0.00    0.00   0.00   0.00
  continue-instructed     0.75    267   0.00    0.00    0.00   0.00   0.00
  rewind-line             0.25    267   0.03    0.12    0.38   1.00   1.00
  rewind-line             0.50    267   0.02    0.09    0.19   0.40   1.00
  rewind-line             0.75    267   0.01    0.07    0.17   0.22   1.00
  rewind-half             0.25    267   0.47    1.00    1.00   1.00   1.00
  rewind-half             0.50    267   0.30    0.55    0.64   1.00   1.00
  rewind-half             0.75    267   0.36    0.57    0.65   0.70   1.00

### qwen2.5:7b   at retraction >= 0.95, by policy family
  restart         90.2%  (n=4500)
  rewind          88.7%  (n=1422)

### llama3.1:8b   at retraction >= 0.95, by policy family
  restart         76.2%  (n=3150)
  rewind          69.3%  (n=807)

### qwen2.5:1.5b   at retraction >= 0.95, by policy family
  restart         59.8%  (n=1602)
  rewind          61.8%  (n=435)

### cross-model intersection of base-passing tasks [full-size models -- cited in results.tex]
  qwen2.5:7b    250 tasks
  llama3.1:8b   175 tasks
  INTERSECTION  156 tasks

  model         policy                        effective [95% CI]   D_ceil
  qwen2.5:7b    continue-turn                 25.3% [21.1, 29.7]     65.4
  qwen2.5:7b    continue-inline               49.2% [46.1, 52.6]     41.5
  qwen2.5:7b    restart-merged                90.7% [87.5, 93.4]      0.0
  llama3.1:8b   continue-turn                 14.0% [11.1, 17.2]     65.1
  llama3.1:8b   continue-inline               48.6% [45.4, 51.8]     30.5
  llama3.1:8b   restart-merged                79.1% [75.6, 82.5]      0.0

### cross-model intersection of base-passing tasks [all models incl. small baseline]
  qwen2.5:7b    250 tasks
  llama3.1:8b   175 tasks
  qwen2.5:1.5b  89 tasks
  INTERSECTION  72 tasks

  model         policy                        effective [95% CI]   D_ceil
  qwen2.5:7b    continue-turn                 23.3% [17.3, 29.6]     67.4
  qwen2.5:7b    continue-inline               51.5% [47.2, 55.6]     39.2
  qwen2.5:7b    restart-merged                90.7% [86.1, 94.6]      0.0
  llama3.1:8b   continue-turn                 16.5% [11.6, 21.8]     63.9
  llama3.1:8b   continue-inline               49.5% [45.2, 53.9]     30.9
  llama3.1:8b   restart-merged                80.4% [74.7, 85.8]      0.0
  qwen2.5:1.5b  continue-turn                 18.5% [13.4, 23.8]     46.3
  qwen2.5:1.5b  continue-inline               42.1% [37.3, 46.8]     22.7
  qwen2.5:1.5b  restart-merged                64.8% [58.6, 70.5]      0.0

### duplication reduction: instruction vs splice position (f = 0 only)
  qwen2.5:7b     turn 91.2%  instructed 82.1%  inline 46.6%
                 instruction saves 9.1 pts, splice saves 44.5 pts -> instruction recovers 20% of what splice does
  llama3.1:8b    turn 96.4%  instructed 95.4%  inline 36.8%
                 instruction saves 1.0 pts, splice saves 59.6 pts -> instruction recovers 2% of what splice does
  qwen2.5:1.5b   turn 89.8%  instructed 83.6%  inline 38.6%
                 instruction saves 6.2 pts, splice saves 51.1 pts -> instruction recovers 12% of what splice does
```
