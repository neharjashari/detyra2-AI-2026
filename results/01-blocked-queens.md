# Rezultatet - Problemi 1: Blocked N-Queens me A*

Gjeneruar me `python -m informed_search bench` më 2026-11-30 (Python 3.13.18, Linux x86_64).
Numri i nyjeve dhe kostot janë deterministike (seed-et janë fikse); kohët varen nga kompjuteri. Kufiri: 2,000,000 nyje të zgjeruara për ekzekutim.

## 1. Hapësira e kërkimit

| instanca | tabela | të bllokuara | N qeliza të lira C(N²-b, N) | një për rresht | veprime për gjendje |
|---|---|---|---|---|---|
| example-4 | 4 x 4 | 3 | 715 | 108 | 9 |
| random 6x6, 25% | 6 x 6 | 9 | 296,010 | 7,200 | 21 |
| random 7x7, 25% | 7 x 7 | 12 | 1.03e7 | 97,200 | 30 |
| random 8x8, 30% | 8 x 8 | 19 | 2.16e8 | 882,000 | 37 |
| csplib-block-10-20-1 | 10 x 10 | 20 | 1.65e12 | 9.75e8 | 70 |
| csplib-block-10-30-1 | 10 x 10 | 30 | 3.97e11 | 2.37e8 | 60 |
| csplib-block-10-40-2 | 10 x 10 | 40 | 7.54e10 | 4.21e7 | 50 |

## 2. Heuristikat kundrejt kostos së saktë h* (të gjitha gjendjet e tabelave të vogla)

h* llogaritet me BFS nga të gjitha gjendjet qëllim. "Mbivlerëson" = h(s) > h*(s).

| tabela | gjendje | h* max | heuristika | mbivlerëson | max (h - h*) | mesatarja h / h* |
|---|---|---|---|---|---|---|
| example-4 | 108 | 4 | h1 çifte që sulmohen | 50.9% | 3 | 1.25 |
| example-4 | 108 | 4 | h2 mbretëresha të sulmuara | 65.7% | 3 | 1.47 |
| example-4 | 108 | 4 | h3 teprica e linjave | 34.3% | 2 | 1.12 |
| example-4 | 108 | 4 | h4 teprica maksimale | 0.0% | 0 | 0.61 |
| random 6x6, 25% | 7200 | 6 | h1 çifte që sulmohen | 65.8% | 8 | 1.37 |
| random 6x6, 25% | 7200 | 6 | h2 mbretëresha të sulmuara | 79.5% | 4 | 1.42 |
| random 6x6, 25% | 7200 | 6 | h3 teprica e linjave | 51.6% | 5 | 1.18 |
| random 6x6, 25% | 7200 | 6 | h4 teprica maksimale | 0.0% | 0 | 0.60 |
| random 7x7, 25% | 97200 | 6 | h1 çifte që sulmohen | 88.4% | 12 | 1.71 |
| random 7x7, 25% | 97200 | 6 | h2 mbretëresha të sulmuara | 96.5% | 5 | 1.65 |
| random 7x7, 25% | 97200 | 6 | h3 teprica e linjave | 80.7% | 6 | 1.43 |
| random 7x7, 25% | 97200 | 6 | h4 teprica maksimale | 0.0% | 0 | 0.70 |
| random 8x8, 30% | 882000 | 8 | h1 çifte që sulmohen | 80.8% | 17 | 1.50 |
| random 8x8, 30% | 882000 | 8 | h2 mbretëresha të sulmuara | 89.5% | 6 | 1.42 |
| random 8x8, 30% | 882000 | 8 | h3 teprica e linjave | 66.3% | 8 | 1.24 |
| random 8x8, 30% | 882000 | 8 | h4 teprica maksimale | 0.0% | 0 | 0.60 |

## 3. A* me secilën heuristikë dhe greedy best-first me h1

Fillimi: `-` = qeliza e parë e lirë në çdo rresht, numër = seed i gjendjes së rastit. Kosto optimale = kosto e A* me h4 (e pranueshme).

| instanca | fillimi | algoritmi | statusi | lëvizje | optimumi | të zgjeruara | të gjeneruara | frontier max | b* | koha (s) |
|---|---|---|---|---|---|---|---|---|---|---|
| example-4 | - | A* h0 | solved | 3 | 3 | 54 | 486 | 52 | 7.50 | 0.001 |
| example-4 | - | A* h1 | solved | 4 | 3 | 11 | 99 | 48 | 2.84 | 0.000 |
| example-4 | - | A* h2 | solved | 4 | 3 | 14 | 126 | 61 | 3.04 | 0.000 |
| example-4 | - | A* h3 | solved | 4 | 3 | 11 | 99 | 48 | 2.84 | 0.000 |
| example-4 | - | A* h4 | solved | 3 | 3 | 17 | 153 | 50 | 4.98 | 0.000 |
| example-4 | - | greedy h1 | solved | 4 | 3 | 14 | 126 | 56 | 3.04 | 0.000 |
| csplib-block-10-20-1 | 1 | A* h1 | solved | 7 | 6 | 8 | 560 | 499 | 2.27 | 0.004 |
| csplib-block-10-20-1 | 1 | A* h2 | solved | 7 | 6 | 7 | 490 | 434 | 2.23 | 0.003 |
| csplib-block-10-20-1 | 1 | A* h3 | solved | 7 | 6 | 8 | 560 | 499 | 2.27 | 0.004 |
| csplib-block-10-20-1 | 1 | A* h4 | solved | 6 | 6 | 2,873 | 201,110 | 118,708 | 7.47 | 0.995 |
| csplib-block-10-20-1 | 1 | greedy h1 | solved | 7 | 6 | 8 | 560 | 499 | 2.27 | 0.004 |
| csplib-block-10-20-1 | 2 | A* h1 | solved | 5 | 5 | 5 | 350 | 316 | 2.98 | 0.002 |
| csplib-block-10-20-1 | 2 | A* h2 | solved | 5 | 5 | 5 | 350 | 316 | 2.98 | 0.002 |
| csplib-block-10-20-1 | 2 | A* h3 | solved | 5 | 5 | 5 | 350 | 316 | 2.98 | 0.002 |
| csplib-block-10-20-1 | 2 | A* h4 | solved | 5 | 5 | 34 | 2,380 | 1,957 | 4.50 | 0.015 |
| csplib-block-10-20-1 | 2 | greedy h1 | solved | 5 | 5 | 5 | 350 | 316 | 2.98 | 0.002 |
| csplib-block-10-20-1 | 3 | A* h1 | solved | 6 | 5 | 130 | 9,100 | 7,123 | 4.38 | 0.055 |
| csplib-block-10-20-1 | 3 | A* h2 | solved | 6 | 5 | 52 | 3,640 | 3,077 | 3.72 | 0.022 |
| csplib-block-10-20-1 | 3 | A* h3 | solved | 5 | 5 | 460 | 32,200 | 24,445 | 7.76 | 0.195 |
| csplib-block-10-20-1 | 3 | A* h4 | solved | 5 | 5 | 206 | 14,420 | 10,538 | 6.57 | 0.081 |
| csplib-block-10-20-1 | 3 | greedy h1 | solved | 9 | 5 | 14 | 980 | 849 | 1.99 | 0.006 |
| csplib-block-10-30-1 | 1 | A* h1 | solved | 7 | 6 | 13 | 780 | 672 | 2.40 | 0.005 |
| csplib-block-10-30-1 | 1 | A* h2 | solved | 8 | 6 | 45 | 2,700 | 2,245 | 2.52 | 0.016 |
| csplib-block-10-30-1 | 1 | A* h3 | solved | 7 | 6 | 13 | 780 | 672 | 2.40 | 0.005 |
| csplib-block-10-30-1 | 1 | A* h4 | solved | 6 | 6 | 2,318 | 139,080 | 79,912 | 7.02 | 0.669 |
| csplib-block-10-30-1 | 1 | greedy h1 | solved | 18 | 6 | 70 | 4,200 | 3,410 | 1.49 | 0.026 |
| csplib-block-10-30-1 | 2 | A* h1 | solved | 8 | 7 | 166 | 9,960 | 7,800 | 3.00 | 0.063 |
| csplib-block-10-30-1 | 2 | A* h2 | solved | 8 | 7 | 258 | 15,480 | 12,101 | 3.19 | 0.091 |
| csplib-block-10-30-1 | 2 | A* h3 | solved | 7 | 7 | 7 | 420 | 368 | 2.17 | 0.003 |
| csplib-block-10-30-1 | 2 | A* h4 | solved | 7 | 7 | 21,097 | 1,265,820 | 520,577 | 7.29 | 5.100 |
| csplib-block-10-30-1 | 2 | greedy h1 | solved | 15 | 7 | 45 | 2,700 | 2,186 | 1.58 | 0.016 |
| csplib-block-10-30-1 | 3 | A* h1 | solved | 5 | 5 | 6 | 360 | 324 | 2.99 | 0.002 |
| csplib-block-10-30-1 | 3 | A* h2 | solved | 7 | 5 | 12 | 720 | 631 | 2.37 | 0.004 |
| csplib-block-10-30-1 | 3 | A* h3 | solved | 5 | 5 | 6 | 360 | 324 | 2.99 | 0.002 |
| csplib-block-10-30-1 | 3 | A* h4 | solved | 5 | 5 | 142 | 8,520 | 6,238 | 5.89 | 0.048 |
| csplib-block-10-30-1 | 3 | greedy h1 | solved | 5 | 5 | 6 | 360 | 324 | 2.99 | 0.002 |
| csplib-block-10-40-2 | 1 | A* h1 | solved | 9 | 8 | 2,081 | 104,050 | 68,429 | 3.48 | 0.540 |
| csplib-block-10-40-2 | 1 | A* h2 | solved | 8 | 8 | 2,040 | 102,000 | 68,411 | 4.08 | 0.521 |
| csplib-block-10-40-2 | 1 | A* h3 | solved | 9 | 8 | 3,723 | 186,150 | 112,391 | 3.72 | 0.941 |
| csplib-block-10-40-2 | 1 | A* h4 | solved | 8 | 8 | 94,443 | 4,722,150 | 1,188,427 | 6.69 | 14.6 |
| csplib-block-10-40-2 | 1 | greedy h1 | solved | 11 | 8 | 247 | 12,350 | 9,020 | 2.23 | 0.068 |
| csplib-block-10-40-2 | 2 | A* h1 | solved | 8 | 7 | 85 | 4,250 | 3,287 | 2.68 | 0.024 |
| csplib-block-10-40-2 | 2 | A* h2 | solved | 9 | 7 | 322 | 16,100 | 12,310 | 2.79 | 0.088 |
| csplib-block-10-40-2 | 2 | A* h3 | solved | 8 | 7 | 71 | 3,550 | 2,757 | 2.62 | 0.020 |
| csplib-block-10-40-2 | 2 | A* h4 | solved | 7 | 7 | 5,874 | 293,700 | 139,030 | 5.88 | 1.240 |
| csplib-block-10-40-2 | 2 | greedy h1 | solved | 17 | 7 | 43 | 2,150 | 1,753 | 1.47 | 0.013 |
| csplib-block-10-40-2 | 3 | A* h1 | solved | 9 | 8 | 3,389 | 169,450 | 102,656 | 3.68 | 0.872 |
| csplib-block-10-40-2 | 3 | A* h2 | solved | 9 | 8 | 2,373 | 118,650 | 80,096 | 3.53 | 0.625 |
| csplib-block-10-40-2 | 3 | A* h3 | solved | 9 | 8 | 4,427 | 221,350 | 127,296 | 3.79 | 1.116 |
| csplib-block-10-40-2 | 3 | A* h4 | solved | 8 | 8 | 97,799 | 4,889,950 | 1,226,767 | 6.72 | 15.1 |
| csplib-block-10-40-2 | 3 | greedy h1 | solved | 15 | 8 | 441 | 22,050 | 16,063 | 1.85 | 0.124 |

## 4. Përmbledhje për 9 ekzekutimet në tabelat 10 x 10

| algoritmi | të zgjidhura | me kosto optimale | lëvizje gjithsej | mbi optimumin | të zgjeruara gjithsej | koha gjithsej (s) |
|---|---|---|---|---|---|---|
| A* h1 | 9/9 | 2/9 | 64 | 7 | 5,883 | 1.567 |
| A* h2 | 9/9 | 2/9 | 67 | 10 | 5,114 | 1.371 |
| A* h3 | 9/9 | 4/9 | 62 | 5 | 8,720 | 2.289 |
| A* h4 | 9/9 | 9/9 | 57 | 0 | 224,786 | 37.9 |
| greedy h1 | 9/9 | 2/9 | 102 | 45 | 879 | 0.261 |
