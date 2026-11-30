# Problemi 1: Blocked N-Queens me A*

> **Kërkesa:** Aplikoni algoritmin A* (A Star) për zgjidhjen e problemit Blocked N-Queens.
> Definoni të paktën tri heuristika. Propozoni një heuristikë "admissible" duke u bazuar në
> rezultatet e ofruara nga #2.
> Përshkrimi: [ASP Competition 2009, Blocked N-Queens](https://dtai.cs.kuleuven.be/events/ASP-competition/Benchmarks/BlockedQueens.shtml)

Kodi: [`informed_search/queens.py`](../informed_search/queens.py) ·
Instancat: [`data/queens/`](../data/queens/) ·
Testet: [`tests/test_queens.py`](../tests/test_queens.py) ·
Rezultatet: [`results/01-blocked-queens.md`](../results/01-blocked-queens.md)

"#2" e lexojmë si pikën e dytë të kërkesës (tri heuristikat): së pari i krahasojmë eksperimentalisht
tri heuristikat, pastaj nga ajo që tregojnë rezultatet nxjerrim heuristikën e pranueshme.

---

## 0. Përmbledhje e shkurtër

Në një tabelë `N × N` disa qeliza janë të bllokuara. Duhet të vendosim `N` mbretëresha në qeliza të
lira në mënyrë që asnjë çift të mos sulmohet (rresht, kolonë, diagonale).

Ne e shohim problemin si **riparim të një tabele**: fillojmë me një mbretëreshë në çdo rresht (në
një qelizë të lirë, edhe nëse sulmohen) dhe në çdo hap **lëvizim një mbretëreshë brenda rreshtit të
saj**. Çdo lëvizje kushton 1. A* gjen **numrin më të vogël të lëvizjeve** deri te një tabelë pa
sulme. Heuristika `h(s)` vlerëson sa lëvizje duhen ende.

* Tri heuristikat e para (çifte që sulmohen, mbretëresha të sulmuara, teprica e linjave) e gjejnë
  zgjidhjen shpejt, por **mbivlerësojnë**, prandaj A* ndonjëherë kthen më shumë lëvizje se optimumi.
* Nga kjo propozojmë **`h4` = teprica maksimale**, për të cilën vërtetojmë se është e pranueshme
  (admissible): A* me të gjen gjithmonë optimumin, por zgjeron më shumë nyje.

**Shembull i vogël** (instanca e faqes së problemit, `N = 4`, të bllokuara `(1,1)`, `(2,2)`, `(4,3)`;
`#` = e bllokuar, `Q` = mbretëreshë). Fillojmë me mbretëreshën në qelizën e parë të lirë të çdo
rreshti, pra kolonat `(2, 1, 1, 1)`:

```text
fillimi          pas 3 lëvizjeve (A* me h4)
# Q . .          # . Q .
Q # . .          Q # . .
Q . . .          . . . Q
Q . # .          . Q # .
```

![A* me h4 në shembullin 4 x 4: fillimi dhe tri lëvizjet](img/queens-example.svg)

Në fillim kolona 1 ka tri mbretëresha dhe `(1,2)`, `(2,1)` janë në të njëjtën anti-diagonale.
Heuristikat japin `h1 = 4`, `h2 = 4`, `h3 = 3`, `h4 = 2`, ndërsa kostoja e vërtetë është `h* = 3`.
A* me `h4` gjen zgjidhjen me 3 lëvizje (rreshti 3 në kolonën 4, rreshti 1 në kolonën 3, rreshti 4
në kolonën 2); me `h1`, `h2` ose `h3` gjen një zgjidhje me 4 lëvizje. Përgjigjja në formatin e
garës është `queen(1,3). queen(2,1). queen(3,4). queen(4,2).`, e njëjta si në faqen e problemit.

## 1. Modelimi

**Hyrja** (formati i garës ASP): `num(1). … num(N).` jep madhësinë, `block(i,j).` një qelizë të
bllokuar (rreshti `i`, kolona `j`, nga 1). **Dalja:** `queen(i,j).` për çdo mbretëreshë.

**Kufizimet** (të gjitha *hard constraints*):

* çdo rresht ka saktësisht një mbretëreshë (rrjedh nga reprezentimi);
* mbretëreshat janë vetëm në qeliza të lira;
* asnjë kolonë, asnjë diagonale (`r − c` konstant) dhe asnjë anti-diagonale (`r + c` konstant) nuk ka
  dy mbretëresha.

**Pse formulimi "tabelë e plotë" (complete-state, AIMA 3.2.1 dhe 4.1).** Te formulimi inkremental
(vendos mbretëreshat një nga një) çdo zgjidhje ka të njëjtën kosto `N`, kështu që A* nuk ka çfarë
të optimizojë dhe pranueshmëria e heuristikës nuk ka rëndësi. Te formulimi me tabelë të plotë kostoja
e rrugës është numri i lëvizjeve, i cili ndryshon nga zgjidhja në zgjidhje; kështu A*, heuristikat
dhe pranueshmëria kanë kuptim të plotë.

## 2. Reprezentimi dhe formulimi si problem kërkimi

| Elementi | Përmbajtja |
|---|---|
| **Variablat** | `Q_r` = kolona e mbretëreshës në rreshtin `r`, `r = 1..N` |
| **Domeni** | `D_r` = kolonat e lira të rreshtit `r` (pa qelizat e bllokuara) |
| **Kufizimet** | `Q_r ≠ Q_s`, `r − Q_r ≠ s − Q_s`, `r + Q_r ≠ s + Q_s` për çdo `r ≠ s` |

Në kod gjendja është një tuple `state[r] = kolona` (nga 0), p.sh. `(1, 0, 0, 0)` për fillimin e
shembullit. `Board.free[r]` mban kolonat e lira të rreshtit `r`.

Formulimi sipas AIMA:

* **Gjendja:** një mbretëreshë në secilin rresht, në një qelizë të lirë;
* **Gjendja fillestare:** qeliza e parë e lirë e çdo rreshti, ose një qelizë e rastit me seed të dhënë;
* **Veprimet:** zhvendos mbretëreshën e rreshtit `r` në një qelizë tjetër të lirë të rreshtit `r`;
* **Modeli i tranzicionit:** `RESULT(s, (r, c))` = `s` me `s[r] = c`;
* **Testi i qëllimit:** asnjë çift mbretëreshash nuk sulmohet;
* **Kostoja e rrugës:** numri i lëvizjeve (çdo lëvizje kushton 1).

## 3. Funksioni objektiv

Për një tabelë të plotë `s` numërojmë çiftet që sulmohen:

```
f(s) = Σ k(k − 1)/2      (shuma mbi të gjitha kolonat, diagonalet dhe anti-diagonalet me k mbretëresha)
```

**`s` është zgjidhje atëherë dhe vetëm atëherë kur `f(s) = 0`** (`is_goal()`). Kjo është e njëjta
`f` që AIMA (kap. 4) përdor për 8-queens; këtu ajo është edhe heuristika `h1`.

## 4. Landscape (hapësira e kërkimit)

| Reprezentimi | Madhësia | example-4 | csplib 10 × 10, 30 të bllokuara |
|---|---|---|---|
| `N` qeliza të ndryshme të lira | `C(N² − b, N)` | 715 | 3.97e11 |
| një mbretëreshë për rresht (gjendjet tona) | `Π d_r` | 108 | 2.37e8 |
| veprime nga çdo gjendje | `Σ (d_r − 1)` | 9 | 60 |

Këtu `b` është numri i qelizave të bllokuara dhe `d_r` numri i kolonave të lira në rreshtin `r`.

Në tabelat e vogla e llogarisim landscape-in plotësisht: me BFS nga **të gjitha gjendjet qëllim
njëkohësisht** (`exact_costs()`) marrim `h*(s)`, numrin e saktë të lëvizjeve deri te zgjidhja më
e afërt, për çdo gjendje. Kjo funksionon sepse çdo lëvizje mund të kthehet mbrapsht me një lëvizje.
P.sh. tabela 8 × 8 me 19 qeliza të bllokuara ka 882 000 gjendje dhe `h*` shkon deri në 8.

## 5. Tri heuristikat

| | Heuristika | Ideja | Fillimi i shembullit |
|---|---|---|---|
| `h1` | **çifte që sulmohen** | `f(s)` nga §3: `k` mbretëresha në një linjë japin `k(k − 1)/2` çifte | 4 |
| `h2` | **mbretëresha të sulmuara** | sa mbretëresha ndajnë një linjë me të paktën një tjetër | 4 |
| `h3` | **teprica e linjave** | `Σ (k − 1)` mbi kolonat, diagonalet dhe anti-diagonalet: sa mbretëresha "të tepërta" ka | 3 |

Të tria janë 0 vetëm në gjendjet qëllim dhe rriten me numrin e sulmeve, prandaj janë udhëzues të
mirë. Por asnjëra nuk është e pranueshme, sepse **një lëvizje e vetme mund të ulë shumë njësi
njëherësh**:

* `h1`: gjendja `(2, 1, 2, 2)` ka `h1 = 5`, por `h* = 2`. Tri mbretëresha në kolonën 2 japin 3 çifte,
  por mjaftojnë 2 lëvizje për t'i ndarë.
* `h2`: gjendja `(3, 1, 4, 1)` ka `h2 = 2` (dy mbretëresha në kolonën 1), por `h* = 1`: mjafton të
  lëvizë njëra.
* `h3`: gjendja `(2, 1, 4, 2)` ka `h3 = 3`, por `h* = 1`. Mbretëresha në `(1,2)` ndan kolonën,
  diagonalen dhe anti-diagonalen, secilën me nga një mbretëreshë tjetër; një lëvizje (në kolonën 3)
  i rregullon të tria.

## 6. Algoritmi A*

```text
A*(fillimi, h):
    frontier ← radhë me prioritet, me fillimin dhe f = h(fillimi)
    reached[fillimi] ← 0                                      # kostoja më e mirë e njohur g
    derisa frontier nuk është bosh:
        s ← nyja me f më të vogël (barazimet: h më e vogël, pastaj më e hershmja)
        nëse s është qëllim: kthe rrugën deri te s            # testi kur nyja nxirret
        për çdo lëvizje (r, c):
            t ← s me mbretëreshën e rreshtit r në kolonën c
            nëse t nuk është në reached ose g(s) + 1 < reached[t]:
                reached[t] ← g(s) + 1
                shto t në frontier me f = g(t) + h(t)
    kthe "pa zgjidhje"
```

Është *graph search* si në AIMA (kap. 3.5): `reached` mban koston më të mirë për çdo gjendje dhe
një gjendje rifutet në frontier kur gjendet një rrugë me kosto më të vogël (kjo nevojitet për
heuristikat që nuk janë konsistente). Testi i qëllimit bëhet kur nyja nxirret nga frontier, gjë që e mban A*
optimal me heuristikë të pranueshme.

**Greedy best-first** (vetëm për krahasim) përdor të njëjtin kod me `f = h`: nuk e shikon koston
`g`, prandaj është shumë i shpejtë, por zgjidhja mund të jetë larg optimumit.

**Faktori efektiv i degëzimit `b*`** (AIMA 3.6.1): nëse A* gjeneron `N` nyje dhe zgjidhja ka
thellësi `d`, `b*` plotëson `N = b* + (b*)² + … + (b*)^d`.

## 7. Rezultatet e #2 dhe heuristika e pranueshme

Rezultatet e plota janë në [`results/01-blocked-queens.md`](../results/01-blocked-queens.md).

**Çfarë tregojnë tri heuristikat.** Në të gjitha gjendjet e katër tabelave të vogla:

| Tabela | Gjendje | `h1` mbivlerëson | `h2` mbivlerëson | `h3` mbivlerëson |
|---|---|---|---|---|
| example-4 | 108 | 50.9% | 65.7% | 34.3% |
| random 6 × 6, 25% | 7 200 | 65.8% | 79.5% | 51.6% |
| random 7 × 7, 25% | 97 200 | 88.4% | 96.5% | 80.7% |
| random 8 × 8, 30% | 882 000 | 80.8% | 89.5% | 66.3% |

Dhe A* me to në 9 ekzekutime në tabelat 10 × 10 të CSPLib (3 instanca × 3 gjendje fillestare):
vetëm 2 nga 9 zgjidhje të `h1` janë optimale, 2 nga 9 të `h2` dhe 4 nga 9 të `h3`. Pra mbivlerësimi nuk
është vetëm teorik: ai e bën A* të kthejë zgjidhje me 1 ose 2 lëvizje më shumë se duhet.

**Nga kjo nxjerrim `h4`.** Rasti i `h3` tregon problemin: një lëvizje e ul `h3` deri në 3, sepse
mbretëresha largohet njëkohësisht nga një kolonë, një diagonale dhe një anti-diagonale. Nëse i
shikojmë **tri familjet veç e veç**, një lëvizje mund ta ulë tepricën e secilës familje **më së
shumti me 1**. Prandaj:

```
h4(s) = max( teprica e kolonave, teprica e diagonaleve, teprica e anti-diagonaleve )
```

**Vërtetimi i pranueshmërisë.** Le të jetë `E_kol(s) = Σ_kolona (k − 1)`. Meqë mbretëreshat janë
`N`, kjo është `E_kol(s) = N − (numri i kolonave të zëna)`. Një lëvizje e zhvendos vetëm një
mbretëreshë, pra numri i kolonave të zëna ndryshon më së shumti për 1, dhe po ashtu `E_kol`. Në
qëllim `E_kol = 0`, prandaj nevojiten të paktën `E_kol(s)` lëvizje. E njëjta vlen për diagonalet
dhe anti-diagonalet (`E = N − numri i linjave të zëna`). Maksimumi i tre kufijve të poshtëm është
përsëri kufi i poshtëm: `h4(s) ≤ h*(s)`. Për më tepër `|h4(s) − h4(t)| ≤ 1` për çdo lëvizje
`s → t`, pra `h4` është edhe **konsistente** (monotone); sipas AIMA (kap. 3.5.2) atëherë A* me
graph search nuk ka nevojë të rihapë nyje. Testi `test_h4_is_consistent` e kontrollon këtë në të
gjitha gjendjet e një tabele 6 × 6.

Eksperimentalisht `h4` nuk mbivlerëson në asnjë nga 986 508 gjendjet e tabelave të vogla, dhe A*
me `h4` jep të njëjtën kosto si `h*` (testi `test_h4_never_overestimates_and_astar_with_h4_is_optimal`).

**Pse jo thjesht `h3 / 3`?** Edhe `⌈h3 / 3⌉` është e pranueshme, por `h4 ≥ ⌈h3 / 3⌉` gjithmonë
(maksimumi i tre numrave është së paku sa mesatarja e tyre), pra `h4` **dominon** dhe është më
informuese.

## 8. Kompleksiteti

* **Koha dhe hapësira:** A* mban në memorie të gjitha nyjet e gjeneruara, `O(b^d)` në rastin më të
  keq, me `b = Σ (d_r − 1)` (50 deri në 70 në tabelat 10 × 10) dhe `d` = numri i lëvizjeve.
  Llogaritja e çdo heuristike kushton `O(N)` për gjendje.
* **Plotësia:** A* është i plotë (hapësira e gjendjeve është e fundme).
* **Optimaliteti:** me `h4` (e pranueshme dhe konsistente) A* gjen gjithmonë numrin minimal të
  lëvizjeve; me `h1`, `h2`, `h3` jo.
* Një heuristikë më informuese (me vlera më të mëdha) zvogëlon numrin e nyjeve, por kur mbivlerëson
  A* humb optimalitetin. `h0 = 0` (uniform-cost search) është optimal, por zgjeron më së shumti nyje.

## 9. Rezultatet

Nga `python -m informed_search bench`; tabelat e plota janë në
[`results/01-blocked-queens.md`](../results/01-blocked-queens.md). Instancat 10 × 10 janë nga
[CSPLib prob080](https://www.csplib.org/Problems/prob080/data) (gjeneratori i Ian Gent), të konvertuara
në formatin e garës ASP.

Shembulli `example-4` (fillimi: qeliza e parë e lirë):

| Algoritmi | Lëvizje | Optimumi | Të zgjeruara | Të gjeneruara | `b*` |
|---|---|---|---|---|---|
| A* `h0 = 0` (uniform-cost) | 3 | 3 | 54 | 486 | 7.50 |
| A* `h1` | 4 | 3 | 11 | 99 | 2.84 |
| A* `h2` | 4 | 3 | 14 | 126 | 3.04 |
| A* `h3` | 4 | 3 | 11 | 99 | 2.84 |
| A* `h4` | 3 | 3 | 17 | 153 | 4.98 |
| greedy `h1` | 4 | 3 | 14 | 126 | 3.04 |

Përmbledhje për 9 ekzekutimet në tabelat 10 × 10:

| Algoritmi | Me kosto optimale | Lëvizje gjithsej | Mbi optimumin | Nyje të zgjeruara gjithsej | Koha gjithsej (s) |
|---|---|---|---|---|---|
| A* `h1` | 2/9 | 64 | +7 | 5 883 | 1.6 |
| A* `h2` | 2/9 | 67 | +10 | 5 114 | 1.4 |
| A* `h3` | 4/9 | 62 | +5 | 8 720 | 2.3 |
| A* `h4` (e pranueshme) | 9/9 | 57 | 0 | 224 786 | 37.9 |
| greedy `h1` | 2/9 | 102 | +45 | 879 | 0.26 |

Vërejtje:

* `h4` është e vetmja që jep gjithmonë optimumin, por zgjeron 26 deri në 44 herë më shumë nyje se
  `h1`, `h2`, `h3` (në ekzekutimin më të vështirë 97 799 nyje, rreth 15 s, dhe 1 226 767 gjendje
  njëkohësisht në frontier: memoria është kufiri praktik i A*).
* Tri heuristikat e para janë 17 deri në 28 herë më të shpejta se `h4` dhe gabojnë vetëm me 1 ose 2
  lëvizje: `g` në `f = g + h` e mban kërkimin afër rrugëve të shkurtra edhe kur `h` mbivlerëson.
* Greedy është në total edhe 5 deri në 9 herë më i shpejtë se ato (879 nyje gjithsej), por jo në çdo
  ekzekutim, dhe zgjidhjet e tij janë shumë më të gjata: deri në 18 lëvizje aty ku optimumi është 6.
* `h3` është më e afërta me `h*` (mesatarisht `h3 / h* = 1.12 - 1.43`) dhe jep më shumë zgjidhje
  optimale se `h1` dhe `h2`.
* Instancat e garës ASP (400 instanca te [CSPLib prob080](https://www.csplib.org/Problems/prob080/data),
  `N = 28, 48, 50, 56`, 76-87% qeliza të bllokuara) janë shumë të mëdha për A* me `h4` në këtë
  formulim: thellësia e zgjidhjes rritet me `N` dhe çdo gjendje ka 161 deri në 346 lëvizje.

## 10. Ekzekutimi

```bash
python -m informed_search queens                                    # example-4, të gjitha heuristikat
python -m informed_search queens --instance csplib-block-10-30-1 --seed 2
python -m informed_search queens --instance csplib-block-10-30-1 --seed 2 --heuristic h4
python -m informed_search queens --instance csplib-block-10-40-2 --seed 1 --greedy --heuristic h1
python -m informed_search queens --instance path/to/board.txt         # skedar në formatin num/block
```

Pa `--seed` fillimi është qeliza e parë e lirë e çdo rreshti; me `--seed` çdo mbretëreshë fillon në
një qelizë të lirë të rastit.

## 11. Përfundime

* Me formulimin "tabelë e plotë" A* ka kuptim të plotë: kostoja e rrugës është numri i lëvizjeve.
* Tri heuristikat natyrore mbivlerësojnë, sepse një lëvizje mund të rregullojë disa sulme njëherësh;
  kjo shihet si në numërimin e `h > h*` ashtu edhe në zgjidhjet jo optimale të A*.
* Duke i ndarë linjat në tri familje fituam `h4`, të pranueshme dhe konsistente: A* me `h4` është
  optimal, në kurriz të më shumë nyjeve. Ky është kompromisi klasik ndërmjet optimalitetit dhe
  shpejtësisë së kërkimit.
