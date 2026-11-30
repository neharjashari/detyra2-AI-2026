# Problemi 4: Torso Decompositions me kërkim lokal (metaheuristika)

> **Kërkesa:** Të zgjidhet problemi Torso Decompositions
> (<https://optimise.esa.int/challenge/spoc-3-torso-decompositions/About>) duke aplikuar algoritme
> metaheuristike.

Kodi: [`informed_search/torso.py`](../informed_search/torso.py) (modeli dhe vlerësimi zyrtar),
[`informed_search/torso_search.py`](../informed_search/torso_search.py) (metaheuristikat) ·
Grafet: [`data/torso/`](../data/torso/) ·
Testet: [`tests/test_torso.py`](../tests/test_torso.py) ·
Rezultatet: [`results/04-torso.md`](../results/04-torso.md)

---

## 0. Përmbledhje e shkurtër

Jepet një graf. Zgjedhim një **renditje** të kulmeve dhe një prag `t`. I "eliminojmë" kulmet sipas
renditjes; kur eliminojmë një kulm, fqinjët e tij që vijnë më vonë lidhen të gjithë me njëri-tjetrin
(brinjë të reja, *fill-in*). Kulmet nga pozicioni `t` e tutje janë **torso**. Duam njëkohësisht:

* torso sa më të madh, pra `t` sa më të vogël;
* **gjerësi** sa më të vogël: numri më i madh i fqinjëve të mëvonshëm të një kulmi të torso-s.

Këto dy qëllime janë në konflikt, prandaj dorëzohen deri në 20 zgjidhje (kompromise) dhe ESA i
vlerëson me **hipervëllimin** (sipërfaqen që mbulojnë). Ne:

1. e implementojmë vlerësimin **saktësisht** si ESA (kufiri 500, referenca `(n, n)`, 20 vektorë);
2. ndërtojmë zgjidhjen fillestare me heuristikën lakmuese **min-degree**;
3. e përmirësojmë me katër metodat e kursit: **hill climbing, simulated annealing, tabu search,
   algoritëm gjenetik**, me të njëjtin buxhet vlerësimesh.

**Shembull i vogël** (grafi i përshkrimit të ESA, 10 kulme, brinjët `0-1 0-2 1-6 2-8 3-8 3-9 4-5
4-6 4-7`) me renditjen e ESA `[0, 1, 2, 4, 5, 3, 6, 8, 9, 7]`:

| Hapi `i` | Kulmi | Fqinjët e mëvonshëm | `deg[i]` | Brinjë të reja (fill-in) |
|---|---|---|---|---|
| 0 | 0 | 1, 2 | 2 | 1-2 |
| 1 | 1 | 2, 6 | 2 | 2-6 |
| 2 | 2 | 6, 8 | 2 | 6-8 |
| 3 | 4 | 5, 6, 7 | 3 | 5-6, 5-7, 6-7 |
| 4 | 5 | 6, 7 | 2 | - |
| 5 | 3 | 8, 9 | 2 | 8-9 |
| 6 | 6 | 7, 8 | 2 | 7-8 |
| 7 | 8 | 7, 9 | 2 | 7-9 |
| 8 | 9 | 7 | 1 | - |
| 9 | 7 | - | 0 | - |

Me `t = 6` torso është `{6, 8, 9, 7}` (madhësia 4) dhe gjerësia `max(2, 2, 1, 0) = 2`, si në
përshkrimin e ESA: vektori `[0, 1, 2, 4, 5, 3, 6, 8, 9, 7, 6]` ka fitness `(2, 6)`.

Nga e njëjta renditje marrim pikat për çdo `t` me një skanim nga e djathta (maksimumi i `deg[t:]`):
`(0, 9)`, `(1, 8)`, `(2, 4)`, `(3, 0)`. Hipervëllimi ndaj `(10, 10)`:
`1·1 + 1·2 + 1·6 + 7·10 = 79`.

![Hipervëllimi i pikave të renditjes së ESA ndaj (10, 10)](img/torso-hypervolume.svg)
 Renditja min-degree e këtij grafi (një pemë) nuk krijon asnjë brinjë
të re dhe jep `(0, 9)`, `(1, 0)`, pra hipervëllimin `1·1 + 9·10 = 91`, që këtu është optimumi.

## 1. Modelimi (sipas përshkrimit zyrtar)

* **Hyrja:** graf i padrejtuar dhe i lidhur `G` me kulmet `0 .. n−1` (skedar `.gr`, një brinjë për
  rresht).
* **Vektori i vendimit:** `x = [p_1, …, p_n, t]`: një permutacion i kulmeve dhe `t ∈ {0, …, n−1}`.
* **Orientimi dhe fill-in:** brinja `{u, v}` orientohet `u → v` kur `u` vjen para `v`. Duke skanuar
  renditjen nga e majta, kur një kulm `u` ka dy brinjë dalëse drejt `v` dhe `w` që nuk janë të
  lidhura, shtohet brinja `{v, w}`.
* **Torso:** `n − t` kulmet e fundit; **gjerësia** = shkalla dalëse më e madhe e një kulmi të
  torso-s, me brinjët e reja.
* **Objektivat** (të dy minimizohen): `t` dhe gjerësia.
* **Kufiri:** nëse në ndonjë hap (edhe para `t`) shkalla kalon 500, vektori vlerësohet sikur të
  kishte gjerësinë 501.
* **Pikët:** deri në 20 vektorë; pikët zyrtare janë `−HV`, ku `HV` është hipervëllimi i pikave
  `(gjerësia, t)` ndaj pikës referuese `(n, n)`. Më i madh `HV` = më mirë.

Instancat zyrtare (nga [esa/SpOC3](https://github.com/esa/SpOC3), shih
[`data/torso/README.md`](../data/torso/README.md)):

| Grafi | Te ESA | Kulme | Brinjë | Shkalla max |
|---|---|---|---|---|
| easy | small-graph | 1 357 | 2 280 | 7 |
| medium | medium-graph | 1 399 | 13 799 | 92 |
| hard | large-graph | 2 426 | 253 895 | 538 |

## 2. Reprezentimi

| Elementi | Përmbajtja |
|---|---|
| **Zgjidhja e kërkimit** | një renditje `π` (permutacion i `0..n−1`) |
| **Domeni** | të gjitha `n!` permutacionet |
| **Kufizimet** | `π` permutacion (çdo kulm një herë); `0 ≤ t < n`; shkalla ≤ 500 në çdo hap (*soft*: shkelja jep gjerësinë 501) |

Një renditje jep **të gjitha** pragjet njëherësh: `deg[i]` llogariten një herë (`out_degrees()`),
dhe për çdo gjerësi `w` pragu më i mirë është `t` më i vogël me `max(deg[t:]) ≤ w` (`front_of()`).
Prandaj kërkimi lokal punon vetëm me renditjen; `t` zgjidhet në fund.

**Bashkësitë si bitset.** Fqinjët e çdo kulmi ruhen si një numër i plotë i Python, ku biti `v` është
1 kur `v` është fqinj. Bashkimi i dy bashkësive është `a | b`, prerja `a & b`, madhësia
`x.bit_count()`. Në grafin hard një vlerësim kushton rreth 0.15 s në vend të rreth 2.1 s me `set` të
Python (në medium 0.03 s në vend të 0.45 s), prandaj ky është i vetmi modul ku i përdorim.

## 3. Funksioni i vlerësimit

* **Fitness zyrtar** i një vektori: `fitness(x) = (gjerësia, t)`, ose `(501, t)` nëse kalohet kufiri
  (`fitness()`).
* **Hipervëllimi** i një bashkësie pikash `P`, të dyja minimizohen, ndaj `(n, n)`:
  renditen pikat sipas gjerësisë, mbahen vetëm ato ku `t` zbret, dhe

  ```
  HV(P) = Σ_i (w_{i+1} − w_i) · (n − t_i),      me w_{k+1} = n
  ```

  (`hypervolume()`); pikët e ESA janë `−HV(P)` (`evaluate_submission()`).
* **Zgjedhja e 20 pikave** (`keep_best()`): një renditje mund të japë qindra pika (500 në grafin
  hard). Heqim me radhë pikën me pjesën më të vogël vetjake të sipërfaqes,
  `(w_{i+1} − w_i) · (t_{i−1} − t_i)`, derisa mbeten 20. Është zgjedhje lakmuese (jo gjithmonë 20
  më të mirat), por e thjeshtë dhe e shpejtë.
* **Funksioni i vlerësimit të kërkimit:** `score(π) = HV(20 pikat më të mira të π)`. Kjo është
  pikërisht pikëzimi zyrtar i dorëzimit me 20 vektorë që ndajnë renditjen `π`.

Kontrolli i saktësisë: testet rillogaritin shembullin e ESA (`(2, 6)`) dhe hipervëllimin e §0 me
dorë. Përveç kësaj, gjatë punës vlerësimin tonë e krahasuam (me një skript jashtë repository-t) me
`esa_eval.py` te [adrianymeri/SpOC3](https://github.com/adrianymeri/SpOC3), një port i kodit të
vlerësimit të ESA: fitness dhe hipervëllimi u përputhën në të gjitha rastet e provuara (renditje
min-degree dhe të rastit në të katër grafet; 200 bashkësi pikash të rastit në example, easy dhe medium).

## 4. Landscape

* Renditje të mundshme: `n!`, p.sh. `1357! ≈ 10^3664`; vektorë vendimi `n! · n`.
* **Renditjet e rastit janë shumë të këqija:** në medium dhe hard ato e kalojnë kufirin 500 (shkalla
  arrin 915 dhe 1 353), kështu që mbetet vetëm pika `(501, 0)`. Kjo është arsyeja pse zgjidhja
  fillestare duhet të ndërtohet me kujdes.
* **Rreth zgjidhjes min-degree landscape është i rrafshët.** Nga 200 fqinjë të rastit (§5), në easy
  199 kanë të njëjtin vlerësim, në medium 199 dhe në hard të 200. Arsyeja: vlerësimi varet vetëm
  nga disa pozicione (ato që përcaktojnë pikat e shkallëve), ndërsa shumica e lëvizjeve ndryshojnë
  vetëm shkallët nën maksimum.

## 5. Zgjidhja fillestare, fqinjësia dhe metaheuristikat

**Zgjidhja fillestare: min-degree** (`min_degree_order()`), heuristikë lakmuese klasike për
eliminim: në çdo hap eliminohet kulmi me më pak fqinjë të mbetur (me brinjët e reja), barazimet me
numrin më të vogël të kulmit. Për algoritmin gjenetik barazimet zgjidhen rastësisht, që popullata të
jetë e larmishme.

**Fqinjësia** (`random_move()`): merr kulmin në një pozicion të rastit `i` dhe vendose në një
pozicion `j` me `1 ≤ |i − j| ≤ 10`. Lëvizjet e vogla e ruajnë strukturën e renditjes së mirë.

**Buxheti:** çdo metodë merr të njëjtin numër vlerësimesh (`score()`): 2 000 në easy, 400 në medium,
100 në hard (një vlerësim kushton rreth 0.004 s, 0.04 s, 0.15 s).

```text
HILL CLIMBING:                                   # stokastik, pranon edhe të barabartët
    s ← min-degree
    derisa ka buxhet:
        s' ← fqinj i rastit i s
        nëse score(s') ≥ score(s): s ← s'

SIMULATED ANNEALING:                             # Kirkpatrick 1983, sllajdet e N. Musliu
    s ← min-degree;  T ← T0
    derisa ka buxhet:
        s' ← fqinj i rastit;  Δ ← score(s') − score(s)
        nëse Δ ≥ 0 ose rand() < exp(Δ / T): s ← s'
        T ← α · T

TABU SEARCH:                                     # Glover, sllajdet e N. Musliu
    s ← min-degree;  lista tabu ← bosh
    derisa ka buxhet:
        shiko 10 fqinjë të rastit; zgjidh më të mirin që nuk është tabu
            (aspirim: lejohet edhe tabu nëse jep zgjidhje më të mirë se më e mira deri tani)
        s ← ai fqinj, edhe nëse është më i keq
        shto kulmin e lëvizur në listën tabu (7 lëvizjet e fundit)

ALGORITËM GJENETIK:                              # Holland; Michalewicz & Fogel
    popullata ← min-degree + 9 renditje min-degree me barazime të rastit
    derisa ka buxhet:
        fëmijët ← [më i miri i popullatës]                        # elitizëm
        derisa ka 10 fëmijë:
            prindërit ← dy turne me nga 2 individë
            fëmija ← order crossover (OX) i prindërve
            me probabilitet 0.5: fëmija ← fqinj i rastit i fëmijës  # mutacioni
        popullata ← fëmijët
```

Parametrat: te SA `T0` zgjidhet që një përkeqësim mesatar (nga 20 fqinjë fillestarë) të pranohet
me probabilitet 0.5, dhe `T` bie gjeometrikisht deri në `T0 / 1000` në fund të buxhetit. Te tabu
search 10 kandidatë për iteracion dhe tabu tenure 7. Te GA popullata 10, turne me 2, mutacion 0.5.
**Order crossover** (OX) kopjon një segment të rastit të nënës dhe i plotëson vendet e tjera me
kulmet e tjera sipas renditjes së babait, që fëmija të mbetet permutacion.

## 6. Kompleksiteti

* **Një vlerësim:** skanimi i renditjes; për çdo kulm `u` me `d` fqinjë të mëvonshëm bëhen `d`
  bashkime bitset-esh, pra `O(Σ deg[i])` operacione mbi bashkësi me `n` bite. Me shkallë deri në
  500 kjo është faza e shtrenjtë (0.15 s në hard).
* **Zgjedhja e 20 pikave:** `O(m²)` për `m` pika (`m ≤ 501`).
* **Min-degree:** `n` hapa, secili me një kërkim të minimumit `O(n)` dhe përditësimin e fqinjëve.
* **Metaheuristikat:** `O(buxheti · kostoja e vlerësimit)`; memoria `O(n)` për renditjen
  (`O(10 · n)` për popullatën e GA).

## 7. Rezultatet

Nga `python -m informed_search bench`; tabelat e plota janë në
[`results/04-torso.md`](../results/04-torso.md). Pikët zyrtare janë `−HV`.

Zgjidhja fillestare:

| Grafi | Renditja | Gjerësia e tërë renditjes | Pika | HV (20 pika) |
|---|---|---|---|---|
| easy | e rastit | 116 | 117 | 1 693 888 |
| easy | min-degree | 20 | 21 | 1 814 518 |
| medium | e rastit | 915 (> 500) | 1 | 1 256 302 |
| medium | min-degree | 285 | 286 | 1 597 238 |
| hard | e rastit | 1 353 (> 500) | 1 | 4 670 050 |
| hard | min-degree | 499 | 500 | 4 793 046 |

Metaheuristikat nga min-degree (fitimi në HV; easy 3 seed-e, medium 2, hard 1):

| Grafi (buxheti) | Hill climbing | Simulated annealing | Tabu search | Algoritëm gjenetik |
|---|---|---|---|---|
| easy (2 000) | +6, +2, +5 | +6, +2, +5 | **+9, +8, +7** | +2, +2, +2 |
| medium (400) | 0, 0 | 0, 0 | 0, 0 | **+18 128, +11 302** |
| hard (100) | 0 | 0 | 0 | 0 |

Dorëzimet më të mira: easy `−1 814 527` (tabu search), medium `−1 615 366` (algoritmi gjenetik),
hard `−4 793 046` (zgjidhja min-degree).

Vërejtje:

* **Ndërtimi bën pjesën më të madhe të punës.** Min-degree jep menjëherë një zgjidhje brenda kufirit
  500 dhe me HV shumë më të madh se një renditje e rastit. Për krahasim, rezultatet më të mira të
  njohura janë rreth `−1 829 919` (easy), `−1 745 122` (medium) dhe `−5 493 062` (hard)
  (sipas tabelës "best known" te [adrianymeri/SpOC3](https://github.com/adrianymeri/SpOC3)); ato
  arrihen me metoda shumë më të shtrenjta.
* **Fitimet e kërkimit lokal janë të vogla**, sepse landscape rreth min-degree është i rrafshët (§4):
  pothuajse çdo fqinj ka të njëjtin vlerësim. Në easy tabu search fiton pak më shumë se të tjerët,
  sepse në çdo iteracion shikon 10 fqinjë dhe lëviz edhe kur s'ka përmirësim; hill climbing dhe SA
  pranojnë pothuajse çdo lëvizje (të barabartat), pra ecin rastësisht nëpër pllajë.
* **Fitimi i GA në medium vjen nga popullata fillestare, jo nga evolucioni:** kolona
  "pas popullatës fillestare" te rezultatet tregon që zgjidhja më e mirë u gjet ndër 9 renditjet
  min-degree me barazime të rastit. Kjo tregon se ndryshime të vogla në ndërtim (si zgjidhen
  barazimet) kanë më shumë efekt se lëvizjet lokale.
* Në hard 100 vlerësime janë shumë pak dhe asnjë metodë nuk e përmirëson min-degree.

## 8. Ekzekutimi

```bash
python -m informed_search torso                                     # grafi i shembullit
python -m informed_search torso --instance easy                     # 4 metodat, 2 000 vlerësime
python -m informed_search torso --instance medium --method ga --seed 2
python -m informed_search torso --instance hard --method tabu --evaluations 200
python -m informed_search torso --instance easy --submission easy.json   # dorëzim në formatin e ESA
```

Skedari i `--submission` ka formatin e ESA (`decisionVector`, `problem`, `challenge`) dhe pikët e
tij rillogariten me `evaluate_submission()` para se të shtypen.

## 9. Përfundime

* Vlerësimi zyrtar (eliminimi me fill-in, kufiri 501, hipervëllimi ndaj `(n, n)`, 20 vektorë) është
  implementuar saktësisht dhe një renditje jep të gjitha pikat njëherësh.
* Zgjidhja fillestare ka rëndësi vendimtare: renditjet e rastit as nuk e respektojnë kufirin në
  grafet medium dhe hard, ndërsa min-degree jep menjëherë një zgjidhje të mirë.
* Me fqinjësi të vogla dhe buxhete të arsyeshme në Python, katër metaheuristikat e përmirësojnë pak
  ose aspak min-degree, sepse landscape rreth saj është pothuajse krejt i rrafshët. Përmirësimet e
  mëdha do të kërkonin ndryshime më të mëdha të renditjes (p.sh. ndërtim i ri i një pjese të saj),
  që dalin jashtë metodave të kursit.
