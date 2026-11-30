# Problemi 2: Uljet në dasmë si problem SAT (GSAT dhe WalkSAT)

> **Kërkesa:** Në një aheng janë ftuar 100 mysafirë, që duhet të ulen në 10 tavolina me nga 10
> karrige. Është dhënë lista e çifteve që nuk mund të ulen në të njëjtën tavolinë (p.sh. `(M1, M5)`),
> lista e mysafirëve që gjithsesi duhet të ulen në të njëjtën tavolinë, dhe në aspektin e gjinisë
> dallimi nuk mund të jetë më i madh se ±3. **Të definohet SAT formula për zgjidhjen e këtij problemi.**

Kodi: [`informed_search/seating.py`](../informed_search/seating.py) (instanca dhe formula),
[`informed_search/sat.py`](../informed_search/sat.py) (CNF, DIMACS, GSAT, WalkSAT) ·
Testet: [`tests/test_seating.py`](../tests/test_seating.py), [`tests/test_sat.py`](../tests/test_sat.py) ·
Rezultatet: [`results/02-seating-sat.md`](../results/02-seating-sat.md), instanca
[`results/seating-instance.txt`](../results/seating-instance.txt), formula
[`results/seating.cnf`](../results/seating.cnf)

---

## 0. Përmbledhje e shkurtër

Për çdo mysafir `g` dhe tavolinë `t` kemi një variabël logjike `x(g,t)`: "mysafiri `g` ulet në
tavolinën `t`". Çdo rregull i ahengut shkruhet si klauzola (disjunksione) mbi këto variabla; të
gjitha bashkë japin një formulë në **CNF**. Një vlerësim që e bën formulën të vërtetë është një ulje
e vlefshme. Formulën e zgjidhim me dy algoritme të kërkimit lokal nga kursi, **GSAT** dhe
**WalkSAT**, të implementuara pa zgjidhës të jashtëm.

Rregullin e gjinisë e interpretojmë **për çdo tavolinë**: në një tavolinë numri i burrave dhe i grave nuk
dallon më shumë se 3. (I lexuar për të gjithë ahengun, rregulli varet vetëm nga lista e të ftuarve
dhe jo nga uljet, prandaj nuk do të ishte kufizim i problemit.)

**Shembull i vogël** (instanca `tiny`): 6 mysafirë (M1 dhe M3 burra, të tjerët gra), 2 tavolina me
nga 3 karrige. Nuk ulen bashkë: `(M1,M3)`, `(M2,M3)`, `(M2,M4)`, `(M3,M5)`. Ulen bashkë: `M1 M2 M5`.

* Grupi `M1 M2 M5` e mbush një tavolinë, pra në tjetrën shkojnë `M3 M4 M6`.
* Kontrolli: M3 nuk është me M1, M2 apo M5; M2 nuk është me M4; çdo tavolinë ka 1 burrë dhe 2 gra.

Disa nga klauzolat e kësaj instance (`x(M1,1)` = M1 në tavolinën 1):

```text
x(M1,1) ∨ x(M1,2)              M1 ka një tavolinë
¬x(M1,1) ∨ ¬x(M1,2)            M1 nuk ka dy tavolina
¬x(M1,1) ∨ ¬x(M3,1)            M1 dhe M3 jo bashkë në tavolinën 1 (dhe njësoj për tavolinën 2)
¬x(M1,1) ∨ x(M2,1)             nëse M1 është në tavolinën 1, edhe M2 është aty
x(M1,1) ∨ ¬x(M2,1)             dhe anasjelltas
```

Formula e plotë e kësaj instance ka 60 variabla dhe 128 klauzola; WalkSAT e zgjidh me 98 përmbysje
(flips) të variablave dhe kthen pikërisht uljen e mësipërme.

## 1. Modelimi

* `G` mysafirë, `T` tavolina me `S` karrige; detyra: `G = 100`, `T = 10`, `S = 10`, dallimi `d = 3`.
* Kufizimet (të gjitha *hard constraints*):
  1. çdo mysafir ulet në një tavolinë;
  2. ... dhe vetëm në një;
  3. çiftet e ndaluara nuk janë në të njëjtën tavolinë;
  4. anëtarët e një grupi janë në të njëjtën tavolinë;
  5. një tavolinë ka më së shumti `S` mysafirë;
  6. në çdo tavolinë `|burra − gra| ≤ d`.

**Rregulli i gjinisë si numërim.** Meqë `G = T · S`, çdo tavolinë është plot (kushtet 1, 2 dhe 5 së
bashku e detyrojnë këtë). Me `b` burra dhe `S − b` gra: `|b − (S − b)| ≤ d` ⇔
`(S − d)/2 ≤ b ≤ (S + d)/2`. Për `S = 10`, `d = 3`: **`4 ≤ b ≤ 6`**, pra *më së shumti 6 burra dhe
më së shumti 6 gra* për tavolinë (`gender_limit()`). Kështu edhe ky rregull bëhet "më së shumti k".
(Me 10 karrige dallimi është gjithmonë çift, prandaj ±3 në praktikë do të thotë ±2.)

**Të dhënat.** Detyra nuk jep lista konkrete, prandaj instancën e gjenerojmë me seed fiks
(`generate()`): 50 burra dhe 50 gra, 150 çifte të ndaluara, 15 grupe me 2 deri në 4 anëtarë.
Gjeneratori fillimisht bën një ulje të fshehtë (5 burra dhe 5 gra për tavolinë), merr grupet nga
mysafirë të së njëjtës tavolinë të fshehtë dhe çiftet e ndaluara nga tavolina të ndryshme. Kështu
dimë që instanca ka zgjidhje, por zgjidhësi nuk e sheh uljen e fshehtë. Instanca ruhet si tekst
([`results/seating-instance.txt`](../results/seating-instance.txt)) dhe mund të lexohet me
`--instance`.

## 2. Reprezentimi

| Elementi | Përmbajtja |
|---|---|
| **Variablat** | `x(g,t)` për `g = M1..M100`, `t = 1..10`: 1 000 variabla; plus variablat ndihmëse të numëruesve (§4) |
| **Domeni** | `{true, false}` |
| **Kufizimet** | klauzolat C1 deri në C6 më poshtë |

Në DIMACS variablat janë numra: `x(g,t)` merr numrin `10·(g − 1) + t` (M1 në tavolinën 1 = 1,
M100 në tavolinën 10 = 1000); variablat e numëruesve vijnë pas tyre. Lista e plotë është si komente
`c x M1 1 = 1` në fillim të [`seating.cnf`](../results/seating.cnf).

## 3. Formula SAT

```
C1  (çdo mysafir ka tavolinë):      ∧_g  ( x(g,1) ∨ x(g,2) ∨ … ∨ x(g,T) )
C2  (jo dy tavolina):               ∧_g ∧_{t<u}  ( ¬x(g,t) ∨ ¬x(g,u) )
C3  (çiftet e ndaluara):            ∧_{(a,b) ∈ Ndaluar} ∧_t  ( ¬x(a,t) ∨ ¬x(b,t) )
C4  (grupet bashkë):                ∧_{grup} ∧_{a,b fqinjë në grup} ∧_t  ( ¬x(a,t) ∨ x(b,t) ) ∧ ( x(a,t) ∨ ¬x(b,t) )
C5  (kapaciteti):                   ∧_t  AtMost_S( x(M1,t), …, x(M100,t) )
C6  (gjinia):                       ∧_t  AtMost_6( x(g,t) : g burrë ) ∧ AtMost_6( x(g,t) : g grua )

F = C1 ∧ C2 ∧ C3 ∧ C4 ∧ C5 ∧ C6
```

Te C4 mjafton të lidhim anëtarët e njëpasnjëshëm të grupit (`M3 = M30`, `M30 = M35`): barazia është
kalimtare. `AtMost_k` është "më së shumti `k` nga këto variabla janë të vërteta", shih §4.

Numri i klauzolave për instancën e plotë (nga `bench`):

| Klauzolat | Numri |
|---|---|
| C1 çdo mysafir ka tavolinë | 100 |
| C2 jo dy tavolina (100 · 45) | 4 500 |
| C3 çiftet e ndaluara (150 · 10) | 1 500 |
| C4 grupet bashkë | 700 |
| C5 më së shumti 10 për tavolinë | 20 690 |
| C6 më së shumti 6 burra / 6 gra | 12 620 |
| **gjithsej** | **40 110** |

Variabla: 1 000 `x(g,t)` + 15 780 ndihmëse = **16 780**.

## 4. "Më së shumti k": numëruesi sekuencial

Mënyra e drejtpërdrejtë për "më së shumti 10 nga 100" është të ndalohet çdo grup prej 11 mysafirësh
(`¬x1 ∨ … ∨ ¬x11`), por kjo jep `C(100, 11) ≈ 1.4 · 10^14` klauzola për një tavolinë, pra rreth
`1.4 · 10^15` për 10 tavolina. Prandaj përdorim **numëruesin sekuencial** (Sinz, 2005), kodimin
korrekt më të thjeshtë me madhësi `O(n · k)`.

Ideja me fjalë: kalojmë nëpër listë një nga një dhe mbajmë një "numërues" me variabla ndihmëse
`s(i,j)`, që detyrohet të jetë e vërtetë kur ndër `x1..xi` të paktën `j` janë të vërteta. Klauzolat
thonë:

* nëse `xi` është e vërtetë, numëruesi është të paktën 1 (`¬xi ∨ s(i,1)`);
* numëruesi nuk zbret (`¬s(i−1,j) ∨ s(i,j)`);
* nëse `xi` është e vërtetë dhe para saj kishte `j − 1`, tani ka `j` (`¬xi ∨ ¬s(i−1,j−1) ∨ s(i,j)`);
* nëse para `xi` ishin tashmë `k`, `xi` nuk lejohet (`¬xi ∨ ¬s(i−1,k)`).

Shembull: **më së shumti 2 nga `x1, x2, x3, x4`** jep 6 variabla ndihmëse dhe 13 klauzola:

```text
¬x1 ∨ s11        ¬s12                                     (x1 ngre numëruesin në 1; s12 e pamundur)
¬x2 ∨ s21        ¬s11 ∨ s21      ¬x2 ∨ ¬s11 ∨ s22      ¬s12 ∨ s22      ¬x2 ∨ ¬s12
¬x3 ∨ s31        ¬s21 ∨ s31      ¬x3 ∨ ¬s21 ∨ s32      ¬s22 ∨ s32      ¬x3 ∨ ¬s22
¬x4 ∨ ¬s32                                                (x4 ndalohet nëse x1..x3 kanë 2)
```

Nëse `x1 = x2 = x3 = true`, atëherë `s11`, `s22` janë të detyruara dhe `¬x3 ∨ ¬s22` prishet: formula
nuk plotësohet, siç duhet. Testi `test_sequential_counter_allows_exactly_the_assignments_with_at_most_k_true`
e kontrollon me kontroll shterues (brute force) për disa `n` dhe `k`.

## 5. Funksioni objektiv

GSAT dhe WalkSAT kërkojnë në hapësirën e vlerësimeve të plota të variablave dhe minimizojnë

```
f(A) = numri i klauzolave të pakënaqura nga vlerësimi A
```

`f(A) = 0` atëherë dhe vetëm atëherë kur `A` plotëson formulën. Nga `A` lexojmë uljen
(`decode()`), dhe `violations()` e kontrollon atë drejtpërdrejt me rregullat origjinale, pa formulën,
si kontroll i pavarur i kodimit.

## 6. Landscape

* Ulje të mundshme pa asnjë rregull: `10^100` (çdo mysafir në çdo tavolinë).
* Vlerësime të variablave të formulës: `2^16 780`.
* Fqinjët e një vlerësimi: 16 780 (përmbyset vlera e një variable).
* Landscape-i ka **pllaja** të mëdha: shumë përmbysje nuk e ndryshojnë `f` (sidomos te variablat e
  numëruesve, ku një ndryshim i `x` duhet të "kalojë" nëpër një zinxhir variablash `s`). Kjo e
  pengon GSAT, që zgjedh gjithmonë hapin më të mirë lokal (§9).

## 7. Algoritmet

Të dy fillojnë nga një vlerësim i rastit dhe në çdo hap përmbysin (flip) vlerën e një variable.
`break(v)` = sa klauzola të kënaqura bëhen të pakënaqura nëse përmbysim `v`;
`make(v)` = sa klauzola të pakënaqura bëhen të kënaqura.

```text
GSAT(F, MAX-FLIPS, MAX-TRIES):                           # Selman, Levesque, Mitchell 1992
    për përpjekje = 1 .. MAX-TRIES:
        A ← vlerësim i rastit
        për hap = 1 .. MAX-FLIPS:
            nëse A plotëson F: kthe A
            v ← variabla me make(v) − break(v) më të madh (barazimet: e rastit)
            përmbys v                                        # edhe nëse f nuk përmirësohet
    kthe "nuk u gjet"

WALKSAT(F, p, MAX-FLIPS):                                # Selman, Kautz, Cohen 1994
    A ← vlerësim i rastit
    për hap = 1 .. MAX-FLIPS:
        nëse A plotëson F: kthe A
        C ← një klauzolë e pakënaqur e rastit
        nëse ndonjë v në C ka break(v) = 0: përmbys atë
        përndryshe me probabilitet p: përmbys një v të rastit nga C        # hap i rastit (noise)
                   përndryshe:         përmbys v në C me break(v) më të vogël
    kthe "nuk u gjet"
```

Dallimi kryesor: GSAT shikon **të gjitha** variablat dhe është plotësisht lakmues (greedy);
WalkSAT shikon vetëm variablat e një klauzole të pakënaqur dhe me hapat e rastit del nga pllajat dhe
minimumet lokale.

**Detaje implementimi** (`sat.py`): për çdo klauzolë mbahet numri i literaleve të vërteta, prandaj
një përmbysje prek vetëm klauzolat ku shfaqet variabla. GSAT mban edhe vlerat `make − break` për të
gjitha variablat dhe i përditëson pas çdo përmbysjeje; një test i krahason me vlerat e llogaritura
nga e para.

## 8. Kompleksiteti

* Ndërtimi i formulës: `O(G·T² + P·T + G·T·S)` klauzola (C2, C3 dhe numëruesit), lineare në madhësinë e saj.
* Një përmbysje e WalkSAT: `O(gjatësia e klauzolës · ndodhitë e variablës)`, rreth 250 000 përmbysje
  në sekondë në Python.
* Një përmbysje e GSAT: përditësimi është i vogël, por zgjedhja e variablës më të mirë kërkon
  `O(numri i variablave)`: rreth 0.8 ms për 16 780 variabla.
* Asnjëri nuk është i plotë: nëse nuk gjejnë zgjidhje, kjo nuk vërteton që formula është e
  paplotësueshme.

## 9. Rezultatet

Nga `python -m informed_search bench`; tabelat e plota janë në
[`results/02-seating-sat.md`](../results/02-seating-sat.md). Tri madhësi më të vogla të instancës
(me të njëjtin gjenerator) tregojnë si ndryshon sjellja me madhësinë.

Buxhetet: GSAT merr `min(5 · variablat, 20 000)` përmbysje për përpjekje dhe deri në 20 përpjekje
(në instancën e plotë vetëm 1 përpjekje me 20 000 përmbysje, sepse atje një përmbysje e GSAT kushton
rreth 0.8 ms); WalkSAT merr një përpjekje me deri në 5 000 000 përmbysje. Buxhetet nuk janë të
barabarta në numër hapash, por janë të ngjashme në kohë për instancat e vogla.

| Instanca | Variabla | Klauzola | GSAT (seed 1, 2, 3) | WalkSAT p = 0.2 (seed 1, 2, 3) |
|---|---|---|---|---|
| tiny: 6 mysafirë, 2 × 3 | 60 | 128 | zgjidhur me 523, 1 561, 65 përmbysje | zgjidhur me 98, 547, 54 |
| small: 12 mysafirë, 3 × 4 | 258 | 567 | zgjidhur me 21 681, 4 974, 1 840 | zgjidhur me 2 122, 353, 836 |
| medium: 20 mysafirë, 4 × 5 | 748 | 1 692 | jo: pas 20 × 3 740 = 74 800 përmbysjeve mbeten 3, 4, 2 klauzola | zgjidhur me 5 527, 7 968, 1 947 |
| **full: 100 mysafirë, 10 × 10** | 16 780 | 40 110 | jo: pas 20 000 përmbysjeve mbeten 517, 500, 510 klauzola | **zgjidhur me 1 315 343, 1 120 660, 1 492 628** (rreth 5 s) |

Zgjedhja e zhurmës `p` te WalkSAT (instanca e plotë, deri në 3 000 000 përmbysje, 3 seed-e):

| `p` | Të zgjidhura | Përmbysje (seed 1, 2, 3) |
|---|---|---|
| 0.1 | 3/3 | 1 304 193, 2 645 933, 2 781 140 |
| 0.2 | 3/3 | 1 315 343, 1 120 660, 1 492 628 |
| 0.3 | 3/3 | 1 218 248, 1 058 209, 682 849 |
| 0.5 | 0/3 | mbeten 4, 5, 2 klauzola |

Vërejtje:

* WalkSAT e zgjidh instancën e plotë në çdo ekzekutim, dhe `violations()` konfirmon që ulja e
  dekoduar respekton të gjitha rregullat origjinale. Ulja e plotë është në
  [`results/02-seating-sat.md`](../results/02-seating-sat.md#4-uljet-e-gjetura-nga-walksat-p--02-seed-1).
* Me këto buxhete GSAT i zgjidh vetëm instancat me deri në 12 mysafirë. Duke qenë plotësisht
  lakmues, ai ngec në pllajat e numëruesve: në instancën medium 70 652 nga 74 800 hapat e tij (94%)
  janë anash (`make − break = 0`), pra ecje pa drejtim nëpër pllajë. Edhe në instancat që i zgjidh,
  shumica e hapave janë anash. Në instancën e plotë është edhe rreth 200 herë më i ngadalshëm për
  përmbysje (0.8 ms kundrejt rreth 4 µs të WalkSAT).
* Zhurma ka rëndësi: me `p = 0.1` WalkSAT sillet më shumë si GSAT dhe ngadalësohet, me `p = 0.5`
  ecja e rastit e prish atë që ka ndërtuar. `p = 0.2 - 0.3` funksionon më mirë këtu; zgjodhëm
  `p = 0.2` si vlerë standarde.

## 10. Ekzekutimi

```bash
python -m informed_search seating                               # instanca e plotë, WalkSAT
python -m informed_search seating --solver both --size small    # GSAT dhe WalkSAT në 12 mysafirë
python -m informed_search seating --dimacs seating.cnf          # ruaj formulën në DIMACS
python -m informed_search seating --noise 0.3 --seed 2
python -m informed_search seating --instance results/seating-instance.txt
```

Formati i instancës: `tables 10 10`, `difference 3`, një rresht `guest M1 m` për çdo mysafir
(`m` mashkull, `f` femër), `apart M1 M5` për çdo çift të ndaluar dhe `together M3 M30 M35` për çdo
grup.

## 11. Përfundime

* Problemi kodohet natyrshëm me variablat `x(g,t)`; rregullat e thjeshta janë klauzola me 2 literale,
  ndërsa rregullat e numërimit (kapaciteti dhe gjinia) kërkojnë variabla ndihmëse. Numëruesi
  sekuencial është kodimi korrekt më i thjeshtë dhe e mban formulën të vogël (40 110 klauzola në vend
  të rreth `1.4 · 10^15`).
* WalkSAT, falë hapave të rastit brenda një klauzole të pakënaqur, e zgjidh instancën me 100
  mysafirë në disa sekonda; GSAT i pastër, plotësisht lakmues, me buxhetet tona nuk e zgjidh as
  instancën me 20 mysafirë. Kjo përputhet me arsyen pse WalkSAT u propozua si përmirësim i GSAT.
