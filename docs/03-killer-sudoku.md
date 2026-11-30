# Problemi 3: Killer Sudoku si CSP (backtracking, forward checking, MRV)

> **Kërkesa:** Të zgjidhet problemi Killer Sudoku (<https://sudoku.com/killer>) duke aplikuar
> Constraint Programming (CSP).

Kodi: [`informed_search/killer_sudoku.py`](../informed_search/killer_sudoku.py) ·
Enigmat: [`data/killer/`](../data/killer/) ·
Testet: [`tests/test_killer_sudoku.py`](../tests/test_killer_sudoku.py) ·
Rezultatet: [`results/03-killer-sudoku.md`](../results/03-killer-sudoku.md)

---

## 0. Përmbledhje e shkurtër

Killer Sudoku është Sudoku pa shifra të dhëna. Në vend të tyre rrjeta ndahet në **kafaze**
(*cages*): grupe qelizash fqinje me një shumë. Rregullat (sipas sudoku.com): çdo rresht, kolonë dhe
kuti 3 × 3 ka shifrat 1-9 një herë; shifrat e një kafazi kanë shumën e dhënë; **në një kafaz një
shifër nuk përsëritet**.

E modelojmë si CSP me 81 variabla dhe e zgjidhim me tri variante të backtracking-ut (AIMA, kap. 6):
të thjeshtë, me **forward checking**, dhe me forward checking + **MRV**.

**Shembull i vogël.** Kafazi me 2 qeliza dhe shumë 3 lejon vetëm `{1, 2}`; me shumë 17 vetëm
`{8, 9}`. Kafazi me 3 qeliza dhe shumë 22 nuk mund të ketë 1, 2, 3 apo 4: edhe me dy shifrat më të
mëdha të mbetura (9 + 8 = 17) shuma nuk arrin 22. Kjo është pikërisht kontrolli që forward checking
bën për kafazet (`cage_can_reach()`):

```text
kafazi 3 qeliza, shuma 22, provojmë 4 në qelizën e parë:
    mbetet 22 − 4 = 18 për 2 qeliza me shifra të ndryshme pa 4
    më e vogla e mundshme 1 + 2 = 3, më e madhja 9 + 8 = 17 < 18   →  4 hiqet nga domeni
```

Në enigmën `medium-1` kafazi `e` është pikërisht i tillë (3 qeliza, shuma 22): para se të
caktohet ndonjë qelizë, domenet e tri qelizave të tij bëhen `{5, 6, 7, 8, 9}`.

## 1. Modelimi

* **Variablat:** `X_rc` për çdo qelizë (`r, c = 1..9`), 81 variabla; në kod qelizat numërohen
  `0..80` rresht pas rreshti.
* **Domeni:** `D_rc = {1, …, 9}`.
* **Kufizimet** (të gjitha *hard constraints*):
  * `AllDifferent` për secilin nga 9 rreshtat, 9 kolonat dhe 9 kutitë (27 njësi);
  * për çdo kafaz `K` me shumë `s_K`: `AllDifferent(K)` dhe `Σ_{(r,c) ∈ K} X_rc = s_K`.

Kufizimet `AllDifferent` mund të shkruhen edhe si kufizime binare `X_a ≠ X_b` për çdo dy qeliza
"fqinje" (*peers*: në të njëjtin rresht, kolonë, kuti ose kafaz). Çdo qelizë ka 20 fqinje nga
Sudoku dhe disa të tjera nga kafazi i saj. Kufizimi i shumës është global (përfshin tërë kafazin).

**Kontrolli i enigmës** (`parse()`): çdo qelizë është në një kafaz, kafazet janë të lidhura dhe
shumat japin gjithsej `405 = 9 · 45`.

## 2. Reprezentimi

| Elementi | Në kod |
|---|---|
| enigma | `Puzzle`: lista e kafazeve (`Cage`: qelizat, shuma, shkronja) |
| `cage_of[cell]` | indeksi i kafazit të qelizës |
| `peers[cell]` | qelizat që duhet të kenë shifër tjetër (rresht, kolonë, kuti, kafaz) |
| caktimi | lista `values` me 81 numra, `0` = ende bosh |
| domenet | `domains[cell]`, bashkësi shifrash (vetëm me forward checking) |

**Formati i skedarit** (`data/killer/*.txt`): 9 rreshta me shkronjën e kafazit për çdo qelizë, pastaj
një rresht `shkronja shuma` për çdo kafaz. `#` fillon koment. P.sh. fillimi i `medium-1.txt`:

```text
# medium-1: killer_sudoku.generate("medium", seed=1)
llerrbFFn
seeBBbgnn
...
e 22
...
l 9
```

Kështu mund të shtohet çdo enigmë nga sudoku.com: jepini çdo kafazi një shkronjë (`a-z`, `A-Z`; nëse
nuk mjaftojnë, edhe shifra ose simbole si `!`, `$`, `%`, por jo `#`),
shkruani rrjetën me shkronja dhe shumat, ruajeni si `data/killer/<niveli>-<n>.txt` (ose ekzekutojeni
me `--puzzle skedari.txt`) dhe rinisni `bench`.

## 3. Funksioni objektiv

Për një rrjetë të plotë `X`:

```
f(X) = Σ_njësi (madhësia − shifra të ndryshme)  +  Σ_kafaze (madhësia − shifra të ndryshme)
       + Σ_kafaze | shuma e kafazit − s_K |
```

**`f(X) = 0` atëherë dhe vetëm atëherë kur `X` është zgjidhje** (`objective()`, `is_solution()`).
Backtracking-u nuk e përdor `f` drejtpërdrejt: ai nuk ndërton kurrë një rrjetë me `f > 0`, sepse e
kontrollon çdo kufizim gjatë ndërtimit.

## 4. Landscape (hapësira e kërkimit)

* Çdo qelizë çdo shifër: `9^81 ≈ 1.97 · 10^77` rrjeta.
* Rrjeta të vlefshme Sudoku: `6 670 903 752 021 072 936 960 ≈ 6.67 · 10^21`
  (Felgenhauer & Jarvis, 2005).
* Zgjidhje të enigmave tona: saktësisht **1** (gjeneratori e kontrollon këtë me zgjidhësin).
* Pa shifra të dhëna, i vetmi informacion janë shumat: kafazet e mëdha (4-5 qeliza) japin shumë
  pak informacion, prandaj enigmat me kafaze të mëdha janë më të vështira.

## 5. Algoritmet

```text
BACKTRACK(caktimi):                                     # AIMA, figura 6.5
    nëse të 81 qelizat kanë shifër: kthe caktimin
    q ← SELECT-UNASSIGNED-VARIABLE()                    # rendi i rreshtave, ose MRV
    për çdo shifër v në domenin e q (1..9 me radhë):
        nëse v nuk shkel asnjë kufizim:
            vendos q = v
            nëse forward checking dhe ndonjë domen mbeti bosh: hiq v, vazhdo me shifrën tjetër
            rezultati ← BACKTRACK(caktimi)
            nëse rezultati nuk është dështim: kthe rezultatin
            hiq q = v (dhe kthe domenet si ishin)
    kthe dështim
```

Tri variantet:

1. **Backtracking i thjeshtë.** Qelizat në rendin e rreshtave, shifrat 1..9. Një shifër pranohet
   nëse nuk e ka asnjë fqinj i caktuar dhe shuma e kafazit nuk e kalon synimin (kur kafazi
   mbushet, shuma duhet të jetë e barabartë). Kontrollohen vetëm kufizimet ndërmjet qelizave të
   caktuara.
2. **+ Forward checking.** Pas çdo caktimi `q = v`: (a) `v` hiqet nga domenet e fqinjëve bosh;
   (b) për kafazin e `q`, nga domeni i çdo qelize bosh hiqen shifrat me të cilat shuma nuk mund të
   arrihet më (kontrolli min/max i §0). Nëse ndonjë domen mbetet bosh, `v` refuzohet menjëherë,
   pa zbritur më thellë. Kontrolli i kafazit bëhet edhe një herë në fillim, para çdo caktimi.
3. **+ MRV** (*minimum remaining values*, renditje dinamike): qeliza e radhës është ajo me më pak
   shifra në domen (barazimet: qeliza me numër më të vogël). Kështu gabimet zbulohen sa më herët.

Forward checking është forma më e thjeshtë e propagimit të kufizimeve: shikon vetëm kufizimet e
variablës së sapo caktuar. Propagim më i fortë (p.sh. AC-3) dhe min-conflicts nuk janë përdorur,
sepse forward checking me MRV i zgjidh të gjitha enigmat brenda një sekonde.

**Gjeneratori i enigmave** (`generate()`): një rrjetë e plotë e rastit (backtracking me rend të
rastit të shifrave), pastaj kafaze që rriten nga qeliza të rastit deri në një madhësi të zgjedhur
sipas nivelit, pa përsëritur shifër; enigma pranohet vetëm kur zgjidhësi (me kufi 300 000 nyje)
gjen saktësisht një zgjidhje. Nivelet ndryshojnë vetëm nga madhësitë e kafazeve:

| Niveli | Madhësitë e kafazeve (zgjedhje e rastit) |
|---|---|
| easy | 1, 2, 2, 2, 3 |
| medium | 2, 2, 3, 3, 4 |
| hard | 2, 3, 3, 4, 4 |
| expert | 3, 3, 4, 4, 5 |

Sudoku.com nuk ofron shkarkim të enigmave (është aplikacion në shfletues), prandaj enigmat janë të
gjeneruara (seed 1 dhe 2 për çdo nivel); formati i mësipërm lejon të shtohen enigma nga sudoku.com.

## 6. Kompleksiteti

* **Koha:** në rastin më të keq `O(9^81)`; në praktikë kufizimet e presin pemën shumë herët.
  Një nyje kushton `O(fqinjët)` për kontrollin (rreth 20-25) dhe, me forward checking, `O(fqinjët +
  madhësia e kafazit · 9)` për përditësimin e domeneve.
* **Hapësira:** `O(81)` për thellësinë e rekursionit plus domenet, `O(81 · 9)`. Forward checking
  mban edhe listën e shifrave të hequra në çdo nivel, që t'i kthejë kur bën backtrack.
* **Plotësia:** të tri variantet janë të plota: nëse enigma ka zgjidhje e gjejnë, përndryshe e
  shqyrtojnë tërë pemën.

## 7. Rezultatet

Nga `python -m informed_search bench`; tabela e plotë është në
[`results/03-killer-sudoku.md`](../results/03-killer-sudoku.md). "Nyje" = shifra të provuara;
kufiri është 2 000 000 nyje.

| Enigma | Kafaze | Kafazi më i madh | Backtracking | + Forward checking | + FC + MRV |
|---|---|---|---|---|---|
| easy-1 | 48 | 3 | 4 590 | 165 | 81 |
| easy-2 | 44 | 3 | 126 612 | 459 | 115 |
| medium-1 | 35 | 4 | 1 245 312 | 18 418 | 4 177 |
| medium-2 | 32 | 4 | > 2 000 000 | 67 978 | 11 393 |
| hard-1 | 30 | 4 | > 2 000 000 | 142 280 | 5 526 |
| hard-2 | 30 | 4 | 1 304 586 | 5 845 | 81 926 |
| expert-1 | 28 | 5 | > 2 000 000 | 40 795 | 60 057 |
| expert-2 | 30 | 5 | > 2 000 000 | 7 053 | 1 353 |

| Algoritmi | Të zgjidhura | Nyje në enigmat e zgjidhura | Koha gjithsej (s) |
|---|---|---|---|
| backtracking | 4/8 | 2 681 100 | 11.7 |
| BT + forward checking | 8/8 | 282 993 | 1.7 |
| BT + forward checking + MRV | 8/8 | 164 628 | 1.6 |

Vërejtje:

* Backtracking-u i thjeshtë i zgjidh brenda kufirit vetëm 4 nga 8 enigmat: pa forward checking, një gabim në
  shumën e kafazit zbulohet vetëm kur kafazi mbushet, shpesh shumë nivele më vonë.
* Forward checking i zgjidh të gjitha dhe zvogëlon nyjet 28 deri në 276 herë aty ku backtracking-u
  mbaron.
* MRV zakonisht ndihmon edhe më shumë (`hard-1`: 142 280 → 5 526), por jo gjithmonë: te `hard-2` dhe
  `expert-1` rendi i rreshtave doli më i favorshëm. MRV është heuristikë, jo garanci.
* Niveli (madhësia e kafazeve) e parashikon vetëm përafërsisht vështirësinë: `expert-2` kërkon më
  pak nyje se `medium-2`.

## 8. Ekzekutimi

```bash
python -m informed_search killer                         # të gjitha enigmat, të tri algoritmet
python -m informed_search killer --level hard --method fc-mrv
python -m informed_search killer --puzzle enigma-ime.txt # enigmë nga skedari (p.sh. nga sudoku.com)
```

`--method`: `bt` (backtracking), `fc` (+ forward checking), `fc-mrv` (+ MRV) ose `all`.

## 9. Përfundime

* Killer Sudoku modelohet natyrshëm si CSP: 81 variabla, domene 1-9, `AllDifferent` për njësitë
  dhe kafazet dhe një kufizim shume për kafaz.
* Pa shifra të dhëna, propagimi i kufizimit të shumës (forward checking me kufijtë min/max) është
  ai që e bën problemin të zgjidhshëm: nyjet bien me një deri në dy rende madhësie.
* Renditja dinamike (MRV) zakonisht e zvogëlon edhe më shumë kërkimin, por efekti varet nga enigma.
