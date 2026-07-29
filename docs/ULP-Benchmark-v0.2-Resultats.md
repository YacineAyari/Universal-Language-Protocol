# ULP Benchmark v0.2 — Résultats réels (tiktoken cl100k_base)

## Résumé exécutif

Le benchmark v0.2 mesure l'efficacité du ULP optimisé sur **110 paires** (langue naturelle → ULP) avec le tokenizer tiktoken cl100k_base. Les 4 optimisations appliquées depuis la v0.1 font passer le ratio global de **0.99x à 1.50x**, avec un taux de succès de **88%** (97 paires sur 110 où le ULP consomme moins de tokens que le langage naturel).

---

## Résultats globaux

| Métrique | v0.1 | v0.2 | Évolution |
|---|---|---|---|
| Ratio global | 0.99x | **1.50x** | +51% |
| Économie globale | -1.3% | **+33.5%** | — |
| Médiane | 0.96x | **1.43x** | +49% |
| Meilleur cas | 2.86x | **6.33x** | +121% |
| Pire cas | 0.52x | 0.67x | +29% |
| ULP meilleur | 38/110 (35%) | **97/110 (88%)** | +155% |
| ULP pire | 56/110 (51%) | **7/110 (6%)** | -88% |
| Tokens NL total | 1 600 | 1 600 | — |
| Tokens ULP total | 1 621 | **1 064** | -34% |

---

## Résultats par catégorie

| Catégorie | N | NL moy | ULP moy | Ratio | Min | Max |
|---|---|---|---|---|---|---|
| Summarization | 10 | 13.4 | 6.9 | **2.36x** | 1.21 | 6.33 |
| Translation | 10 | 12.6 | 6.2 | **2.23x** | 1.00 | 4.25 |
| System prompt | 10 | 31.9 | 16.9 | **2.18x** | 1.10 | 6.00 |
| Conversion | 8 | 9.1 | 5.0 | **2.00x** | 1.25 | 3.00 |
| Rewrite | 8 | 10.0 | 6.5 | **1.70x** | 1.00 | 2.57 |
| Extraction | 8 | 12.1 | 9.0 | 1.39x | 0.77 | 1.86 |
| Knowledge QA | 8 | 11.1 | 8.5 | 1.39x | 0.67 | 2.17 |
| Coding | 10 | 10.8 | 8.2 | 1.38x | 0.83 | 2.00 |
| Email writing | 8 | 13.2 | 10.1 | 1.34x | 0.79 | 1.88 |
| Classification | 10 | 13.9 | 11.2 | 1.33x | 1.07 | 2.33 |
| Creative writing | 10 | 13.8 | 10.6 | 1.32x | 1.00 | 2.22 |
| Multi-step | 10 | 19.1 | 15.1 | 1.30x | 0.89 | 2.00 |

Toutes les catégories affichent un ratio moyen supérieur à 1.0. Les 4 meilleures catégories (résumé, traduction, prompts système, conversion) dépassent 2.0x.

---

## Les 4 optimisations v0.1 → v0.2

### 1. Espace au lieu de `·`

Le point médian `·` coûtait 1 token supplémentaire par usage en tiktoken. En le remplaçant par l'espace (qui est gratuit car il sépare déjà les tokens BPE), on économise 1 token par composition.

```
v0.1 : sum tgt·txt lon·tri·nod    → 9 tokens
v0.2 : sum txt lon 3 nod           → 5 tokens (-44%)
```

C'est l'optimisation la plus impactante. Sur les 110 paires, elle représente environ 60% du gain total.

### 2. Suppression de `tgt`

Les cibles (`txt`, `doc`, `src`, `dat`) sont reconnaissables par leur type dans le lexique. Le préfixe `tgt` est redondant.

```
v0.1 : sum tgt·doc    → 4 tokens (sum + tgt + · + doc)
v0.2 : sum doc        → 2 tokens (sum + doc)
```

### 3. Littéral en anglais

Le contenu entre `[ ]` en français coûte plus cher en tokens car les tokenizers sont optimisés pour l'anglais.

```
v0.1 : akt·[excuses retard livraison]    → 8 tokens
v0.2 : [apology delayed shipment]        → 5 tokens
```

### 4. Chiffres directs

Les numériques ULP (`tri`, `pent`, `dec`) sont remplacés par les chiffres quand c'est plus efficace.

```
v0.1 : rank·[1:tri]    → 7 tokens
v0.2 : rank [1:3]      → 5 tokens
```

---

## Cas limites : les 7 paires où ULP reste moins efficace

| ID | Ratio | NL | ULP | Raison |
|---|---|---|---|---|
| qa-04 | 0.67x | 8 | 12 | "Explain blockchain like I'm 5" — ultra-court en EN, littéral `[child age 5]` coûteux |
| ext-04 | 0.77x | 10 | 13 | Pipeline 2 étapes avec littéral — structure `;` + `[ ]` coûteuse |
| email-08 | 0.79x | 11 | 14 | Chaînage + deux littéraux |
| qa-01 | 0.83x | 5 | 6 | "What is quantum computing?" — 5 tokens EN vs 6 en ULP |
| code-07 | 0.83x | 10 | 12 | Deux groupes littéraux `[Python 2] [Python 3]` |
| chain-04 | 0.89x | 16 | 18 | Pipeline 4 étapes — beaucoup de `;` et `[ ]` |
| qa-08 | 0.92x | 11 | 12 | Littéral `[immune response]` pas plus court que la phrase EN |

**Pattern commun** : requêtes courtes en anglais (5-16 tokens) avec du contenu sémantique très spécifique que les morphèmes ne couvrent pas. Le ULP ne prétend pas comprimer les noms propres ou les termes techniques — il comprime la structure et la redondance linguistique autour.

---

## Perspectives

### Ce qui fonctionne

- Les **prompts système** longs et redondants (ratio 2.12x en moyenne, pic à 6.33x)
- Les **résumés** (2.36x) et **traductions** (2.17x) — catégories à forte redondance structurelle
- Les requêtes en **français** et **espagnol** — langues plus redondantes que l'anglais
- Les **conversions de format** (2.00x) — motifs très répétitifs

### Axes d'amélioration pour v1.0

1. **Tokenizer dédié** : un vocabulaire BPE qui encode les expressions ULP comme des tokens uniques (`sum txt` = 1 token) transformerait les ratios
2. **Morphèmes neutres** : des formes n'existant dans aucune langue, optimisées pour la compression
3. **Benchmark sur prompts longs** : les 110 paires actuelles sont courtes (14.5 tokens NL en moyenne). Les vrais prompts système (200-500 tokens) donneraient des ratios plus élevés
4. **Extension du lexique** : ajouter des morphèmes pour les cas récurrents aujourd'hui exprimés en littéral

---

## Fichiers

| Fichier | Description |
|---|---|
| `data/ulp-benchmark-v0.2.json` | Résultats détaillés (110 paires, tokens exacts) |
| `scripts/ulp_benchmark_v02.py` | Script de benchmark (reproductible) |
| `data/ulp-benchmark-v0.1.json` | Résultats v0.1 (pour comparaison) |

---

## Historique

| Version | Date | Ratio global | ULP meilleur | Note |
|---|---|---|---|---|
| v0.1 | Avril 2026 | 0.99x | 38/110 (35%) | Première mesure. Le `·` coûte 1 token. |
| v0.2 | Avril 2026 | **1.50x** | **97/110 (88%)** | Espace, pas de tgt, littéral EN, chiffres directs. |
| v0.2.1 | Juillet 2026 | **1.50x** | **97/110 (88%)** | Lexique corrigé (`ita`→`it`, `ara`→`arb`, `dek`→`dec`). Translation : 2.17x→2.23x. |
| v0.3 | Juillet 2026 | **1.50x** | **97/110 (88%)** | Bijection stricte (`neg`→`not`, `cert` seul). System prompt : 2.12x→2.18x, max 6.00x. |
