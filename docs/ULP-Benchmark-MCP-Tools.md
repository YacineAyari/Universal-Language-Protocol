# ULP Benchmark MCP — Compression des définitions d'outils

## Pourquoi ce benchmark

Un agent connecté à des serveurs MCP (Model Context Protocol) reçoit **à chaque requête** la définition complète de chaque outil actif : nom, description en langage naturel, et schéma JSON des paramètres (chaque paramètre ayant sa propre description en prose). Un agent avec 50 à 100 outils actifs dépense ainsi plusieurs milliers — souvent dizaines de milliers — de tokens de contexte avant même de lire le premier message de l'utilisateur. C'est le même profil de coût que les prompts système : un texte fixe, répété à chaque appel, où toute compression est multipliée par le volume de requêtes.

Ce benchmark mesure ce que le ULP v0.3 peut compresser dans ce registre.

---

## Méthode

- **Corpus** : 10 définitions d'outils synthétiques mais réalistes, calquées sur les serveurs MCP publics courants (GitHub, filesystem, recherche web, Slack, base de données, calendrier). Les vraies descriptions MCP sont souvent *plus* verbeuses — les chiffres ci-dessous sont conservateurs.
- **Ce qui est réécrit en ULP** : la description de l'outil et les descriptions des paramètres.
- **Ce qui ne change pas** : la structure JSON du schéma (clés, types, `required`) — le ULP est une langue, pas un format de sérialisation.
- **Mesure** : tiktoken cl100k_base, sur la définition sérialisée telle qu'un serveur MCP l'injecte.

### Profil MCP : conventions de registre

Les définitions d'outils décrivent des *capacités*, pas des instructions. Le benchmark utilise quatre conventions avec le lexique v0.3 :

| Convention | Sens | Exemple |
|---|---|---|
| `ask [..]` | entrées requises | `ask [title\|head\|base]` |
| `lim [..]` | contraintes / options | `lim [read-only\|timeout 30s]` |
| `rez [..]` | ce que l'outil retourne | `rez [PR number\|URL]` |
| `cond [..]` | comportement conditionnel / erreurs | `cond [missing] rez [error]` |

Exemple complet (outil `read_file`) :

```
NL  : Read the contents of a file from the local filesystem. The path
      must be absolute. Returns the file content as text. Fails with an
      error if the file does not exist or if the path points to a
      directory.                                            (44 tokens)

ULP : pars doc ask [absolute path] ; rez txt ;
      cond [missing|directory] rez [error]                  (21 tokens)
```

---

## Résultats

| Outil | Desc NL→ULP | Params NL→ULP | Déf. complète | Ratio |
|---|---|---|---|---|
| create_pull_request | 55 → 39 | 61 → 30 | 259 → 206 | 1.26x |
| list_issues | 48 → 36 | 47 → 33 | 200 → 171 | 1.17x |
| read_file | 44 → 21 | 26 → 12 | 144 → 106 | 1.36x |
| write_file | 48 → 27 | 16 → 8 | 127 → 96 | 1.32x |
| web_search | 45 → 25 | 15 → 12 | 121 → 97 | 1.25x |
| fetch_url | 34 → 23 | 7 → 3 | 87 → 71 | 1.23x |
| send_message | 41 → 26 | 20 → 7 | 126 → 98 | 1.29x |
| query_database | 38 → 28 | 8 → 6 | 92 → 80 | 1.15x |
| create_event | 42 → 29 | 31 → 21 | 168 → 145 | 1.16x |
| get_weather | 34 → 26 | 18 → 14 | 112 → 99 | 1.13x |

| Métrique | Valeur |
|---|---|
| Descriptions seules (prose) | 429 → 280 tokens, **1.53x** |
| Définitions complètes (prose + schéma JSON) | 1 436 → 1 169 tokens |
| Ratio global | **1.23x** |
| Économie | **18.6%** |
| Moyenne par outil | 144 → 117 tokens |

### La leçon principale : le plafond structurel

Sur la **prose** (descriptions d'outil + descriptions de paramètres), le ULP retrouve son ratio habituel : **1.53x** — exactement le ratio global du benchmark v0.2 sur les prompts. Mais dans une définition MCP, la prose ne représente qu'environ **60% des tokens** ; le reste est le squelette JSON du schéma (clés, types, accolades, `required`), que le ULP ne touche pas. Loi d'Amdahl : comprimer 60% du texte à 1.53x donne 1.23x au total.

Le levier pour aller plus loin n'est donc pas linguistique mais structurel : un format de schéma compact (ou des morphèmes de schéma dédiés) serait nécessaire pour dépasser ~1.3x sur des définitions complètes.

---

## Extrapolation : effet sur le contexte d'un agent

Contexte consommé par les définitions d'outils **à chaque requête** :

| N outils actifs | NL | ULP | Économisé/requête |
|---|---|---|---|
| 10 | 1 436 | 1 169 | 267 |
| 25 | 3 590 | 2 922 | 668 |
| 50 | 7 180 | 5 845 | 1 335 |
| **83** | **11 919** | **9 703** | **2 216** |
| 100 | 14 360 | 11 690 | 2 670 |

À 83 outils (un agent réel richement outillé), le ULP économiserait **~2 200 tokens par requête** sur ce corpus conservateur. Les définitions réelles étant souvent 2 à 4 fois plus verbeuses (les serveurs MCP de production embarquent des consignes d'usage, des exemples, des avertissements), l'économie absolue réelle serait proportionnellement plus grande — c'est la prose qui grossit, pas le schéma, donc le ratio s'améliore aussi avec la verbosité.

---

## Limites (honnêtes)

1. **La compréhension n'est pas testée** — et l'enjeu est plus élevé que pour les prompts : une description d'outil mal comprise produit de *mauvais appels d'outils*, pas juste une réponse approximative. Aucun agent ne devrait utiliser des définitions ULP sans test de fidélité préalable (zero-shot ou fine-tuning, Phase 3).
2. **Corpus synthétique** — 10 définitions rédigées pour ce benchmark, calquées sur les patterns publics. Un benchmark v2 devrait mesurer un vrai serveur MCP open-source (ex. github-mcp-server).
3. **Le registre API manque au lexique** — `ask`/`lim`/`rez`/`cond` sont des réemplois approximatifs. Des morphèmes dédiés (`req`, `opt`, `ret`, `err`, `in`, `out`…) formeraient un vrai « profil MCP » du lexique ; à valider 1-token double forme pour une v0.4.
4. **Le schéma JSON est le plafond** — voir ci-dessus. La compression des définitions complètes ne dépassera pas ~1.3x sans toucher au format de schéma lui-même.

---

## Fichiers

| Fichier | Description |
|---|---|
| `scripts/ulp_benchmark_mcp.py` | Script de benchmark (reproductible) |
| `data/ulp-benchmark-mcp.json` | Résultats détaillés (10 outils, tokens exacts) |

---

## Historique

| Version | Date | Résultat | Note |
|---|---|---|---|
| v1 | Juillet 2026 | 1.23x global, 1.53x sur la prose | Lexique v0.3, corpus synthétique 10 outils. |
