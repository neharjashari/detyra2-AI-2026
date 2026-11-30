# Rezultatet - Problemi 3: Killer Sudoku si CSP

Gjeneruar me `python -m informed_search bench` më 2026-11-30 (Python 3.13.18, Linux x86_64).
Numri i nyjeve (vlera të provuara) është deterministik; kohët varen nga kompjuteri. Kufiri: 2,000,000 nyje për ekzekutim.

## 1. Të gjitha enigmat me tri variantet e backtracking

| enigma | kafaze | kafazi më i madh | algoritmi | statusi | nyje | kthime mbrapa | zgjidhje e vlefshme | koha (s) |
|---|---|---|---|---|---|---|---|---|
| easy-1 | 48 | 3 | backtracking | solved | 4,590 | 465 | po | 0.006 |
| easy-1 | 48 | 3 | BT + forward checking | solved | 165 | 84 | po | 0.001 |
| easy-1 | 48 | 3 | BT + forward checking + MRV | solved | 81 | 0 | po | 0.001 |
| easy-2 | 44 | 3 | backtracking | solved | 126,612 | 14,023 | po | 0.148 |
| easy-2 | 44 | 3 | BT + forward checking | solved | 459 | 378 | po | 0.003 |
| easy-2 | 44 | 3 | BT + forward checking + MRV | solved | 115 | 34 | po | 0.001 |
| medium-1 | 35 | 4 | backtracking | solved | 1,245,312 | 138,323 | po | 1.411 |
| medium-1 | 35 | 4 | BT + forward checking | solved | 18,418 | 18,337 | po | 0.113 |
| medium-1 | 35 | 4 | BT + forward checking + MRV | solved | 4,177 | 4,096 | po | 0.039 |
| medium-2 | 32 | 4 | backtracking | limit | 2,000,001 | 222,205 | - | 2.239 |
| medium-2 | 32 | 4 | BT + forward checking | solved | 67,978 | 67,897 | po | 0.424 |
| medium-2 | 32 | 4 | BT + forward checking + MRV | solved | 11,393 | 11,312 | po | 0.118 |
| hard-1 | 30 | 4 | backtracking | limit | 2,000,001 | 222,212 | - | 2.536 |
| hard-1 | 30 | 4 | BT + forward checking | solved | 142,280 | 142,199 | po | 1.040 |
| hard-1 | 30 | 4 | BT + forward checking + MRV | solved | 5,526 | 5,445 | po | 0.059 |
| hard-2 | 30 | 4 | backtracking | solved | 1,304,586 | 144,909 | po | 1.524 |
| hard-2 | 30 | 4 | BT + forward checking | solved | 5,845 | 5,764 | po | 0.037 |
| hard-2 | 30 | 4 | BT + forward checking + MRV | solved | 81,926 | 81,845 | po | 0.781 |
| expert-1 | 28 | 5 | backtracking | limit | 2,000,001 | 222,198 | - | 2.374 |
| expert-1 | 28 | 5 | BT + forward checking | solved | 40,795 | 40,714 | po | 0.260 |
| expert-1 | 28 | 5 | BT + forward checking + MRV | solved | 60,057 | 59,976 | po | 0.696 |
| expert-2 | 30 | 5 | backtracking | limit | 2,000,001 | 222,217 | - | 2.141 |
| expert-2 | 30 | 5 | BT + forward checking | solved | 7,053 | 6,972 | po | 0.041 |
| expert-2 | 30 | 5 | BT + forward checking + MRV | solved | 1,353 | 1,272 | po | 0.013 |

## 2. Përmbledhje

| algoritmi | të zgjidhura | nyje (të zgjidhurat) | nyje max | koha gjithsej (s) |
|---|---|---|---|---|
| backtracking | 4/8 | 2,681,100 | 1,304,586 | 12.4 |
| BT + forward checking | 8/8 | 282,993 | 142,280 | 1.919 |
| BT + forward checking + MRV | 8/8 | 164,628 | 81,926 | 1.707 |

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
