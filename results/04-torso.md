# Rezultatet - Problemi 4: Torso Decompositions me kërkim lokal

Gjeneruar me `python -m informed_search bench` më 2026-11-30 (Python 3.13.18, Linux x86_64).
Buxheti i çdo metode është një numër i fiksuar vlerësimesh, me seed-e fikse, prandaj hipervëllimet janë deterministike; kohët varen nga kompjuteri. Rezultati zyrtar i ESA është -hipervëllimi.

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
| easy | hill climbing | 1 | 1,814,518 | 1,814,518 | 1,814,523 | +5 | 2,000 | 1,989 | 8.176 |
| easy | hill climbing | 2 | 1,814,518 | 1,814,518 | 1,814,520 | +2 | 2,000 | 1,969 | 9.386 |
| easy | hill climbing | 3 | 1,814,518 | 1,814,518 | 1,814,523 | +5 | 2,000 | 1,979 | 8.734 |
| easy | simulated annealing | 1 | 1,814,518 | 1,814,518 | 1,814,523 | +5 | 2,000 | 1,967 | 7.731 |
| easy | simulated annealing | 2 | 1,814,518 | 1,814,518 | 1,814,519 | +1 | 2,000 | 1,953 | 7.669 |
| easy | simulated annealing | 3 | 1,814,518 | 1,814,518 | 1,814,523 | +5 | 2,000 | 1,959 | 7.691 |
| easy | tabu search | 1 | 1,814,518 | 1,814,518 | 1,814,527 | +9 | 2,000 | 200 | 7.759 |
| easy | tabu search | 2 | 1,814,518 | 1,814,518 | 1,814,526 | +8 | 2,000 | 200 | 7.986 |
| easy | tabu search | 3 | 1,814,518 | 1,814,518 | 1,814,525 | +7 | 2,000 | 200 | 8.313 |
| easy | genetic algorithm | 1 | 1,814,518 | 1,814,518 | 1,814,520 | +2 | 2,000 | 222 | 9.450 |
| easy | genetic algorithm | 2 | 1,814,518 | 1,814,518 | 1,814,520 | +2 | 2,000 | 222 | 9.325 |
| easy | genetic algorithm | 3 | 1,814,518 | 1,814,518 | 1,814,520 | +2 | 2,000 | 222 | 9.219 |
| medium | hill climbing | 1 | 1,597,238 | 1,597,238 | 1,597,238 | +0 | 400 | 397 | 13.8 |
| medium | hill climbing | 2 | 1,597,238 | 1,597,238 | 1,597,238 | +0 | 400 | 397 | 14.0 |
| medium | simulated annealing | 1 | 1,597,238 | 1,597,238 | 1,597,238 | +0 | 400 | 377 | 13.5 |
| medium | simulated annealing | 2 | 1,597,238 | 1,597,238 | 1,597,238 | +0 | 400 | 377 | 13.5 |
| medium | tabu search | 1 | 1,597,238 | 1,597,238 | 1,597,238 | +0 | 400 | 40 | 13.9 |
| medium | tabu search | 2 | 1,597,238 | 1,597,238 | 1,597,238 | +0 | 400 | 40 | 13.7 |
| medium | genetic algorithm | 1 | 1,597,238 | 1,615,366 | 1,615,366 | +18,128 | 400 | 44 | 16.5 |
| medium | genetic algorithm | 2 | 1,597,238 | 1,608,540 | 1,608,540 | +11,302 | 400 | 44 | 17.1 |
| hard | hill climbing | 1 | 4,793,046 | 4,793,046 | 4,793,046 | +0 | 100 | 99 | 13.9 |
| hard | simulated annealing | 1 | 4,793,046 | 4,793,046 | 4,793,046 | +0 | 100 | 79 | 13.6 |
| hard | tabu search | 1 | 4,793,046 | 4,793,046 | 4,793,046 | +0 | 100 | 10 | 14.4 |
| hard | genetic algorithm | 1 | 4,793,046 | 4,793,046 | 4,793,046 | +0 | 100 | 10 | 28.1 |

## 5. Dorëzimi më i mirë për çdo graf (rezultati zyrtar = -HV)

Gjatë kërkimit 20 pikat zgjidhen me metodën lakmuese; për dorëzimin final zgjidhen me programim dinamik (zgjedhja e saktë e 20 pikave nga e njëjta renditje).

| grafi | renditja nga | 20 pika lakmuese | vektorë | 20 pika të sakta (dorëzimi) | pikat e para (gjerësia, t) |
|---|---|---|---|---|---|
| easy | tabu search | -1,814,527 | 20 | -1,814,527 | (0,1356) (1,1355) (2,1354) (3,1353) ... |
| medium | genetic algorithm | -1,615,366 | 20 | -1,615,495 | (12,1386) (25,1373) (38,1360) (51,1347) ... |
| hard | min-degree (asnjë metodë s'e përmirësoi) | -4,793,046 | 20 | -4,793,652 | (24,2401) (49,2376) (74,2351) (99,2326) ... |
