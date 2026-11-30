# Rezultatet - Problemi 3: Killer Sudoku si CSP

Gjeneruar me `python -m informed_search bench` më 2026-11-30 (Python 3.13.18, Linux x86_64).
Numri i nyjeve (vlera të provuara) është deterministik; kohët varen nga kompjuteri. Kufiri: 2,000,000 nyje për ekzekutim.

## 1. Të gjitha enigmat me tri variantet e backtracking

| enigma | kafaze | kafazi më i madh | algoritmi | statusi | nyje | kthime mbrapa | zgjidhje e vlefshme | koha (s) |
|---|---|---|---|---|---|---|---|---|
| easy-1 | 48 | 3 | backtracking | solved | 4,590 | 465 | po | 0.006 |
| easy-1 | 48 | 3 | BT + forward checking | solved | 165 | 84 | po | 0.001 |
| easy-1 | 48 | 3 | BT + forward checking + MRV | solved | 81 | 0 | po | 0.001 |
| easy-2 | 44 | 3 | backtracking | solved | 126,612 | 14,023 | po | 0.155 |
| easy-2 | 44 | 3 | BT + forward checking | solved | 459 | 378 | po | 0.003 |
| easy-2 | 44 | 3 | BT + forward checking + MRV | solved | 115 | 34 | po | 0.002 |
| medium-1 | 35 | 4 | backtracking | solved | 1,245,312 | 138,323 | po | 1.400 |
| medium-1 | 35 | 4 | BT + forward checking | solved | 18,418 | 18,337 | po | 0.100 |
| medium-1 | 35 | 4 | BT + forward checking + MRV | solved | 4,177 | 4,096 | po | 0.037 |
| medium-2 | 32 | 4 | backtracking | limit | 2,000,001 | 222,205 | - | 2.123 |
| medium-2 | 32 | 4 | BT + forward checking | solved | 67,978 | 67,897 | po | 0.398 |
| medium-2 | 32 | 4 | BT + forward checking + MRV | solved | 11,393 | 11,312 | po | 0.108 |
| hard-1 | 30 | 4 | backtracking | limit | 2,000,001 | 222,212 | - | 2.257 |
| hard-1 | 30 | 4 | BT + forward checking | solved | 142,280 | 142,199 | po | 0.882 |
| hard-1 | 30 | 4 | BT + forward checking + MRV | solved | 5,526 | 5,445 | po | 0.053 |
| hard-2 | 30 | 4 | backtracking | solved | 1,304,586 | 144,909 | po | 1.480 |
| hard-2 | 30 | 4 | BT + forward checking | solved | 5,845 | 5,764 | po | 0.035 |
| hard-2 | 30 | 4 | BT + forward checking + MRV | solved | 81,926 | 81,845 | po | 0.751 |
| expert-1 | 28 | 5 | backtracking | limit | 2,000,001 | 222,198 | - | 2.131 |
| expert-1 | 28 | 5 | BT + forward checking | solved | 40,795 | 40,714 | po | 0.246 |
| expert-1 | 28 | 5 | BT + forward checking + MRV | solved | 60,057 | 59,976 | po | 0.626 |
| expert-2 | 30 | 5 | backtracking | limit | 2,000,001 | 222,217 | - | 2.121 |
| expert-2 | 30 | 5 | BT + forward checking | solved | 7,053 | 6,972 | po | 0.042 |
| expert-2 | 30 | 5 | BT + forward checking + MRV | solved | 1,353 | 1,272 | po | 0.017 |

## 2. Përmbledhje

| algoritmi | të zgjidhura | nyje (të zgjidhurat) | nyje max | koha gjithsej (s) |
|---|---|---|---|---|
| backtracking | 4/8 | 2,681,100 | 1,304,586 | 11.7 |
| BT + forward checking | 8/8 | 282,993 | 142,280 | 1.707 |
| BT + forward checking + MRV | 8/8 | 164,628 | 81,926 | 1.594 |

## 3. Shembull: enigma medium-1 dhe zgjidhja

```text
l l e | r r b | F F n
s e e | B B b | g n n
s E k | i i a | g q q
------+-------+------
G m k | k x a | g d D
v m z | z x H | c d d
v m m | z p c | c d j
------+-------+------
v C t | z p u | c h j
w w t | o y f | f h h
w I o | o y f | A A A
```

Shumat e kafazeve: A 18, B 9, C 8, D 7, E 1, F 11, G 3, H 9, I 4, a 13, b 8, c 26, d 12, e 22, f 13, g 10, h 12, i 13, j 9, k 14, l 9, m 24, n 19, o 9, p 8, q 11, r 7, s 11, t 8, u 2, v 18, w 13, x 8, y 17, z 19.

```text
6 3 9 | 2 5 1 | 7 4 8
4 5 8 | 6 3 7 | 1 9 2
7 1 2 | 9 4 8 | 3 6 5
------+-------+------
3 9 4 | 8 2 5 | 6 1 7
1 7 5 | 3 6 9 | 8 2 4
8 2 6 | 7 1 4 | 9 5 3
------+-------+------
9 8 1 | 4 7 2 | 5 3 6
2 6 7 | 5 9 3 | 4 8 1
5 4 3 | 1 8 6 | 2 7 9
```
