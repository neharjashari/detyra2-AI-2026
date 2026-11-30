# Rezultatet - Problemi 4: Torso Decompositions me kërkim lokal

Gjeneruar me `python -m informed_search bench` më 2026-11-30 (Python 3.13.18, Linux x86_64).
Buxheti i çdo metode është një numër i fiksuar vlerësimesh, me seed-e fikse, prandaj hipervëllimet janë deterministike; kohët varen nga kompjuteri. Pikët zyrtare të ESA janë -hipervëllimi.

## 1. Instancat

| grafi | emri te ESA | kulme n | brinjë | shkalla max | renditje n! | vektorë vendimi |
|---|---|---|---|---|---|---|
| example | - | 10 | 9 | 3 | 10! ≈ 10^7 | 10! x 10 ≈ 10^8 |
| easy | small-graph | 1357 | 2,280 | 7 | 1357! ≈ 10^3664 | 1357! x 1357 ≈ 10^3667 |
| medium | medium-graph | 1399 | 13,799 | 92 | 1399! ≈ 10^3795 | 1399! x 1399 ≈ 10^3799 |
| hard | large-graph | 2426 | 253,895 | 538 | 2426! ≈ 10^7160 | 2426! x 2426 ≈ 10^7164 |

## 2. Zgjidhja fillestare: renditje e rastit kundrejt min-degree

| grafi | renditja | gjerësia e tërë renditjes | mbi kufirin 500 | pika | hipervëllimi (20 pika) |
|---|---|---|---|---|---|
| example | e rastit (seed 1) | 2 | jo | 3 | 84 |
| example | min-degree | 1 | jo | 2 | 91 |
| easy | e rastit (seed 1) | 116 | jo | 117 | 1,693,888 |
| easy | min-degree | 20 | jo | 21 | 1,814,518 |
| medium | e rastit (seed 1) | 915 | po | 1 | 1,256,302 |
| medium | min-degree | 285 | jo | 286 | 1,597,238 |
| hard | e rastit (seed 1) | 1353 | po | 1 | 4,670,050 |
| hard | min-degree | 499 | jo | 500 | 4,793,046 |

## 3. Fqinjët e zgjidhjes min-degree (200 lëvizje të rastit, seed 1)

| grafi | më të mirë | të barabartë | më të këqij | përkeqësimi mesatar | përkeqësimi max |
|---|---|---|---|---|---|
| easy | 1 | 199 | 0 | 0 | 0 |
| medium | 0 | 199 | 1 | 1,127 | 1,127 |
| hard | 0 | 200 | 0 | 0 | 0 |

## 4. Metaheuristikat, të gjitha nga zgjidhja min-degree

| grafi | metoda | seed | fillimi (min-degree) | pas popullatës fillestare | më i miri | fitimi | vlerësime | pranuar / gjenerata | koha (s) |
|---|---|---|---|---|---|---|---|---|---|
| easy | hill climbing | 1 | 1,814,518 | 1,814,518 | 1,814,524 | +6 | 2,000 | 1,988 | 9.199 |
| easy | hill climbing | 2 | 1,814,518 | 1,814,518 | 1,814,520 | +2 | 2,000 | 1,969 | 8.545 |
| easy | hill climbing | 3 | 1,814,518 | 1,814,518 | 1,814,523 | +5 | 2,000 | 1,979 | 8.810 |
| easy | simulated annealing | 1 | 1,814,518 | 1,814,518 | 1,814,524 | +6 | 2,000 | 1,966 | 8.489 |
| easy | simulated annealing | 2 | 1,814,518 | 1,814,518 | 1,814,520 | +2 | 2,000 | 1,953 | 8.882 |
| easy | simulated annealing | 3 | 1,814,518 | 1,814,518 | 1,814,523 | +5 | 2,000 | 1,959 | 8.954 |
| easy | tabu search | 1 | 1,814,518 | 1,814,518 | 1,814,527 | +9 | 1,991 | 199 | 8.286 |
| easy | tabu search | 2 | 1,814,518 | 1,814,518 | 1,814,526 | +8 | 1,991 | 199 | 9.226 |
| easy | tabu search | 3 | 1,814,518 | 1,814,518 | 1,814,525 | +7 | 1,991 | 199 | 8.126 |
| easy | genetic algorithm | 1 | 1,814,518 | 1,814,518 | 1,814,520 | +2 | 1,999 | 221 | 9.451 |
| easy | genetic algorithm | 2 | 1,814,518 | 1,814,518 | 1,814,520 | +2 | 1,999 | 221 | 9.969 |
| easy | genetic algorithm | 3 | 1,814,518 | 1,814,518 | 1,814,520 | +2 | 1,999 | 221 | 9.629 |
| medium | hill climbing | 1 | 1,597,238 | 1,597,238 | 1,597,238 | +0 | 400 | 397 | 15.2 |
| medium | hill climbing | 2 | 1,597,238 | 1,597,238 | 1,597,238 | +0 | 400 | 397 | 16.0 |
| medium | simulated annealing | 1 | 1,597,238 | 1,597,238 | 1,597,238 | +0 | 400 | 377 | 15.5 |
| medium | simulated annealing | 2 | 1,597,238 | 1,597,238 | 1,597,238 | +0 | 400 | 377 | 15.0 |
| medium | tabu search | 1 | 1,597,238 | 1,597,238 | 1,597,238 | +0 | 391 | 39 | 15.1 |
| medium | tabu search | 2 | 1,597,238 | 1,597,238 | 1,597,238 | +0 | 391 | 39 | 14.4 |
| medium | genetic algorithm | 1 | 1,597,238 | 1,615,366 | 1,615,366 | +18,128 | 397 | 43 | 16.9 |
| medium | genetic algorithm | 2 | 1,597,238 | 1,608,540 | 1,608,540 | +11,302 | 397 | 43 | 16.1 |
| hard | hill climbing | 1 | 4,793,046 | 4,793,046 | 4,793,046 | +0 | 100 | 99 | 14.5 |
| hard | simulated annealing | 1 | 4,793,046 | 4,793,046 | 4,793,046 | +0 | 100 | 79 | 14.4 |
| hard | tabu search | 1 | 4,793,046 | 4,793,046 | 4,793,046 | +0 | 91 | 9 | 13.5 |
| hard | genetic algorithm | 1 | 4,793,046 | 4,793,046 | 4,793,046 | +0 | 100 | 10 | 20.4 |

## 5. Dorëzimi më i mirë për çdo graf (pikët zyrtare)

| grafi | metoda | vektorë | pikët zyrtare | pikat e para (gjerësia, t) |
|---|---|---|---|---|
| easy | tabu search | 20 | -1,814,527 | (1,1355) (2,1354) (3,1353) (4,1352) ... |
| medium | genetic algorithm | 20 | -1,615,366 | (15,1383) (31,1367) (47,1351) (63,1335) ... |
| hard | hill climbing | 20 | -4,793,046 | (31,2394) (63,2362) (95,2330) (127,2298) ... |
