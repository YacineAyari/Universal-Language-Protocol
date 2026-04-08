"""
ULP v0.2 — Optimisation du séparateur et des expressions
=========================================================
Teste différentes stratégies de séparation pour réduire
le surcoût de la ponctuation ULP.

Prérequis : pip install tiktoken
Usage : python ulp_optimize.py
"""

import json
try:
    import tiktoken
    enc = tiktoken.get_encoding("cl100k_base")
except ImportError:
    print("ERREUR : pip install tiktoken")
    exit(1)

def tk(text):
    return len(enc.encode(text))

def tk_detail(text):
    tokens = enc.encode(text)
    decoded = [enc.decode([t]) for t in tokens]
    return len(tokens), tokens, decoded

# ============================================
# TEST 1 : Quel séparateur coûte le moins ?
# ============================================
print("=" * 70)
print("TEST 1 : COÛT DES SÉPARATEURS")
print("=" * 70)

separators = {
    "· (point médian)": "·",
    ". (point)": ".",
    "- (tiret)": "-",
    "_ (underscore)": "_",
    ": (deux-points)": ":",
    "/ (slash)": "/",
    "~ (tilde)": "~",
    "aucun (concaténation)": "",
}

test_pairs = [
    ("tgt", "txt"),
    ("ton", "pro"),
    ("eval", "emo"),
    ("imag", "rol"),
    ("fmt", "json"),
    ("lon", "short"),
    ("lang", "eng"),
]

print(f"\n  {'Séparateur':25s} │ {'Tokens moy':>10s} │ {'Surcoût vs concat':>17s} │ Détail (tgt_txt)")
print(f"  {'─'*25}─┼─{'─'*10}─┼─{'─'*17}─┼─{'─'*30}")

base_cost = 0  # Coût de la concaténation pure

for sep_name, sep_char in separators.items():
    total = 0
    for a, b in test_pairs:
        expr = f"{a}{sep_char}{b}"
        total += tk(expr)
    avg = total / len(test_pairs)
    
    # Détail pour tgt_txt
    test_expr = f"tgt{sep_char}txt"
    n, ids, decoded = tk_detail(test_expr)
    detail = " + ".join(f"'{d}'" for d in decoded)
    
    if sep_char == "":
        base_cost = avg
        overhead = "baseline"
    else:
        overhead = f"+{avg - base_cost:.1f} tokens"
    
    print(f"  {sep_name:25s} │ {avg:9.1f}  │ {overhead:>17s} │ {n}tk: {detail}")

# ============================================
# TEST 2 : Composition vs espaces
# ============================================
print(f"\n{'=' * 70}")
print("TEST 2 : COMPOSITION (·) vs ESPACE vs CONCATÉNATION")
print("=" * 70)

expressions = [
    {
        "desc": "Cible texte",
        "v01": "tgt·txt",
        "space": "tgt txt",
        "concat": "tgttxt",
        "minimal": "txt",
    },
    {
        "desc": "Ton professionnel",
        "v01": "ton·pro",
        "space": "ton pro",
        "concat": "tonpro",
        "minimal": "pro",
    },
    {
        "desc": "Analyse sentiment",
        "v01": "eval·emo",
        "space": "eval emo",
        "concat": "evalemo",
        "minimal": "eval emo",
    },
    {
        "desc": "Format JSON",
        "v01": "fmt·json",
        "space": "fmt json",
        "concat": "fmtjson",
        "minimal": "json",
    },
    {
        "desc": "Longueur courte",
        "v01": "lon·short",
        "space": "lon short",
        "concat": "lonshort",
        "minimal": "short",
    },
    {
        "desc": "Langue anglaise",
        "v01": "lang·eng",
        "space": "lang eng",
        "concat": "langeng",
        "minimal": "eng",
    },
    {
        "desc": "Expert juridique",
        "v01": "rol·exp·jur",
        "space": "rol exp jur",
        "concat": "rolexpjur",
        "minimal": "exp jur",
    },
    {
        "desc": "Persona expert dev",
        "v01": "imag·rol·exp·dev",
        "space": "imag rol exp dev",
        "concat": "imagrolexpdev",
        "minimal": "imag exp dev",
    },
]

print(f"\n  {'Expression':20s} │ {'v0.1 (·)':>8s} │ {'Espace':>8s} │ {'Concat':>8s} │ {'Minimal':>8s}")
print(f"  {'─'*20}─┼─{'─'*8}─┼─{'─'*8}─┼─{'─'*8}─┼─{'─'*8}")

for e in expressions:
    t01 = tk(e["v01"])
    tsp = tk(e["space"])
    tco = tk(e["concat"])
    tmi = tk(e["minimal"])
    print(f"  {e['desc']:20s} │ {t01:7d}  │ {tsp:7d}  │ {tco:7d}  │ {tmi:7d} ")

# ============================================
# TEST 3 : Expressions complètes optimisées
# ============================================
print(f"\n{'=' * 70}")
print("TEST 3 : EXPRESSIONS COMPLÈTES — v0.1 vs OPTIMISÉES")
print("=" * 70)

# Stratégies d'optimisation :
# 1. Supprimer tgt· quand le type est évident (txt, src, doc, dat)
# 2. Remplacer · par espace quand c'est type+valeur
# 3. Garder · seulement pour action+spécialiseur sémantique
# 4. Littéral en anglais quand possible

optimized_pairs = [
    {
        "desc": "Résume ce texte en 3 points clés",
        "natural": "Résume ce texte en 3 points clés",
        "v01": "sum tgt·txt lon·tri·nod",
        "v02": "sum txt lon tri nod",
    },
    {
        "desc": "Give me a TLDR in one paragraph",
        "natural": "Give me a TLDR of this article in one paragraph",
        "v01": "sum tgt·txt lon·par",
        "v02": "sum txt lon par",
    },
    {
        "desc": "Résumé détaillé document 50 pages",
        "natural": "Fais-moi un résumé détaillé de ce document de 50 pages",
        "v01": "sum tgt·doc lon·det",
        "v02": "sum doc det",
    },
    {
        "desc": "Traduis en anglais",
        "natural": "Traduis ce texte en anglais",
        "v01": "trad·eng tgt·txt",
        "v02": "trad eng txt",
    },
    {
        "desc": "FR→EN formel",
        "natural": "Translate the following from French to English, keep the formal tone",
        "v01": "trad·fra·eng tgt·txt ton·form",
        "v02": "trad fra eng txt form",
    },
    {
        "desc": "Sentiment pos/neg/neu",
        "natural": "Analyse le sentiment de ce texte et classe-le en positif, négatif ou neutre",
        "v01": "eval·emo tgt·txt cls·[pos|neg|neu]",
        "v02": "eval emo txt cls [pos|neg|neu]",
    },
    {
        "desc": "Expert juridique FR (prompt sys)",
        "natural": "Tu es un assistant spécialisé en droit français. Réponds de manière précise et cite tes sources. Si tu n'es pas sûr, dis-le clairement. Ne donne jamais de conseil juridique définitif. Réponds en français. Utilise un ton professionnel.",
        "v01": "imag·rol·exp·jur·fra ton·pro cert·exp neg·def lang·fra",
        "v02": "imag exp jur fra pro cert exp neg def fra",
    },
    {
        "desc": "Pipeline résumé→traduis→formate",
        "natural": "Lis ce document, résume-le en 5 points, puis traduis le résumé en anglais",
        "v01": "pars tgt·doc ; sum lon·pent·nod ; trad·eng",
        "v02": "pars doc ; sum lon pent nod ; trad eng",
    },
    {
        "desc": "Email pro relance",
        "natural": "Écris un email professionnel pour relancer mon client sur le paiement",
        "v01": "gen·email ton·pro tgt·[client relance paiement]",
        "v02": "gen email pro [client payment reminder]",
    },
    {
        "desc": "Blockchain pour enfant",
        "natural": "Explain blockchain like I'm 5",
        "v01": "ask·[blockchain] pub·[enfant 5 ans]",
        "v02": "ask [blockchain] pub [child age 5]",
    },
    {
        "desc": "Poème océan coucher de soleil",
        "natural": "Write a poem about the ocean at sunset",
        "v01": "gen·[poème océan coucher de soleil]",
        "v02": "gen [poem ocean sunset]",
    },
    {
        "desc": "Excuses client livraison",
        "natural": "Draft an apology email to a customer for a delayed shipment",
        "v01": "gen·email ton·pro pol akt·[excuses retard livraison] tgt·[client]",
        "v02": "gen email pro pol [apology delayed shipment customer]",
    },
    {
        "desc": "Code Python tri dicts",
        "natural": "Write a Python function that sorts a list of dictionaries by a given key",
        "v01": "impl·src [Python fonction tri dicts par clé]",
        "v02": "impl src [Python sort dicts by key]",
    },
    {
        "desc": "Extract emails from text",
        "natural": "Extract all email addresses from this text",
        "v01": "ext·[email] tgt·txt",
        "v02": "ext [email] txt",
    },
    {
        "desc": "Compare TCP vs UDP",
        "natural": "Explain the difference between TCP and UDP",
        "v01": "cmp·[TCP|UDP]",
        "v02": "cmp [TCP|UDP]",
    },
    {
        "desc": "Multi-step: read, extract, rank, format",
        "natural": "Take this meeting transcript, extract action items, assign priorities, format as a table",
        "v01": "pars tgt·txt ; ext·[action items] ; rank·[1:tri] ; fmt·tbl",
        "v02": "pars txt ; ext [action items] ; rank [1:3] ; fmt tbl",
    },
    {
        "desc": "Simplifie texte juridique",
        "natural": "Simplifie ce texte juridique pour que n'importe qui puisse comprendre",
        "v01": "simp tgt·txt pub·[grand public]",
        "v02": "simp txt pub [general public]",
    },
    {
        "desc": "Convert JSON to CSV",
        "natural": "Convert this JSON to CSV",
        "v01": "conv·json·csv tgt·dat",
        "v02": "conv json csv dat",
    },
    {
        "desc": "Coding assistant persona",
        "natural": "You are a helpful coding assistant. Always provide code examples. Use Python unless specified otherwise. Include comments in the code.",
        "v01": "imag·rol·exp·dev impl·src lang·[Python] fmt·[code commenté] cond·[ambigu] ask",
        "v02": "imag exp dev impl src [Python] fmt [commented code] cond [ambiguous] ask",
    },
    {
        "desc": "Analyse + condition",
        "natural": "Analyze the sentiment. If negative, explain why and suggest improvements.",
        "v01": "eval·emo tgt·txt ; cond rez·neg gen·rap·[pourquoi] ; gen·[améliorations]",
        "v02": "eval emo txt ; cond neg gen rap [why] ; gen [improvements]",
    },
]

print(f"\n  {'Description':35s} │ {'NL':>4s} │ {'v0.1':>4s} │ {'v0.2':>4s} │ {'Gain v0.1':>9s} │ {'Gain v0.2':>9s}")
print(f"  {'─'*35}─┼─{'─'*4}─┼─{'─'*4}─┼─{'─'*4}─┼─{'─'*9}─┼─{'─'*9}")

total_nl = 0
total_v01 = 0
total_v02 = 0

for p in optimized_pairs:
    t_nl = tk(p["natural"])
    t_v01 = tk(p["v01"])
    t_v02 = tk(p["v02"])
    
    ratio_v01 = t_nl / t_v01 if t_v01 > 0 else 0
    ratio_v02 = t_nl / t_v02 if t_v02 > 0 else 0
    
    gain_v01 = f"{ratio_v01:.2f}x"
    gain_v02 = f"{ratio_v02:.2f}x"
    
    if ratio_v01 < 1:
        gain_v01 = f"  {ratio_v01:.2f}x"
    if ratio_v02 < 1:
        gain_v02 = f"  {ratio_v02:.2f}x"
    
    total_nl += t_nl
    total_v01 += t_v01
    total_v02 += t_v02
    
    print(f"  {p['desc']:35s} │ {t_nl:3d}  │ {t_v01:3d}  │ {t_v02:3d}  │ {gain_v01:>9s} │ {gain_v02:>9s}")

print(f"  {'─'*35}─┼─{'─'*4}─┼─{'─'*4}─┼─{'─'*4}─┼─{'─'*9}─┼─{'─'*9}")
r01 = total_nl / total_v01 if total_v01 > 0 else 0
r02 = total_nl / total_v02 if total_v02 > 0 else 0
print(f"  {'TOTAL':35s} │ {total_nl:3d}  │ {total_v01:3d}  │ {total_v02:3d}  │ {r01:8.2f}x │ {r02:8.2f}x")

improvement = (1 - total_v02/total_v01) * 100 if total_v01 > 0 else 0
print(f"\n  Amélioration v0.2 vs v0.1 : {improvement:.1f}% de tokens en moins")
print(f"  Ratio global v0.2 vs langage naturel : {r02:.2f}x")

# ============================================
# RÉSUMÉ DES CHANGEMENTS v0.1 → v0.2
# ============================================
print(f"\n{'=' * 70}")
print("CHANGEMENTS PROPOSÉS v0.1 → v0.2")
print("=" * 70)
print("""
  1. SÉPARATEUR · → ESPACE
     Le · est remplacé par l'espace pour les compositions type·valeur.
     Le · est conservé UNIQUEMENT pour les compositions sémantiques
     intra-mot si un tokenizer dédié est disponible (futur).
     
  2. tgt· SUPPRIMÉ
     Les cibles (txt, doc, src, dat) sont reconnaissables par leur type.
     "sum tgt·txt" → "sum txt" (économie : 2 tokens par occurrence)
     
  3. LITTÉRAL EN ANGLAIS
     Le contenu entre [ ] est écrit en anglais pour profiter de
     l'optimisation du tokenizer.
     "[excuses retard livraison]" → "[apology delayed shipment]"
     
  4. NOMBRES DIRECTS
     Les numériques ULP (tri, pent, dek) sont remplacés par les
     chiffres quand c'est plus efficace : rank·[1:tri] → rank [1:3]
""")

# Sauvegarder
output = {
    "total_expressions_tested": len(optimized_pairs),
    "total_tokens_natural": total_nl,
    "total_tokens_v01": total_v01,
    "total_tokens_v02": total_v02,
    "ratio_v01": round(r01, 2),
    "ratio_v02": round(r02, 2),
    "improvement_v02_vs_v01_pct": round(improvement, 1),
    "pairs": [
        {
            "desc": p["desc"],
            "natural": p["natural"],
            "v01": p["v01"],
            "v02": p["v02"],
            "tokens_natural": tk(p["natural"]),
            "tokens_v01": tk(p["v01"]),
            "tokens_v02": tk(p["v02"]),
        }
        for p in optimized_pairs
    ]
}

with open("ulp-optimization-v02.json", "w", encoding="utf-8") as f:
    json.dump(output, f, ensure_ascii=False, indent=2)

print(f"✓ Résultats sauvegardés dans ulp-optimization-v02.json")
