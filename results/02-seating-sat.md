# Rezultatet - Problemi 2: Uljet në dasmë si SAT

Gjeneruar me `python -m informed_search bench` më 2026-11-30 (Python 3.13.18, Linux x86_64).
Instancat gjenerohen me seed 1; çdo zgjidhës ekzekutohet me seed-et 1, 2, 3. Numri i përmbysjeve (flips) është deterministik; kohët varen nga kompjuteri.

Instanca e plotë është në [`seating-instance.txt`](seating-instance.txt) dhe formula në [`seating.cnf`](seating.cnf) (DIMACS).

## 1. Madhësia e formulës për instancën e plotë (100 mysafirë, 10 x 10)

| lloji i klauzolës | klauzola |
|---|---|
| 1. çdo mysafir ka tavolinë | 100 |
| 2. jo dy tavolina | 4,500 |
| 3. çiftet e ndaluara veç | 1,500 |
| 4. grupet bashkë | 700 |
| 5. kapaciteti i tavolinës | 20,690 |
| 6. gjinia | 12,620 |
| gjithsej | 40,110 |

Variabla: 1,000 x(g, t) + 15,780 variabla numëruese = 16,780. Hapësira: 10^100 ulje të mundshme (çdo mysafir në çdo tavolinë), 2^16780 vlerësime të variablave.

## 2. GSAT dhe WalkSAT në instanca me madhësi të ndryshme

GSAT: min(5 x variablat, 20 000) përmbysje për përpjekje, deri në 20 përpjekje (vetëm 1 përpjekje për instancën e plotë, ku një përmbysje e GSAT kushton rreth 0.8 ms). WalkSAT: një përpjekje, zhurma p = 0.2, deri në 5 000 000 përmbysje.

| instanca | variabla | klauzola | zgjidhësi | seed | statusi | përmbysje | përpjekje | min. të pakënaqura | hapa anash (GSAT) | ulje e vlefshme | koha (s) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| tiny (6 mysafirë, 2 x 3) | 60 | 128 | GSAT | 1 | solved | 523 | 2 | 0 | 484 | po | 0.003 |
| tiny (6 mysafirë, 2 x 3) | 60 | 128 | GSAT | 2 | solved | 1,561 | 6 | 0 | 1,456 | po | 0.008 |
| tiny (6 mysafirë, 2 x 3) | 60 | 128 | GSAT | 3 | solved | 65 | 1 | 0 | 49 | po | 0.000 |
| tiny (6 mysafirë, 2 x 3) | 60 | 128 | WALKSAT | 1 | solved | 98 | 1 | 0 | - | po | 0.000 |
| tiny (6 mysafirë, 2 x 3) | 60 | 128 | WALKSAT | 2 | solved | 547 | 1 | 0 | - | po | 0.002 |
| tiny (6 mysafirë, 2 x 3) | 60 | 128 | WALKSAT | 3 | solved | 54 | 1 | 0 | - | po | 0.000 |
| small (12 mysafirë, 3 x 4) | 258 | 567 | GSAT | 1 | solved | 21,681 | 17 | 0 | 20,395 | po | 0.339 |
| small (12 mysafirë, 3 x 4) | 258 | 567 | GSAT | 2 | solved | 4,974 | 4 | 0 | 4,668 | po | 0.074 |
| small (12 mysafirë, 3 x 4) | 258 | 567 | GSAT | 3 | solved | 1,840 | 2 | 0 | 1,683 | po | 0.045 |
| small (12 mysafirë, 3 x 4) | 258 | 567 | WALKSAT | 1 | solved | 2,122 | 1 | 0 | - | po | 0.010 |
| small (12 mysafirë, 3 x 4) | 258 | 567 | WALKSAT | 2 | solved | 353 | 1 | 0 | - | po | 0.002 |
| small (12 mysafirë, 3 x 4) | 258 | 567 | WALKSAT | 3 | solved | 836 | 1 | 0 | - | po | 0.004 |
| medium (20 mysafirë, 4 x 5) | 748 | 1,692 | GSAT | 1 | limit | 74,800 | 20 | 3 | 70,652 | - | 2.904 |
| medium (20 mysafirë, 4 x 5) | 748 | 1,692 | GSAT | 2 | limit | 74,800 | 20 | 4 | 70,612 | - | 2.652 |
| medium (20 mysafirë, 4 x 5) | 748 | 1,692 | GSAT | 3 | limit | 74,800 | 20 | 2 | 70,613 | - | 2.698 |
| medium (20 mysafirë, 4 x 5) | 748 | 1,692 | WALKSAT | 1 | solved | 5,527 | 1 | 0 | - | po | 0.023 |
| medium (20 mysafirë, 4 x 5) | 748 | 1,692 | WALKSAT | 2 | solved | 7,968 | 1 | 0 | - | po | 0.035 |
| medium (20 mysafirë, 4 x 5) | 748 | 1,692 | WALKSAT | 3 | solved | 1,947 | 1 | 0 | - | po | 0.009 |
| full (100 mysafirë, 10 x 10) | 16,780 | 40,110 | GSAT | 1 | limit | 20,000 | 1 | 517 | 16,008 | - | 16.5 |
| full (100 mysafirë, 10 x 10) | 16,780 | 40,110 | GSAT | 2 | limit | 20,000 | 1 | 500 | 15,983 | - | 16.1 |
| full (100 mysafirë, 10 x 10) | 16,780 | 40,110 | GSAT | 3 | limit | 20,000 | 1 | 510 | 16,010 | - | 15.7 |
| full (100 mysafirë, 10 x 10) | 16,780 | 40,110 | WALKSAT | 1 | solved | 1,315,343 | 1 | 0 | - | po | 5.856 |
| full (100 mysafirë, 10 x 10) | 16,780 | 40,110 | WALKSAT | 2 | solved | 1,120,660 | 1 | 0 | - | po | 4.539 |
| full (100 mysafirë, 10 x 10) | 16,780 | 40,110 | WALKSAT | 3 | solved | 1,492,628 | 1 | 0 | - | po | 6.042 |

## 3. WalkSAT në instancën e plotë: zgjedhja e zhurmës p

| p | seed | statusi | përmbysje | min. të pakënaqura | koha (s) |
|---|---|---|---|---|---|
| 0.1 | 1 | solved | 1,304,193 | 0 | 5.448 |
| 0.1 | 2 | solved | 2,645,933 | 0 | 10.9 |
| 0.1 | 3 | solved | 2,781,140 | 0 | 11.3 |
| 0.2 | 1 | solved | 1,315,343 | 0 | 5.823 |
| 0.2 | 2 | solved | 1,120,660 | 0 | 4.660 |
| 0.2 | 3 | solved | 1,492,628 | 0 | 6.452 |
| 0.3 | 1 | solved | 1,218,248 | 0 | 5.363 |
| 0.3 | 2 | solved | 1,058,209 | 0 | 4.652 |
| 0.3 | 3 | solved | 682,849 | 0 | 2.908 |
| 0.5 | 1 | limit | 3,000,000 | 4 | 13.4 |
| 0.5 | 2 | limit | 3,000,000 | 5 | 14.8 |
| 0.5 | 3 | limit | 3,000,000 | 2 | 13.8 |

## 4. Uljet e gjetura nga WalkSAT (p = 0.2, seed 1)

```text
Tavolina  1 [6m 4f]: M20(f) M26(m) M31(m) M32(f) M38(m) M40(f) M51(m) M58(m) M70(m) M88(f)
Tavolina  2 [5m 5f]: M15(m) M42(m) M44(f) M48(f) M57(m) M71(m) M72(f) M82(f) M89(m) M91(f)
Tavolina  3 [5m 5f]: M8(m) M18(f) M23(m) M24(m) M28(f) M41(f) M46(f) M61(m) M64(m) M68(f)
Tavolina  4 [5m 5f]: M5(m) M7(f) M13(f) M17(f) M39(f) M49(f) M52(m) M54(m) M78(m) M96(m)
Tavolina  5 [5m 5f]: M10(f) M27(f) M34(f) M36(m) M43(m) M63(f) M66(m) M74(m) M76(f) M87(m)
Tavolina  6 [5m 5f]: M2(m) M14(f) M16(m) M21(f) M29(f) M69(m) M85(m) M90(f) M95(m) M99(f)
Tavolina  7 [4m 6f]: M9(f) M33(f) M53(m) M55(f) M59(f) M77(f) M84(m) M86(m) M92(m) M98(f)
Tavolina  8 [5m 5f]: M11(f) M12(f) M22(m) M25(m) M47(f) M65(m) M80(f) M83(f) M94(m) M100(m)
Tavolina  9 [4m 6f]: M1(m) M3(m) M19(m) M30(f) M35(f) M60(f) M62(f) M67(f) M75(m) M79(f)
Tavolina 10 [6m 4f]: M4(f) M6(f) M37(m) M45(m) M50(m) M56(m) M73(f) M81(f) M93(m) M97(m)
```

Kontrolli me rregullat origjinale: në rregull.
