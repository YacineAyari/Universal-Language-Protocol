# ULP Lexique v0.2 — Spécification complète

## Changements v0.2 → v0.2.1

La validation initiale ne testait chaque morphème que sous sa forme isolée (`encode("morph")`). Or dans une expression ULP réelle, tout morphème en position 2+ est précédé d'un espace, que BPE fusionne dans le token : la forme qui compte est `encode(" morph")`. Trois morphèmes passaient isolés mais coûtaient **2 tokens en contexte** — ils sont remplacés :

| Ancien | Nouveau | Type | Note |
|---|---|---|---|
| `ita` | `it` | language | Code ISO 639-1 de l'italien |
| `ara` | `arb` | language | Code ISO 639-3 de l'arabe standard |
| `dek` | `dec` | numeric | *déca*, cohérent avec `tri`/`pent` |

La règle de validation devient : **1 token seul ET 1 token précédé d'un espace**. Les 78 morphèmes du lexique passent désormais les deux tests (voir `data/ulp-lexicon-v0.2.json`, champs `tiktoken_ids` et `tiktoken_ids_spaced`).

## Changements v0.1 → v0.2

- **L'espace remplace `·`** : `ton·pro` → `ton pro` ou simplement `pro` en contexte
- **`tgt` supprimé** : `tgt·txt` → `txt` directement
- **Littéral en anglais** : `[excuses retard]` → `[apology delay]`
- **Chiffres directs** : `lon tri nod` ou `lon 3 nod` — les deux sont valides

Le lexique reste à **78 morphèmes**, tous à **1 token BPE** (tiktoken cl100k_base), seuls comme précédés d'un espace. Les token IDs listés ci-dessous sont ceux de la forme isolée.

---

## 1. Actions (19 morphèmes)

Position 1 dans l'expression ULP. Le cœur du langage.

| # | Morphème | Token ID | Couvre | Fréquence corpus |
|---|---|---|---|---|
| 1 | `gen` | 4469 | write, generate, create, compose, draft | 57 001 |
| 2 | `ext` | 428 | extract, pull, get, find, identify | 25 981 |
| 3 | `impl` | 6517 | implement, build, code, develop | 25 960 |
| 4 | `imag` | 29116 | imagine, act as, roleplay | 25 247 |
| 5 | `rank` | 13430 | rate, rank, score | 19 412 |
| 6 | `fmt` | 12784 | format, structure | 14 947 |
| 7 | `eval` | 14504 | analyze, evaluate, review | 5 991 |
| 8 | `list` | 1638 | list, enumerate | 10 907 |
| 9 | `cls` | 18565 | classify, categorize, tag | 9 257 |
| 10 | `pars` | 73480 | parse, read | 8 003 |
| 11 | `test` | 1985 | test | 5 624 |
| 12 | `valid` | 1930 | validate, verify, check | 3 371 |
| 13 | `optim` | 19680 | optimize, improve | 3 245 |
| 14 | `sum` | 1264 | summarize, recap, condense | 2 773 |
| 15 | `conv` | 12296 | convert, transform | 2 545 |
| 16 | `rew` | 4361 | rewrite, rephrase, refactor | 2 464 |
| 17 | `trad` | 48126 | translate | 1 680 |
| 18 | `cmp` | 7441 | compare, contrast | 1 588 |
| 19 | `simp` | 21514 | simplify | 241 |

### Exemples v0.2

```
gen txt                        → générer du texte
gen nar sci short              → écrire une histoire de SF courte
gen email pro                  → rédiger un email professionnel
sum txt lon 3 nod              → résumer en 3 points
sum doc det                    → résumé détaillé du document
trad eng txt                   → traduire le texte en anglais
trad fra eng doc form          → traduire FR→EN le document, ton formel
eval emo txt cls [pos|neg|neu] → analyse de sentiment
ext [dates|names] txt          → extraire dates et noms
impl src [REST API Node.js]    → implémenter une API
cls [spam|ham] txt             → classer spam/non-spam
fmt tbl md dat                 → formater en tableau markdown
conv json csv dat              → convertir JSON en CSV
rew txt simp                   → réécrire en simplifiant
cmp [TCP|UDP]                  → comparer TCP et UDP
```

---

## 2. Domaines (8 morphèmes)

Qualifient le contexte thématique. Suivent `exp` pour les personas.

| Morphème | Token ID | Signification | Exemple v0.2 |
|---|---|---|---|
| `rol` | 1098 | Rôle / persona | `imag rol exp jur` |
| `exp` | 4683 | Expert | `imag exp dev` |
| `jur` | 87977 | Juridique / legal | `imag exp jur fra` |
| `med` | 2106 | Médical | `imag exp med` |
| `fin` | 5589 | Finance | `imag exp fin` |
| `edu` | 56201 | Éducation | `imag exp edu [maths]` |
| `sci` | 54927 | Science | `gen nar sci` |
| `dev` | 3667 | Développement / tech | `imag exp dev` |

---

## 3. Formats de sortie (10 morphèmes)

| Morphème | Token ID | Signification | Exemple v0.2 |
|---|---|---|---|
| `tbl` | 18555 | Tableau | `fmt tbl`, `fmt tbl md` |
| `json` | 2285 | JSON | `fmt json` |
| `md` | 2329 | Markdown | `fmt md`, `fmt tbl md` |
| `csv` | 18596 | CSV | `fmt csv`, `conv json csv` |
| `html` | 1580 | HTML | `fmt html` |
| `bul` | 16501 | Bullet points | `fmt bul` |
| `par` | 1768 | Paragraphe | `lon par` |
| `step` | 9710 | Étape par étape | `fmt step` |
| `rap` | 4714 | Rapport | `gen rap`, `fmt rap` |
| `nar` | 52757 | Narration / histoire | `gen nar`, `gen nar sci` |

---

## 4. Langues (10 morphèmes)

| Morphème | Token ID | Langue | Exemple v0.2 |
|---|---|---|---|
| `eng` | 833 | Anglais | `trad eng txt` |
| `fra` | 43389 | Français | `lang fra` |
| `esp` | 25632 | Espagnol | `trad esp txt` |
| `ger` | 1414 | Allemand | `trad ger txt` |
| `it` | 275 | Italien | `trad it txt` |
| `por` | 4406 | Portugais | `trad por txt` |
| `rus` | 20962 | Russe | `lang rus` |
| `arb` | 76370 | Arabe | `lang arb` |
| `hin` | 42657 | Hindi | `lang hin` |
| `kor` | 41817 | Coréen | `trad kor txt` |

**Manquantes** : chinois, japonais (pas d'alternative 1-token trouvée). Prévues pour v1.0 avec tokenizer dédié.

---

## 5. Types de modificateurs (6 morphèmes)

| Morphème | Token ID | Signification | Usage v0.2 |
|---|---|---|---|
| `ton` | 783 | Ton / registre | Optionnel si le mod_value est non ambigu |
| `lon` | 12490 | Longueur | `lon 3 nod`, `lon par`, `lon [500w]` |
| `lang` | 5317 | Langue cible | `lang fra` ou `fra` directement après `trad` |
| `urg` | 5673 | Urgence | `urg [hi]` |
| `cert` | 12525 | Certitude | `cert exp` (expliciter l'incertitude) |
| `pub` | 9780 | Public cible | `pub [child 5]`, `pub [beginner]` |

**Note v0.2** : les types peuvent souvent être omis quand le contexte est clair. `pro` seul est compris comme ton professionnel. `short` seul comme longueur courte. Le type explicite (`ton pro`, `lon short`) reste valide pour la clarté.

---

## 6. Valeurs de modificateurs (9 morphèmes)

| Morphème | Token ID | Signification | Usage v0.2 |
|---|---|---|---|
| `pro` | 782 | Professionnel | `gen email pro` |
| `inf` | 13885 | Informel | `rew txt inf` |
| `form` | 630 | Formel | `trad eng txt form` |
| `tech` | 18261 | Technique | `trad doc tech` |
| `ami` | 10830 | Amical / friendly | `imag exp edu ami` |
| `fun` | 12158 | Humoristique | `gen [speech] fun` |
| `pol` | 10097 | Poli | `gen email pol` |
| `det` | 19842 | Détaillé | `sum doc det` |
| `short` | 8846 | Court / bref | `gen rap short` |

---

## 7. Numériques (3 morphèmes + chiffres directs)

| Morphème | Token ID | Valeur | Note v0.2 |
|---|---|---|---|
| `tri` | 23254 | 3 | Valide, mais `3` est souvent plus efficace |
| `pent` | 46225 | 5 | Valide, mais `5` est souvent plus efficace |
| `dec` | 8332 | 10 | Valide, mais `10` est souvent plus efficace |

**Règle v0.2** : utiliser le chiffre direct quand il est plus court en tokens. `lon 3 nod` vs `lon tri nod` — les deux sont valides, le plus court gagne.

---

## 8. Structures (7 morphèmes)

| Morphème | Token ID | Signification | Exemple v0.2 |
|---|---|---|---|
| `ask` | 1091 | Question | `ask [quantum computing]` |
| `cond` | 1321 | Condition | `cond neg gen rap [why]` |
| `neg` | 29875 | Négation | `neg jargon`, `neg [diagnosis]` |
| `rez` | 23577 | Résultat | Référence au résultat d'une étape |
| `prev` | 10084 | Précédent | Implicite après `;` |
| `akt` | 10114 | Action / tâche | `akt [safety]`, `akt [perf]` |
| `lim` | 4763 | Limite / contrainte | `lim [legal precision]` |

---

## 9. Cibles (6 morphèmes)

| Morphème | Token ID | Signification | Usage v0.2 |
|---|---|---|---|
| `tgt` | 86326 | Cible générique | Rarement nécessaire, les types suffisent |
| `txt` | 8754 | Texte fourni | `sum txt`, `eval emo txt` |
| `dat` | 6036 | Données | `eval dat`, `conv json csv dat` |
| `doc` | 5349 | Document | `pars doc`, `sum doc` |
| `src` | 3632 | Code source | `eval src`, `optim src` |
| `usr` | 7208 | Utilisateur | `pub usr` |

**Changement v0.2** : `tgt` n'est plus nécessaire comme préfixe. `txt`, `doc`, `src`, `dat` s'utilisent seuls après l'action.

---

## 10. Tableau récapitulatif (78 morphèmes)

| # | Morphème | ID | Type | Signification |
|---|---|---|---|---|
| 1 | `gen` | 4469 | action | write, generate, create |
| 2 | `ext` | 428 | action | extract, pull, get, find |
| 3 | `impl` | 6517 | action | implement, build, code |
| 4 | `imag` | 29116 | action | imagine, act as, roleplay |
| 5 | `rank` | 13430 | action | rate, rank, score |
| 6 | `fmt` | 12784 | action | format, structure |
| 7 | `eval` | 14504 | action | analyze, evaluate, review |
| 8 | `list` | 1638 | action | list, enumerate |
| 9 | `cls` | 18565 | action | classify, categorize, tag |
| 10 | `pars` | 73480 | action | parse, read |
| 11 | `test` | 1985 | action | test |
| 12 | `valid` | 1930 | action | validate, verify, check |
| 13 | `optim` | 19680 | action | optimize, improve |
| 14 | `sum` | 1264 | action | summarize, recap |
| 15 | `conv` | 12296 | action | convert, transform |
| 16 | `rew` | 4361 | action | rewrite, rephrase, refactor |
| 17 | `trad` | 48126 | action | translate |
| 18 | `cmp` | 7441 | action | compare, contrast |
| 19 | `simp` | 21514 | action | simplify |
| 20 | `rol` | 1098 | domain | role/persona |
| 21 | `exp` | 4683 | domain | expert |
| 22 | `jur` | 87977 | domain | legal/juridique |
| 23 | `med` | 2106 | domain | medical |
| 24 | `fin` | 5589 | domain | finance |
| 25 | `edu` | 56201 | domain | education |
| 26 | `sci` | 54927 | domain | science |
| 27 | `dev` | 3667 | domain | development/tech |
| 28 | `tbl` | 18555 | fmt_value | table |
| 29 | `json` | 2285 | fmt_value | JSON |
| 30 | `md` | 2329 | fmt_value | markdown |
| 31 | `csv` | 18596 | fmt_value | CSV |
| 32 | `html` | 1580 | fmt_value | HTML |
| 33 | `bul` | 16501 | fmt_value | bullet points |
| 34 | `par` | 1768 | fmt_value | paragraph |
| 35 | `step` | 9710 | fmt_value | step by step |
| 36 | `rap` | 4714 | fmt_value | report |
| 37 | `nar` | 52757 | fmt_value | narrative/story |
| 38 | `eng` | 833 | language | English |
| 39 | `fra` | 43389 | language | Français |
| 40 | `esp` | 25632 | language | Español |
| 41 | `ger` | 1414 | language | Deutsch |
| 42 | `it` | 275 | language | Italiano |
| 43 | `por` | 4406 | language | Português |
| 44 | `rus` | 20962 | language | Русский |
| 45 | `arb` | 76370 | language | العربية |
| 46 | `hin` | 42657 | language | हिन्दी |
| 47 | `kor` | 41817 | language | 한국어 |
| 48 | `ton` | 783 | mod_type | tone/register |
| 49 | `lon` | 12490 | mod_type | length |
| 50 | `lang` | 5317 | mod_type | target language |
| 51 | `urg` | 5673 | mod_type | urgency |
| 52 | `cert` | 12525 | mod_type | certainty level |
| 53 | `pub` | 9780 | mod_type | target audience |
| 54 | `pro` | 782 | mod_value | professional |
| 55 | `inf` | 13885 | mod_value | informal |
| 56 | `form` | 630 | mod_value | formal |
| 57 | `tech` | 18261 | mod_value | technical |
| 58 | `ami` | 10830 | mod_value | friendly |
| 59 | `fun` | 12158 | mod_value | humorous/funny |
| 60 | `pol` | 10097 | mod_value | polite |
| 61 | `det` | 19842 | mod_value | detailed |
| 62 | `short` | 8846 | mod_value | short/brief |
| 63 | `tri` | 23254 | numeric | 3 |
| 64 | `pent` | 46225 | numeric | 5 |
| 65 | `dec` | 8332 | numeric | 10 |
| 66 | `ask` | 1091 | structure | question |
| 67 | `cond` | 1321 | structure | condition/if |
| 68 | `neg` | 29875 | structure | negation |
| 69 | `rez` | 23577 | structure | result |
| 70 | `prev` | 10084 | structure | previous |
| 71 | `akt` | 10114 | structure | action/task |
| 72 | `lim` | 4763 | structure | limit/constraint |
| 73 | `tgt` | 86326 | target | target (generic) |
| 74 | `txt` | 8754 | target | input text |
| 75 | `dat` | 6036 | target | data |
| 76 | `doc` | 5349 | target | document |
| 77 | `src` | 3632 | target | source code |
| 78 | `usr` | 7208 | target | user |

---

## 11. Historique

| Version | Date | Morphèmes | Changements |
|---|---|---|---|
| v0.1 | Avril 2026 | 78 | Version initiale. Séparateur `·`. Ratio 0.99x. |
| v0.2 | Avril 2026 | 78 | Espace remplace `·`, `tgt` supprimé, littéral EN, chiffres directs. Ratio **1.50x**. |
| v0.2.1 | Juillet 2026 | 78 | Validation en contexte (`" morph"` = 1 token). `ita`→`it`, `ara`→`arb`, `dek`→`dec`. |
