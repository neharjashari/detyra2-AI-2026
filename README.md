# Detyra 2: Kërkimi i informuar, CSP, SAT dhe kërkimi lokal (Inteligjenca Artificiale 2026/27)

**Lënda:** Inteligjenca Artificiale · Master, Inxhinieri Kompjuterike dhe Softuerike ·
FIEK, Universiteti i Prishtinës

**Detyra:** [Detyra e dytë semestrale](https://github.com/adrianymeri/Artificial-Intelligence-2026/blob/main/Detyra2.md)
(teknikat e informuara të kërkimit, problemet CSP dhe SAT, metaheuristikat)

**Autori:** Nehar Jashari (260756200008)

Implementim në Python i katër problemeve të detyrës, secili me metodat e temave përkatëse të kursit
(temat 4-6: kërkimi i informuar, kërkimi lokal, CSP). Çdo dokument fillon me një përmbledhje të
shkurtër dhe një shembull të vogël, pastaj jep modelin, reprezentimin (variablat, domenet,
kufizimet), funksionin objektiv, landscape-in, algoritmin me pseudokod, kompleksitetin, rezultatet,
ekzekutimin dhe përfundimet.

| # | Problemi | Tema e kursit | Algoritmet | Rezultati kryesor | Dokumentimi |
|---|---|---|---|---|---|
| 1 | Blocked N-Queens | 4. Kërkimi i informuar | A* me 4 heuristika, greedy best-first për krahasim | `h1`-`h3` mbivlerësojnë (A* jep 1-2 lëvizje mbi optimumin); propozuam `h4` dhe vërtetuam që është e pranueshme: A* me të është gjithmonë optimal | [docs/01-blocked-queens.md](docs/01-blocked-queens.md) |
| 2 | Uljet në dasmë (100 mysafirë, 10 tavolina) | 6. CSP → SAT | formula CNF (DIMACS), GSAT, WalkSAT | 16 780 variabla, 40 110 klauzola; WalkSAT gjen uljen në ≈ 5 s, GSAT (me buxhetin tonë) nuk e zgjidh as instancën me 20 mysafirë | [docs/02-seating-sat.md](docs/02-seating-sat.md) |
| 3 | Killer Sudoku | 6. CSP | backtracking, + forward checking, + MRV | 8 enigma (easy-expert); backtracking zgjidh 4/8, me forward checking 8/8 me 1-2 rende madhësie më pak nyje | [docs/03-killer-sudoku.md](docs/03-killer-sudoku.md) |
| 4 | Torso Decompositions (ESA SpOC-3) | 5. Kërkimi lokal | min-degree + hill climbing, simulated annealing, tabu search, algoritëm gjenetik | vlerësimi zyrtar i ESA në 3 grafet zyrtare; min-degree bën pjesën më të madhe, kërkimi lokal fiton pak sepse landscape-i është i rrafshët | [docs/04-torso.md](docs/04-torso.md) |

## Struktura

```text
detyra2/
├── informed_search/
│   ├── queens.py           # Problemi 1: Blocked N-Queens, heuristikat, A* dhe greedy
│   ├── sat.py              # Problemi 2: CNF, DIMACS, numëruesi sekuencial, GSAT, WalkSAT
│   ├── seating.py          # Problemi 2: instanca e uljeve dhe formula SAT
│   ├── killer_sudoku.py    # Problemi 3: modeli CSP, backtracking, forward checking, MRV, gjeneratori
│   ├── torso.py            # Problemi 4: vlerësimi zyrtar i ESA, min-degree
│   ├── torso_search.py     # Problemi 4: hill climbing, simulated annealing, tabu search, GA
│   ├── experiments.py      # eksperimentet që gjenerojnë results/*.md
│   ├── common.py           # kufiri i kohës, formatimi
│   └── cli.py              # CLI
├── data/
│   ├── queens/             # shembulli i garës ASP + 3 tabela 10 x 10 nga CSPLib
│   ├── killer/             # 8 enigma Killer Sudoku (easy, medium, hard, expert)
│   └── torso/              # 3 grafet zyrtare të ESA + grafi i shembullit
├── docs/                   # përshkrimi i secilit problem
├── results/                # tabelat e rezultateve, instanca e uljeve dhe formula DIMACS (të gjeneruara)
└── tests/                  # testet (pytest)
```

## Instalimi

Kërkohet **Python ≥ 3.10**. Kodi nuk ka varësi të jashtme.

```bash
git clone https://github.com/neharjashari/detyra2-AI-2026.git detyra2 && cd detyra2
python3 -m venv .venv && source .venv/bin/activate     # opsionale
pip install -r requirements-dev.txt                    # vetëm për testet (pytest)
```

## Ekzekutimi

```bash
python -m informed_search --help

# Problemi 1: Blocked N-Queens me A*
python -m informed_search queens                                       # shembulli 4 x 4, të gjitha heuristikat
python -m informed_search queens --instance csplib-block-10-30-1 --seed 2 --heuristic h4

# Problemi 2: uljet në dasmë si SAT
python -m informed_search seating                                      # 100 mysafirë, WalkSAT
python -m informed_search seating --size small --solver both           # GSAT dhe WalkSAT, 12 mysafirë
python -m informed_search seating --dimacs seating.cnf                 # formula në DIMACS

# Problemi 3: Killer Sudoku
python -m informed_search killer --level hard                          # të tri variantet e backtracking
python -m informed_search killer --puzzle enigma.txt --method fc-mrv   # enigmë e dhënë nga skedari

# Problemi 4: Torso Decompositions
python -m informed_search torso --instance easy                        # 4 metaheuristikat
python -m informed_search torso --instance medium --method ga --submission medium.json

# Të gjitha eksperimentet (≈ 12 min) → results/*.md; ose vetëm një problem me --only
python -m informed_search bench
python -m informed_search bench --only killer

# Testet dhe stili
python -m pytest
ruff check informed_search tests && ruff format --check informed_search tests
```

Eksperimentet përdorin seed-e fikse dhe kufij në numër nyjesh, përmbysjesh (flips) ose vlerësimesh,
jo në kohë, prandaj numrat në tabela (nyje, kosto, hipervëllime) janë të njëjtë në çdo kompjuter;
vetëm kohët ndryshojnë.

## Të dhënat

| Problemi | Burimi |
|---|---|
| 1 | `example-4`: shembulli nga [faqja e problemit](https://dtai.cs.kuleuven.be/events/ASP-competition/Benchmarks/BlockedQueens.shtml); `csplib-block-10-*`: [CSPLib prob080](https://www.csplib.org/Problems/prob080/data) (gjeneratori i Ian Gent), të konvertuara në formatin `num/block` |
| 2 | instancë e gjeneruar me seed 1 (detyra nuk jep lista), ruajtur në `results/seating-instance.txt` |
| 3 | enigma të gjeneruara me `killer_sudoku.generate(niveli, seed)`, secila me zgjidhje të vetme; sudoku.com nuk ofron shkarkim |
| 4 | grafet zyrtare `small-`, `medium-`, `large-graph` nga [esa/SpOC3](https://github.com/esa/SpOC3) (GPL-3.0), shih [`data/torso/README.md`](data/torso/README.md) |

## Literatura

* S. Russell, P. Norvig, *Artificial Intelligence: A Modern Approach*, botimi i 3-të (kap. 3-4: A*,
  heuristikat, kërkimi lokal; kap. 6: CSP, backtracking, forward checking, MRV; kap. 7: SAT, WalkSAT).
* Z. Michalewicz, D. B. Fogel, *How to Solve It: Modern Heuristics*, botimi i 2-të (SA, tabu search,
  algoritmet evolutive, order crossover).
* N. Musliu, *Problem Solving and Artificial Intelligence*, sllajdet e TU Wien (kërkimi i informuar,
  simulated annealing, tabu search); MIT 6.034, shënimet për CSP.
* B. Selman, H. Levesque, D. Mitchell, "A New Method for Solving Hard Satisfiability Problems",
  AAAI 1992 (GSAT).
* B. Selman, H. Kautz, B. Cohen, "Noise Strategies for Improving Local Search", AAAI 1994 (WalkSAT).
* C. Sinz, "Towards an Optimal CNF Encoding of Boolean Cardinality Constraints", CP 2005
  (numëruesi sekuencial).
* G. Namasivayam, M. Truszczynski, Blocked N-Queens, [ASP Competition 2009](https://dtai.cs.kuleuven.be/events/ASP-competition/Benchmarks/BlockedQueens.shtml);
  [CSPLib prob080](https://www.csplib.org/Problems/prob080/).
* B. Felgenhauer, F. Jarvis, "Mathematics of Sudoku I", 2005 (numri i rrjetave Sudoku).
* ESA Advanced Concepts Team, [SpOC-3 Torso Decompositions](https://optimise.esa.int/challenge/spoc-3-torso-decompositions/About),
  GECCO 2024; [esa/SpOC3](https://github.com/esa/SpOC3).
