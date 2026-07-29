# ULP Grammaire v0.3 — Spécification formelle

## Changements v0.1 → v0.2

La v0.2 intègre les résultats du benchmark réel (tiktoken cl100k_base). Quatre optimisations majeures :

1. **L'espace remplace `·`** pour les compositions type+valeur. Le `·` coûtait 1 token supplémentaire par usage. L'espace est gratuit car il sépare déjà les tokens BPE.
2. **Le préfixe `tgt` est supprimé.** Les cibles (`txt`, `doc`, `src`, `dat`) sont reconnaissables par leur type sans préfixe.
3. **Le contenu littéral dans `[ ]` est écrit en anglais** pour profiter de l'optimisation du tokenizer.
4. **Les chiffres directs remplacent les numériques ULP** quand c'est plus efficace : `3` au lieu de `tri`.

**Impact mesuré** : ratio global passe de 0.99x (v0.1) à **1.50x** (v0.2). ULP bat le langage naturel dans 97/110 cas (88%).

---

## Principes fondateurs

La grammaire ULP repose sur 5 principes non négociables :

1. **Déterminisme** — une expression ULP a un et un seul sens possible.
2. **Ordre fixe** — la position d'un morphème dans l'expression détermine son rôle.
3. **Compositionnalité** — le sens d'une expression se déduit de ses composants.
4. **Économie** — tout ce qui est inférable du contexte est omis.
5. **Régularité** — aucune exception, aucune irrégularité.

---

## 1. Structure d'une expression ULP

### 1.1 Forme canonique

```
ACTION [CIBLE] [MODIFICATEURS] [CONTRAINTES]
```

Les crochets indiquent les éléments optionnels. Seule l'ACTION est obligatoire.

Exemples :

| ULP | Signification | Éléments |
|---|---|---|
| `gen` | Génère (quoi que ce soit) | ACTION seule |
| `gen txt` | Génère du texte | ACTION + CIBLE |
| `gen txt pro` | Génère du texte, ton professionnel | ACTION + CIBLE + MODIF |
| `gen txt pro short` | Génère du texte, ton pro, court | ACTION + CIBLE + 2 MODIFS |
| `gen txt pro short not [jargon]` | …sans jargon | ACTION + CIBLE + MODIFS + CONTRAINTE |

### 1.2 Ordre des éléments

L'ordre est **strict et invariable** :

```
Position 1 : ACTION         (obligatoire — que faire ?)
Position 2 : CIBLE          (optionnel — sur quoi ?)
Position 3+: MODIFICATEURS  (optionnels — comment ?)
Dernier    : CONTRAINTES    (optionnel — quoi éviter ?)
```

Les MODIFICATEURS entre eux n'ont pas d'ordre imposé : `pro short` et `short pro` sont équivalents. Par convention, on privilégie l'ordre : format → ton → longueur → langue → autres.

---

## 2. Juxtaposition par espace

### 2.1 Rôle

L'espace est le seul séparateur entre morphèmes dans une instruction ULP. Il remplace le `·` de la v0.1.

### 2.2 Désambiguïsation

L'IA interprète chaque morphème selon son **type** dans le lexique. Il n'y a pas d'ambiguïté car chaque morphème appartient à une seule catégorie :

```
gen txt pro short
│   │   │   │
│   │   │   └─ mod_value (longueur)
│   │   └─ mod_value (ton)
│   └─ target (texte fourni)
└─ action (générer)
```

Le contexte suffit. `pro` est toujours un modificateur de ton, jamais une action. `txt` est toujours une cible, jamais un modificateur. Il n'y a pas de collision car le lexique ULP respecte la bijection forme-sens (1 morphème = 1 concept, 1 concept = 1 morphème).

### 2.3 Quand l'espace ne suffit pas

Pour les compositions sémantiques où la relation entre morphèmes est ambiguë, on utilise les **crochets** `[ ]` :

```
gen [poem ocean sunset]           → le contenu est un groupe sémantique
eval emo txt cls [pos|neg|neu]    → les options sont un groupe
ext [dates|names|locations] txt   → l'énumération est un groupe
```

---

## 3. Groupes : les crochets `[ ]`

### 3.1 Rôle

Les crochets délimitent un **groupe** : énumération d'options, intervalle, ou contenu littéral.

### 3.2 Trois usages

**Usage 1 — Énumération (avec `|`) :**

```
cls [pos|neg|neu]              → classer parmi ces options
ext [email|phone|name]         → extraire ces éléments
cls [critical|major|minor]     → classer par sévérité
```

**Usage 2 — Intervalle (avec `:`) :**

```
rank [0:1]                     → noter entre 0 et 1
rank [1:10]                    → noter entre 1 et 10
```

**Usage 3 — Contenu littéral (échappement vers langage naturel) :**

```
gen [poem ocean sunset]
impl src [Python sort dicts by key]
ask [quantum computing]
```

Tout ce qui est entre crochets est du **contenu verbatim** transmis tel quel à l'IA, sans interprétation ULP. C'est le mécanisme d'échappement.

**Espace de noms distinct (v0.3)** : les crochets forment un espace de noms littéral, sans aucune interprétation morphémique. Dans `cls [pos|neg|neu]`, `neg` est un label verbatim (l'abréviation anglaise de *negative*), pas un morphème ULP — aucune collision possible avec le lexique. C'est aussi pour éliminer toute confusion de surface que le morphème de négation s'appelle `not` depuis la v0.3.

**Règle importante** : le contenu littéral est écrit en **anglais** pour profiter de l'optimisation du tokenizer. `[excuses retard livraison]` (5 tokens) → `[apology delayed shipment]` (4 tokens).

### 3.3 Règle de non-imbrication

Les crochets **ne s'imbriquent pas**. `[a [b] c]` est invalide.

---

## 4. Alternance : le séparateur `|`

### 4.1 Rôle

Le pipe `|` sépare les options dans une énumération ou un choix.

### 4.2 Règle

Le `|` ne s'utilise **qu'à l'intérieur de crochets** `[ ]`. En dehors de crochets, il est invalide.

```
cls [spam|ham] txt             → classer comme spam ou non
ext [dates|names|locations]    → extraire ces 3 types
akt [strengths|improvements]   → sur ces aspects
```

---

## 5. Chaînage : le séparateur `;`

### 5.1 Rôle

Le point-virgule `;` sépare des **instructions séquentielles**. Chaque instruction après un `;` opère sur le résultat de la précédente, comme un pipe Unix.

### 5.2 Sémantique

```
sum txt ; trad eng ; fmt tbl
```

Se lit : "résume le texte → traduis en anglais → formate en tableau".

La cible implicite après `;` est le résultat de l'instruction précédente. Il est inutile de le spécifier.

### 5.3 Exemples

```
Instruction simple :
  sum txt lon 3 nod

Chaîne de 2 :
  sum txt ; trad eng

Chaîne de 3 :
  pars doc ; ext [dates|names|locations] ; fmt tbl

Pipeline complet :
  eval emo txt cls [pos|neg|neu] rank [0:1] ;
  cond [neg] gen rap [why] ;
  fmt json
```

### 5.4 Règle

Chaque bloc séparé par `;` est une expression ULP complète qui respecte l'ordre ACTION [CIBLE] [MODIFS]. Le `;` ne peut pas apparaître à l'intérieur de crochets `[ ]`.

---

## 6. Structures spéciales

### 6.1 Conditions (`cond`)

Le morphème `cond` introduit une condition. Quand la condition porte sur un label issu d'une classification, le label est référencé entre crochets (espace de noms littéral) :

```
cond [neg] gen rap [why]       → si classé négatif, générer un rapport expliquant pourquoi
cond rank<0.5 gen [suggestions]  → si le score < 0.5, générer des suggestions
```

### 6.2 Négation (`not`)

Le morphème `not` (v0.3, remplace `neg`) s'attache à n'importe quel concept pour l'inverser. Il se place dans la zone des contraintes (fin d'expression) :

```
not [jargon]                   → pas de jargon
not [diagnosis]                → ne pas diagnostiquer
not simp                       → ne pas simplifier
not def                        → ne pas donner de réponse définitive
```

`not` s'applique à un morphème du lexique (`not simp`, `not def`) ou à un littéral entre crochets (`not [jargon]` — *jargon* fait 2 tokens BPE et ne peut donc pas être un morphème).

### 6.3 Questions (`ask`)

Le morphème `ask` transforme une expression en question :

```
ask [quantum computing]        → qu'est-ce que le quantum computing ?
ask [photosynthesis] simp      → comment fonctionne la photosynthèse ? (simplement)
ask [encryption] tech det      → comment fonctionne le chiffrement ? (technique, détaillé)
```

### 6.4 Persona (`imag`)

Pour définir un rôle/persona. Se place en **début d'expression**, avant l'action :

```
imag exp jur fra pro cert not def lang fra
= "Expert juridique français, ton pro, expliciter l'incertitude, pas de définitif, en français"
```

La v0.2 supprime `rol·` car `imag` suivi de `exp` est non ambigu. Les domaines (`jur`, `med`, `fin`, `edu`, `sci`, `dev`) suivent directement `exp`.

**Convention v0.3** : `cert` seul signifie « expliciter le niveau de certitude / signaler l'incertitude ». L'ancien `cert exp` donnait à `exp` un second sens (« expliciter ») en violation de la bijection — et coûtait 1 token de plus.

---

## 7. Omission contextuelle

### 7.1 Cibles implicites

Les morphèmes de cible (`txt`, `doc`, `src`, `dat`) sont reconnaissables sans préfixe `tgt`. La v0.2 les utilise directement :

```
v0.1 : sum tgt·txt lon·tri·nod
v0.2 : sum txt lon 3 nod
```

Si aucune cible n'est spécifiée, l'IA utilise le contexte (texte fourni dans la conversation, résultat précédent après `;`).

### 7.2 Modificateurs implicites

Certains modificateurs sont inférables du contexte de l'action :

```
gen email pro                  → "email" implique que c'est un email, pas besoin de fmt
trad eng txt                   → "eng" après trad implique la langue cible
```

### 7.3 Nombres directs

Les chiffres peuvent être utilisés directement quand ils sont plus efficaces que les numériques ULP :

```
lon 3 nod                      → 3 points (au lieu de lon tri nod)
rank [1:5]                     → noter de 1 à 5 (au lieu de rank [1:pent])
lon [500w]                     → 500 mots
```

---

## 8. Grammaire formelle (EBNF)

```ebnf
expression     = [persona] instruction { ";" instruction }
persona        = "imag" { morph }

instruction    = action { morph | group }
action         = action_morph
morph          = MORPHEME
group          = "[" content "]"
content        = literal | enum | range
enum           = option { "|" option }
range          = number ":" number
literal        = TEXT

action_morph   = "gen" | "ext" | "impl" | "sum" | "trad" | "eval"
               | "cls" | "fmt" | "list" | "pars" | "rank" | "test"
               | "valid" | "optim" | "conv" | "rew" | "cmp" | "simp"
target_morph   = "txt" | "doc" | "src" | "dat" | "usr"
mod_morph      = "pro" | "inf" | "det" | "form" | "tech" | "ami"
               | "fun" | "pol" | "short" | "lon" | "pub"
lang_morph     = "eng" | "fra" | "esp" | "ger" | "kor" | "por"
               | "it" | "rus" | "arb" | "hin" | "zh" | "ja"
struct_morph   = "ask" | "cond" | "not" | "akt" | "lim" | "cert"
domain_morph   = "jur" | "med" | "fin" | "edu" | "sci" | "dev" | "exp"
fmt_morph      = "json" | "csv" | "md" | "html" | "tbl" | "bul"
               | "par" | "step" | "rap" | "nar"
MORPHEME       = action_morph | target_morph | mod_morph | lang_morph
               | struct_morph | domain_morph | fmt_morph | NUMBER
```

---

## 9. Exemples complets commentés

### 9.1 Commande simple

```
FR : Résume ce texte en 3 points clés
ULP: sum txt lon 3 nod
     │   │   │   │ │
     │   │   │   │ └─ nœuds/points
     │   │   │   └─ quantité : 3
     │   │   └─ longueur
     │   └─ cible : texte
     └─ action : résumer
Tokens FR : 10 │ Tokens ULP : 5 │ Ratio : 2.00x
```

### 9.2 Traduction avec contrainte de ton

```
EN : Translate the following from French to English, keep the formal tone
ULP: trad fra eng txt form
     │    │   │   │   │
     │    │   │   │   └─ ton formel
     │    │   │   └─ cible : texte
     │    │   └─ langue cible : anglais
     │    └─ langue source : français
     └─ action : traduire
Tokens EN : 12 │ Tokens ULP : 5 │ Ratio : 2.40x
```

### 9.3 Prompt système complet

```
FR : Tu es un assistant spécialisé en droit français. Réponds de
     manière précise et cite tes sources. Si tu n'es pas sûr,
     dis-le clairement. Ne donne jamais de conseil juridique
     définitif. Réponds en français. Utilise un ton professionnel.
ULP: imag exp jur fra pro cert not def lang fra
     │    │   │   │   │   │    │   │   │    │
     │    │   │   │   │   │    │   │   │    └─ français
     │    │   │   │   │   │    │   │   └─ langue
     │    │   │   │   │   │    │   └─ définitif
     │    │   │   │   │   │    └─ négation
     │    │   │   │   │   └─ expliciter l'incertitude (v0.3 : cert seul)
     │    │   │   │   └─ professionnel
     │    │   │   └─ français (contexte)
     │    │   └─ juridique
     │    └─ expert
     └─ persona : imaginer un rôle
Tokens FR : 60 │ Tokens ULP : 10 │ Ratio : 6.00x
```

### 9.4 Pipeline multi-étapes

```
FR : Lis ce document, résume-le en 5 points, traduis en anglais
ULP: pars doc ; sum lon 5 nod ; trad eng
     │    │     │   │   │ │     │    │
     │    │     │   │   │ │     │    └─ anglais
     │    │     │   │   │ │     └─ traduire
     │    │     │   │   │ └─ nœuds/points
     │    │     │   │   └─ quantité : 5
     │    │     │   └─ longueur
     │    │     └─ résumer
     │    └─ document
     └─ parser/lire
Tokens FR : 22 │ Tokens ULP : 10 │ Ratio : 2.20x
```

### 9.5 Analyse de sentiment avec classification

```
FR : Analyse le sentiment de ce texte et classe-le en positif, négatif ou neutre
ULP: eval emo txt cls [pos|neg|neu]
Tokens FR : 20 │ Tokens ULP : 12 │ Ratio : 1.67x
```

### 9.6 Email professionnel

```
FR : Écris un email professionnel pour relancer mon client sur le paiement
ULP: gen email pro [client payment reminder]
Tokens FR : 15 │ Tokens ULP : 8 │ Ratio : 1.88x
```

### 9.7 Génération créative

```
FR : Écris un dialogue entre un chat et un chien qui débattent de philosophie
ULP: gen nar [dialogue cat dog philosophy]
Tokens FR : 20 │ Tokens ULP : 9 │ Ratio : 2.22x
```

---

## 10. Set de ponctuation minimal

| Symbole | Nom | Fonction | Coût token |
|---|---|---|---|
| espace | Séparateur | Sépare les morphèmes dans une instruction | 0 (gratuit) |
| `\|` | Alternance | Sépare les options | 1 (dans `[ ]`) |
| `;` | Chaînage | Sépare les instructions séquentielles | 1 |
| `[ ]` | Groupe | Délimite énumération, intervalle ou littéral | 2 (ouverture + fermeture) |

**Changement v0.2** : le `·` (point médian) est **supprimé**. Il coûtait 1 token par usage et n'apportait pas de désambiguïsation nécessaire, les types des morphèmes suffisant à déterminer leur rôle.

---

## 11. Notes de conception

### 11.1 Stratégie tokenizer (v0.2)

Les morphèmes sont conçus pour être encodés comme **1 token BPE** (tiktoken cl100k_base). Beaucoup ressemblent à des fragments anglais — c'est un compromis pragmatique pour les tokenizers existants.

**Règle de validation (v0.2.1)** : un morphème doit faire 1 token **seul** (`encode("morph")`) **et précédé d'un espace** (`encode(" morph")`), car BPE fusionne l'espace dans le token pour tout morphème en position 2+ d'une expression. Trois morphèmes qui échouaient en contexte ont été remplacés : `ita`→`it`, `ara`→`arb`, `dek`→`dec`.

**Stratégie deux temps validée :**
- **v0.1/v0.2** : morphèmes compatibles tokenizers existants (fragments anglais à 1 token BPE)
- **v1.0** : morphèmes neutres (n'existant dans aucune langue) avec tokenizer dédié ou amélioré

### 11.2 Benchmark v0.2

| Métrique | v0.1 | v0.2+ |
|---|---|---|
| Ratio global | 0.99x | **1.50x** |
| Économie | -1.3% | **+33.5%** |
| ULP meilleur | 38/110 | **97/110** |
| ULP pire | 56/110 | **7/110** |
| Meilleur cas | 2.86x | **6.33x** |

### 11.3 Détection native

Le ULP est conçu pour être reconnu nativement par une IA entraînée, sans header ni flag. L'IA détecte le ULP comme elle détecte le français ou l'anglais — par la structure et le vocabulaire.

### 11.4 Extensibilité

Le lexique peut être étendu en ajoutant de nouveaux morphèmes sans modifier la grammaire. Les règles restent identiques.

---

## 12. Historique

| Version | Date | Changement principal |
|---|---|---|
| v0.1 | Avril 2026 | Grammaire initiale avec séparateur `·` |
| v0.2 | Avril 2026 | Espace remplace `·`, suppression `tgt`, littéral EN, ratio 0.99x→1.50x |
| v0.2.1 | Juillet 2026 | Validation tokenizer en contexte : `ita`→`it`, `ara`→`arb`, `dek`→`dec` |
| v0.3 | Juillet 2026 | Bijection stricte : `neg`→`not`, `cert` seul, crochets = espace de noms littéral. Ajout `zh`/`ja`. |
