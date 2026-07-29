# ULP Benchmark v0.1 — Résultats réels (tiktoken cl100k_base)

## Contexte

Ce document présente les résultats du **premier benchmark réel** du ULP v0.1, mesuré avec tiktoken cl100k_base (tokenizer GPT-4). Les 110 paires (langue naturelle → ULP) ont été passées dans le tokenizer pour obtenir des comptes de tokens exacts — pas des estimations.

**Ces résultats remplacent toutes les estimations précédentes** qui figuraient dans le whitepaper et les documents de travail. Les estimations étaient significativement optimistes.

---

## Résultats globaux

| Métrique | Valeur |
|---|---|
| Paires testées | 110 |
| Tokens NL total | 1 600 |
| Tokens ULP total | 1 621 |
| Ratio global | **0.99x** |
| Économie globale | **-1.3%** (ULP coûte légèrement plus) |
| Ratio médian | 0.96x |
| Meilleur ratio | 2.86x (prompt système FR, sys-01) |
| Pire ratio | 0.52x (email EN, email-03) |

### Répartition

| Résultat | Paires | Part |
|---|---|---|
| ULP meilleur (ratio > 1.0) | 38 | 35% |
| Égal (ratio = 1.0) | 16 | 14% |
| ULP pire (ratio < 1.0) | 56 | 51% |

**Conclusion brute** : dans sa forme v0.1, le ULP ne comprime pas mieux que le langage naturel sur la majorité des requêtes courtes. Le gain n'apparaît que sur les prompts longs et redondants.

---

## Résultats par catégorie

| Catégorie | N | NL moy | ULP moy | Ratio moy | Min | Max |
|---|---|---|---|---|---|---|
| Summarization | 10 | 13.4 | 10.6 | **1.37x** | 0.83 | 2.71 |
| System prompt | 10 | 31.9 | 27.4 | **1.24x** | 0.70 | 2.86 |
| Translation | 10 | 12.6 | 12.1 | 1.09x | 0.54 | 1.89 |
| Conversion | 8 | 9.1 | 9.0 | 1.08x | 0.62 | 1.57 |
| Coding | 10 | 10.8 | 10.6 | 1.02x | 0.62 | 1.29 |
| Knowledge QA | 8 | 11.1 | 12.1 | 0.97x | 0.53 | 1.50 |
| Classification | 10 | 13.9 | 15.0 | 0.95x | 0.79 | 1.25 |
| Multi-step | 10 | 19.1 | 20.7 | 0.95x | 0.70 | 1.47 |
| Rewrite | 8 | 10.0 | 11.1 | 0.94x | 0.60 | 1.80 |
| Creative writing | 10 | 13.8 | 15.3 | 0.93x | 0.57 | 1.67 |
| Extraction | 8 | 12.1 | 13.8 | 0.91x | 0.59 | 1.08 |
| Email writing | 8 | 13.2 | 17.0 | **0.78x** | 0.52 | 1.00 |

### Observations

- **Seules 2 catégories sur 12 montrent un gain net** : les résumés (1.37x) et les prompts système (1.24x).
- **Les prompts système restent le meilleur cas d'usage** avec le meilleur ratio individuel (2.86x sur sys-01).
- **Les emails sont le pire cas** (0.78x en moyenne) — le contenu littéral entre crochets coûte plus que la phrase anglaise originale.

---

## Diagnostic : pourquoi le ULP v0.1 ne comprime pas

### Problème 1 : le séparateur `·` est un token à part entière

Le point médian `·` (Unicode U+00B7) est tokenisé comme un token séparé par tiktoken. Chaque composition `morphème·morphème` coûte donc **3 tokens** au lieu des 2 espérés.

```
Expression       Tokens espérés    Tokens réels
tgt·txt          2 (tgt + txt)     3 (tgt + · + txt)
ton·pro          2                 3
eval·emo         2                 3
```

**Impact** : chaque `·` dans l'expression ajoute 1 token de surcoût. Une expression avec 4 compositions comme `imag·rol·exp·jur·fra` coûte 4 tokens de plus que prévu.

### Problème 2 : le contenu littéral `[ ]` est tokenisé en français

Quand l'expression ULP contient du littéral entre crochets, ce contenu est du langage naturel — souvent en français — qui coûte plus cher en tokens que l'anglais.

```
ULP: ask·[blockchain] pub·[enfant 5 ans]     → 15 tokens
EN:  Explain blockchain like I'm 5             → 8 tokens
```

Le contenu `[enfant 5 ans]` est tokenisé comme du français (5 tokens) alors que "like I'm 5" ne coûte que 4 tokens en anglais.

### Problème 3 : les requêtes courtes en anglais sont déjà très efficaces

Le tokenizer cl100k_base est optimisé pour l'anglais. Les requêtes courtes comme "Write a poem about the ocean at sunset" (8 tokens) sont extrêmement difficiles à battre car chaque mot anglais courant est déjà un token unique.

Le ULP ne peut gagner sur ces cas que si ses morphèmes sont plus compacts que les mots anglais — ce qui n'est pas le cas en v0.1 puisque les morphèmes sont eux-mêmes des fragments anglais.

### Problème 4 : les crochets `[ ]` et le `;` coûtent des tokens

Chaque symbole de ponctuation ULP (`[`, `]`, `;`, `·`) est tokenisé comme 1 token. Sur une expression courte de 5 morphèmes, 3-4 tokens de ponctuation représentent un surcoût de 60-80%.

---

## Où le ULP v0.1 gagne (et pourquoi)

Les 10 meilleures paires :

| ID | Ratio | NL tk | ULP tk | Raison du gain |
|---|---|---|---|---|
| sys-01 | 2.86x | 60 | 21 | Prompt FR très long et redondant |
| sum-03 | 2.71x | 19 | 7 | Phrase FR longue → 4 morphèmes courts |
| sys-05 | 2.05x | 43 | 21 | Prompt FR long avec persona |
| trad-07 | 1.89x | 17 | 9 | Phrase ES → ULP élimine la conjugaison |
| rew-06 | 1.80x | 18 | 10 | Phrase FR longue et redondante |
| sum-10 | 1.71x | 12 | 7 | EN → ULP supprime "and format the" |
| crea-04 | 1.67x | 20 | 12 | FR long → ULP compact |
| sum-02 | 1.57x | 11 | 7 | EN → ULP supprime "Give me a" |
| conv-05 | 1.57x | 11 | 7 | EN → ULP supprime "Restructure this...as a" |
| qa-05 | 1.50x | 12 | 8 | EN → ULP supprime "What are the main differences between" |

**Pattern clair** : le ULP gagne quand il élimine de la redondance linguistique (articles, prépositions, formules) et que le contenu sémantique est capturé par les morphèmes sans littéral.

---

## Plan d'optimisation pour v0.2

### Optimisation 1 : éliminer le coût du séparateur `·`

**Option A** — Utiliser un caractère qui fait partie du token précédent/suivant dans BPE. Tester des alternatives : `-`, `_`, ou simplement la concaténation directe (`tgttxt` au lieu de `tgt·txt`).

**Option B** — Avec un tokenizer dédié, le `·` ne coûterait rien car la séquence `tgt·txt` serait un seul token.

**Option C** — Réduire les compositions en les pré-fusionnant : au lieu de `tgt·txt` (3 tokens), utiliser un morphème unique `tx` ou `inp` pour "texte fourni en entrée".

### Optimisation 2 : minimiser le contenu littéral

Le contenu entre `[ ]` est le talon d'Achille du ULP v0.1. Solutions :

- Étendre le lexique avec plus de morphèmes spécifiques pour réduire le besoin de littéral. Au lieu de `pub·[enfant 5 ans]`, avoir un morphème `kid` = public jeune.
- Utiliser l'anglais dans le littéral plutôt que le français (le tokenizer est optimisé pour l'anglais).
- Réduire les descriptions littérales au minimum : `akt·[urgence]` → `urg·hi`.

### Optimisation 3 : fusionner les patterns les plus fréquents

Les combinaisons les plus courantes devraient devenir des morphèmes uniques :

```
tgt·txt  (48 occurrences) → peut-être juste "txt" suffit en contexte
ton·pro  (fréquent)       → morphème unique "tpro" ou utiliser "pro" directement
fmt·tbl  (fréquent)       → morphème unique "table"
```

### Optimisation 4 : benchmarker sur des prompts plus longs

Le corpus de benchmark actuel utilise des requêtes relativement courtes (moyenne 14.5 tokens NL). Les vrais prompts du monde réel — surtout les prompts système — font souvent 200-500 tokens. C'est là que le ULP a le plus de potentiel et c'est ce que le prochain benchmark doit mesurer.

---

## Conclusion

Le benchmark v0.1 est un résultat honnête et nécessaire. Il montre que :

1. **Les estimations manuelles surévaluaient la compression de 2-3x.** C'est une leçon importante : toujours mesurer avec le vrai tokenizer.

2. **Le ULP v0.1 gagne sur les prompts longs et redondants** (FR/ES > EN, prompts système > requêtes courtes) mais **perd sur les requêtes courtes en anglais** à cause du surcoût de la ponctuation et du littéral.

3. **Le potentiel reste réel** : le meilleur ratio est 2.86x sur un prompt système, et le problème principal (le coût du `·`) est un problème de tokenizer, pas de conception linguistique. Un tokenizer dédié ou adapté résoudrait ce problème.

4. **L'optimisation v0.2 doit se concentrer sur** : réduire le coût du séparateur `·`, minimiser le littéral, et benchmarker sur des prompts plus longs et réalistes.

---

## Fichiers

| Fichier | Description |
|---|---|
| `data/ulp-benchmark-v0.1.json` | Résultats détaillés (110 paires avec tokens exacts) |
| `scripts/ulp_benchmark_100.py` | Script de benchmark (reproductible) |

---

## Historique

| Version | Date | Résultat | Note |
|---|---|---|---|
| v0.1 | Avril 2026 | 0.99x global | Première mesure réelle. Identifie le coût du `·` comme problème principal. |
