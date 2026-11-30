# Rezultatet - Problemi 1: Blocked N-Queens me A*

Gjeneruar me `python -m informed_search bench` më 2026-11-30 (Python 3.13.18, Linux x86_64).
Numri i nyjeve dhe kostot janë deterministike (seed-et janë fikse); kohët varen nga kompjuteri. Kufiri: 60 s ose 2 000 000 nyje të zgjeruara për ekzekutim.

## 1. Hapësira e kërkimit

| instanca | tabela | të bllokuara | N mbretëresha kudo | një për rresht | veprime për gjendje |
|---|---|---|---|---|---|
| example-4 | 4 x 4 | 3 | 28,561 | 108 | 9 |
| random 6x6, 25% | 6 x 6 | 9 | 3.87e8 | 7,200 | 21 |
| random 7x7, 25% | 7 x 7 | 12 | 9.49e10 | 97,200 | 30 |
| random 8x8, 30% | 8 x 8 | 19 | 1.68e13 | 882,000 | 37 |
| csplib-block-10-20-1 | 10 x 10 | 20 | 1.07e19 | 9.75e8 | 70 |
| csplib-block-10-30-1 | 10 x 10 | 30 | 2.82e18 | 2.37e8 | 60 |
| csplib-block-10-40-2 | 10 x 10 | 40 | 6.05e17 | 4.21e7 | 50 |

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

| instanca | fillimi | algoritmi | statusi | lëvizje | optimumi | të zgjeruara | të gjeneruara | b* | koha (s) |
|---|---|---|---|---|---|---|---|---|---|
| example-4 | - | A* h0 | solved | 3 | 3 | 54 | 486 | 7.50 | 0.001 |
| example-4 | - | A* h1 | solved | 4 | 3 | 11 | 99 | 2.84 | 0.000 |
| example-4 | - | A* h2 | solved | 4 | 3 | 14 | 126 | 3.04 | 0.001 |
| example-4 | - | A* h3 | solved | 4 | 3 | 11 | 99 | 2.84 | 0.000 |
| example-4 | - | A* h4 | solved | 3 | 3 | 17 | 153 | 4.98 | 0.001 |
| example-4 | - | greedy h1 | solved | 4 | 3 | 14 | 126 | 3.04 | 0.000 |
| csplib-block-10-20-1 | 1 | A* h1 | solved | 7 | 6 | 8 | 560 | 2.27 | 0.004 |
| csplib-block-10-20-1 | 1 | A* h2 | solved | 7 | 6 | 7 | 490 | 2.23 | 0.003 |
| csplib-block-10-20-1 | 1 | A* h3 | solved | 7 | 6 | 8 | 560 | 2.27 | 0.004 |
| csplib-block-10-20-1 | 1 | A* h4 | solved | 6 | 6 | 2,873 | 201,110 | 7.47 | 1.132 |
| csplib-block-10-20-1 | 1 | greedy h1 | solved | 7 | 6 | 8 | 560 | 2.27 | 0.004 |
| csplib-block-10-20-1 | 2 | A* h1 | solved | 5 | 5 | 5 | 350 | 2.98 | 0.002 |
| csplib-block-10-20-1 | 2 | A* h2 | solved | 5 | 5 | 5 | 350 | 2.98 | 0.002 |
| csplib-block-10-20-1 | 2 | A* h3 | solved | 5 | 5 | 5 | 350 | 2.98 | 0.002 |
| csplib-block-10-20-1 | 2 | A* h4 | solved | 5 | 5 | 34 | 2,380 | 4.50 | 0.015 |
| csplib-block-10-20-1 | 2 | greedy h1 | solved | 5 | 5 | 5 | 350 | 2.98 | 0.002 |
| csplib-block-10-20-1 | 3 | A* h1 | solved | 6 | 5 | 130 | 9,100 | 4.38 | 0.057 |
| csplib-block-10-20-1 | 3 | A* h2 | solved | 6 | 5 | 52 | 3,640 | 3.72 | 0.023 |
| csplib-block-10-20-1 | 3 | A* h3 | solved | 5 | 5 | 460 | 32,200 | 7.76 | 0.200 |
| csplib-block-10-20-1 | 3 | A* h4 | solved | 5 | 5 | 206 | 14,420 | 6.57 | 0.084 |
| csplib-block-10-20-1 | 3 | greedy h1 | solved | 9 | 5 | 14 | 980 | 1.99 | 0.007 |
| csplib-block-10-30-1 | 1 | A* h1 | solved | 7 | 6 | 13 | 780 | 2.40 | 0.005 |
| csplib-block-10-30-1 | 1 | A* h2 | solved | 8 | 6 | 45 | 2,700 | 2.52 | 0.017 |
| csplib-block-10-30-1 | 1 | A* h3 | solved | 7 | 6 | 13 | 780 | 2.40 | 0.005 |
| csplib-block-10-30-1 | 1 | A* h4 | solved | 6 | 6 | 2,318 | 139,080 | 7.02 | 0.716 |
| csplib-block-10-30-1 | 1 | greedy h1 | solved | 18 | 6 | 70 | 4,200 | 1.49 | 0.028 |
| csplib-block-10-30-1 | 2 | A* h1 | solved | 8 | 7 | 166 | 9,960 | 3.00 | 0.067 |
| csplib-block-10-30-1 | 2 | A* h2 | solved | 8 | 7 | 258 | 15,480 | 3.19 | 0.092 |
| csplib-block-10-30-1 | 2 | A* h3 | solved | 7 | 7 | 7 | 420 | 2.17 | 0.003 |
| csplib-block-10-30-1 | 2 | A* h4 | solved | 7 | 7 | 21,097 | 1,265,820 | 7.29 | 5.546 |
| csplib-block-10-30-1 | 2 | greedy h1 | solved | 15 | 7 | 45 | 2,700 | 1.58 | 0.017 |
| csplib-block-10-30-1 | 3 | A* h1 | solved | 5 | 5 | 6 | 360 | 2.99 | 0.003 |
| csplib-block-10-30-1 | 3 | A* h2 | solved | 7 | 5 | 12 | 720 | 2.37 | 0.005 |
| csplib-block-10-30-1 | 3 | A* h3 | solved | 5 | 5 | 6 | 360 | 2.99 | 0.002 |
| csplib-block-10-30-1 | 3 | A* h4 | solved | 5 | 5 | 142 | 8,520 | 5.89 | 0.051 |
| csplib-block-10-30-1 | 3 | greedy h1 | solved | 5 | 5 | 6 | 360 | 2.99 | 0.003 |
| csplib-block-10-40-2 | 1 | A* h1 | solved | 9 | 8 | 2,081 | 104,050 | 3.48 | 0.574 |
| csplib-block-10-40-2 | 1 | A* h2 | solved | 8 | 8 | 2,040 | 102,000 | 4.08 | 0.615 |
| csplib-block-10-40-2 | 1 | A* h3 | solved | 9 | 8 | 3,723 | 186,150 | 3.72 | 1.119 |
| csplib-block-10-40-2 | 1 | A* h4 | solved | 8 | 8 | 94,443 | 4,722,150 | 6.69 | 15.0 |
| csplib-block-10-40-2 | 1 | greedy h1 | solved | 11 | 8 | 247 | 12,350 | 2.23 | 0.073 |
| csplib-block-10-40-2 | 2 | A* h1 | solved | 8 | 7 | 85 | 4,250 | 2.68 | 0.026 |
| csplib-block-10-40-2 | 2 | A* h2 | solved | 9 | 7 | 322 | 16,100 | 2.79 | 0.092 |
| csplib-block-10-40-2 | 2 | A* h3 | solved | 8 | 7 | 71 | 3,550 | 2.62 | 0.021 |
| csplib-block-10-40-2 | 2 | A* h4 | solved | 7 | 7 | 5,874 | 293,700 | 5.88 | 1.289 |
| csplib-block-10-40-2 | 2 | greedy h1 | solved | 17 | 7 | 43 | 2,150 | 1.47 | 0.013 |
| csplib-block-10-40-2 | 3 | A* h1 | solved | 9 | 8 | 3,389 | 169,450 | 3.68 | 0.944 |
| csplib-block-10-40-2 | 3 | A* h2 | solved | 9 | 8 | 2,373 | 118,650 | 3.53 | 0.655 |
| csplib-block-10-40-2 | 3 | A* h3 | solved | 9 | 8 | 4,427 | 221,350 | 3.79 | 1.149 |
| csplib-block-10-40-2 | 3 | A* h4 | solved | 8 | 8 | 97,799 | 4,889,950 | 6.72 | 16.3 |
| csplib-block-10-40-2 | 3 | greedy h1 | solved | 15 | 8 | 441 | 22,050 | 1.85 | 0.137 |

## 4. Përmbledhje për 9 ekzekutimet në tabelat 10 x 10

| algoritmi | të zgjidhura | me kosto optimale | lëvizje gjithsej | mbi optimumin | të zgjeruara gjithsej | koha gjithsej (s) |
|---|---|---|---|---|---|---|
| A* h1 | 9/9 | 2/9 | 64 | 7 | 5,883 | 1.682 |
| A* h2 | 9/9 | 2/9 | 67 | 10 | 5,114 | 1.503 |
| A* h3 | 9/9 | 4/9 | 62 | 5 | 8,720 | 2.506 |
| A* h4 | 9/9 | 9/9 | 57 | 0 | 224,786 | 40.1 |
| greedy h1 | 9/9 | 2/9 | 102 | 45 | 879 | 0.284 |
