# ULP Lexique v0.3 — Spécification complète

## Changements v0.2.1 → v0.3

Trois changements pour restaurer la bijection stricte (1 morphème = 1 concept) et compléter les langues :

1. **`neg` → `not`** (structure, négation). L'ancien `neg` entrait en collision de surface avec le label de sentiment `neg` utilisé dans les énumérations `[pos|neg|neu]`. Le renommage est neutre en tokens (`not` = 1 token seul et espacé). Règle clarifiée : le contenu entre crochets est un **espace de noms littéral** — `neg` dans `[pos|neg|neu]` est un label verbatim, jamais un morphème.
2. **`cert` seul remplace `cert exp`**. L'exemple phare utilisait `exp` avec deux sens (« expert » et « expliciter ») dans la même expression, en contradiction avec la bijection. Convention v0.3 : `cert` seul signifie « expliciter le niveau de certitude / signaler l'incertitude ». `exp` ne signifie plus que « expert ». Bonus : 1 token économisé par prompt système.
3. **`zh` (中文) et `ja` (日本語) ajoutés**. La validation en contexte (v0.2.1) a révélé que ces formes passent le test 1-token seul et espacé — contrairement à ce que la Phase 1.2 avait conclu avec `zho`/`jpn`/`zhn`/`jap`. Le lexique couvre désormais **12 langues**.
4. **Morphèmes du benchmark formalisés**. Le benchmark utilisait 4 morphèmes nus jamais définis dans le lexique : `nod` (point/item, unité de comptage), `emo` (émotion/sentiment), `email` (type de document), `def` (définitif). Tous passent la validation 1-token double forme et sont désormais officiels. `jargon`, utilisé dans les exemples de la grammaire, **échoue** (2 tokens) : conformément à la règle des crochets, il s'écrit en littéral `not [jargon]`.

Le lexique passe de 78 à **84 morphèmes**.

## Changements v0.2 → v0.2.1

La validation initiale ne testait chaque morphème que sous sa forme isolée (`encode("morph")`). Or dans une expression ULP réelle, tout morphème en position 2+ est précédé d'un espace, que BPE fusionne dans le token : la forme qui compte est `encode(" morph")`. Trois morphèmes passaient isolés mais coûtaient **2 tokens en contexte** — ils sont remplacés :

| Ancien | Nouveau | Type | Note |
|---|---|---|---|
| `ita` | `it` | language | Code ISO 639-1 de l'italien |
| `ara` | `arb` | language | Code ISO 639-3 de l'arabe standard |
| `dek` | `dec` | numeric | *déca*, cohérent avec `tri`/`pent` |

La règle de validation devient : **1 token seul ET 1 token précédé d'un espace**. Tous les morphèmes du lexique passent les deux tests (voir `data/ulp-lexicon-v0.3.json`, champs `tiktoken_ids` et `tiktoken_ids_spaced`).

## Changements v0.1 → v0.2

- **L'espace remplace `·`** : `ton·pro` → `ton pro` ou simplement `pro` en contexte
- **`tgt` supprimé** : `tgt·txt` → `txt` directement
- **Littéral en anglais** : `[excuses retard]` → `[apology delay]`
- **Chiffres directs** : `lon tri nod` ou `lon 3 nod` — les deux sont valides

Le lexique compte **84 morphèmes** (depuis v0.3), tous à **1 token BPE** (tiktoken cl100k_base), seuls comme précédés d'un espace. Les token IDs listés ci-dessous sont ceux de la forme isolée.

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

## 2. Domaines (9 morphèmes)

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
| `emo` | 6868 | Émotion / sentiment | `eval emo txt cls [pos\|neg\|neu]` |

---

## 3. Formats de sortie (12 morphèmes)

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
| `email` | 2386 | Email (type de document) | `gen email pro` |
| `nod` | 35666 | Point / item (unité de comptage) | `lon 3 nod`, `sum txt lon 5 nod` |

---

## 4. Langues (12 morphèmes)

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
| `zh` | 24752 | Chinois | `trad zh txt` |
| `ja` | 5697 | Japonais | `trad ja txt` |

**Note v0.3** : le chinois et le japonais, absents depuis la Phase 1.2 (`zho`/`jpn` échouaient), sont couverts par `zh` et `ja` — découverts lors du passage à la validation en contexte, ils font 1 token seuls comme espacés.

---

## 5. Types de modificateurs (6 morphèmes)

| Morphème | Token ID | Signification | Usage v0.2 |
|---|---|---|---|
| `ton` | 783 | Ton / registre | Optionnel si le mod_value est non ambigu |
| `lon` | 12490 | Longueur | `lon 3 nod`, `lon par`, `lon [500w]` |
| `lang` | 5317 | Langue cible | `lang fra` ou `fra` directement après `trad` |
| `urg` | 5673 | Urgence | `urg [hi]` |
| `cert` | 12525 | Certitude | `cert` seul = expliciter le niveau de certitude (v0.3) |
| `pub` | 9780 | Public cible | `pub [child 5]`, `pub [beginner]` |

**Note v0.2** : les types peuvent souvent être omis quand le contexte est clair. `pro` seul est compris comme ton professionnel. `short` seul comme longueur courte. Le type explicite (`ton pro`, `lon short`) reste valide pour la clarté.

---

## 6. Valeurs de modificateurs (10 morphèmes)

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
| `def` | 755 | Définitif | `not def` (pas de réponse définitive) |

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
| `cond` | 1321 | Condition | `cond [neg] gen rap [why]` |
| `not` | 1962 | Négation | `not jargon`, `not [diagnosis]` |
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

## 10. Tableau récapitulatif (84 morphèmes)

| # | Morphème | ID | Type | Signification |
|---|---|---|---|---|
| 1 | `gen` | 4469 | action | write, generate, create |
| 2 | `impl` | 6517 | action | implement, build, code |
| 3 | `imag` | 29116 | action | imagine, act as, roleplay |
| 4 | `rank` | 13430 | action | rate, rank, score |
| 5 | `fmt` | 12784 | action | format, structure |
| 6 | `list` | 1638 | action | list, enumerate |
| 7 | `pars` | 73480 | action | parse, read |
| 8 | `eval` | 14504 | action | analyze, evaluate, review |
| 9 | `test` | 1985 | action | test |
| 10 | `valid` | 1930 | action | validate, verify, check |
| 11 | `optim` | 19680 | action | optimize, improve |
| 12 | `ext` | 428 | action | extract, pull, get, find |
| 13 | `cls` | 18565 | action | classify, categorize, tag |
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
| 28 | `emo` | 6868 | domain | emotion, sentiment |
| 29 | `tbl` | 18555 | fmt_value | table |
| 30 | `json` | 2285 | fmt_value | JSON |
| 31 | `md` | 2329 | fmt_value | markdown |
| 32 | `csv` | 18596 | fmt_value | CSV |
| 33 | `html` | 1580 | fmt_value | HTML |
| 34 | `bul` | 16501 | fmt_value | bullet points |
| 35 | `par` | 1768 | fmt_value | paragraph |
| 36 | `step` | 9710 | fmt_value | step by step |
| 37 | `rap` | 4714 | fmt_value | report |
| 38 | `nar` | 52757 | fmt_value | narrative/story |
| 39 | `email` | 2386 | fmt_value | email (document type) |
| 40 | `nod` | 35666 | fmt_value | point, item, node (count unit) |
| 41 | `kor` | 41817 | language | 한국어 |
| 42 | `zh` | 24752 | language | Chinese / 中文 |
| 43 | `ja` | 5697 | language | Japanese / 日本語 |
| 44 | `eng` | 833 | language | English |
| 45 | `fra` | 43389 | language | Français |
| 46 | `esp` | 25632 | language | Español |
| 47 | `por` | 4406 | language | Português |
| 48 | `it` | 275 | language | Italiano |
| 49 | `rus` | 20962 | language | Русский |
| 50 | `arb` | 76370 | language | العربية |
| 51 | `hin` | 42657 | language | हिन्दी |
| 52 | `ger` | 1414 | language | German / Deutsch |
| 53 | `ton` | 783 | mod_type | tone/register |
| 54 | `lon` | 12490 | mod_type | length |
| 55 | `lang` | 5317 | mod_type | target language |
| 56 | `urg` | 5673 | mod_type | urgency |
| 57 | `cert` | 12525 | mod_type | certainty level |
| 58 | `pub` | 9780 | mod_type | target audience |
| 59 | `pro` | 782 | mod_value | professional |
| 60 | `inf` | 13885 | mod_value | informal |
| 61 | `det` | 19842 | mod_value | detailed |
| 62 | `form` | 630 | mod_value | formal |
| 63 | `tech` | 18261 | mod_value | technical |
| 64 | `ami` | 10830 | mod_value | friendly |
| 65 | `short` | 8846 | mod_value | short, brief |
| 66 | `fun` | 12158 | mod_value | humorous, funny |
| 67 | `pol` | 10097 | mod_value | polite |
| 68 | `def` | 755 | mod_value | definitive |
| 69 | `tri` | 23254 | numeric | 3 |
| 70 | `pent` | 46225 | numeric | 5 |
| 71 | `dec` | 8332 | numeric | 10 |
| 72 | `not` | 1962 | structure | negation |
| 73 | `rez` | 23577 | structure | result |
| 74 | `prev` | 10084 | structure | previous |
| 75 | `akt` | 10114 | structure | action/task |
| 76 | `lim` | 4763 | structure | limit/constraint |
| 77 | `ask` | 1091 | structure | question |
| 78 | `cond` | 1321 | structure | condition / if |
| 79 | `txt` | 8754 | target | input text |
| 80 | `dat` | 6036 | target | data |
| 81 | `usr` | 7208 | target | user |
| 82 | `doc` | 5349 | target | document |
| 83 | `tgt` | 86326 | target | target (generic) |
| 84 | `src` | 3632 | target | source code |

---

## 11. Historique

| Version | Date | Morphèmes | Changements |
|---|---|---|---|
| v0.1 | Avril 2026 | 78 | Version initiale. Séparateur `·`. Ratio 0.99x. |
| v0.2 | Avril 2026 | 78 | Espace remplace `·`, `tgt` supprimé, littéral EN, chiffres directs. Ratio **1.50x**. |
| v0.2.1 | Juillet 2026 | 78 | Validation en contexte (`" morph"` = 1 token). `ita`→`it`, `ara`→`arb`, `dek`→`dec`. |
| v0.3 | Juillet 2026 | 84 | Bijection stricte : `neg`→`not`, `cert` seul remplace `cert exp`. Ajout `zh`/`ja` (12 langues) et formalisation de `nod`/`emo`/`email`/`def`. |
