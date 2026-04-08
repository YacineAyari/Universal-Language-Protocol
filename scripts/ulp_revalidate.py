"""
ULP Phase 1.2 — Re-validation des 19 morphèmes remplacés
=========================================================
Teste les alternatives proposées contre tiktoken cl100k_base.

Prérequis : pip install tiktoken
Usage : python ulp_revalidate.py
"""

import json

try:
    import tiktoken
    enc = tiktoken.get_encoding("cl100k_base")
except ImportError:
    print("ERREUR : pip install tiktoken")
    exit(1)

# Les 19 remplacements à tester
# Format : (ancien, nouveau, type, signification)
replacements = [
    # Actions
    ("ekstr", "ext",   "action",    "extract, pull, get, find"),
    ("ekspl", "xpl",   "action",    "explain, describe, clarify"),
    ("klas",  "cls",   "action",    "classify, categorize, tag"),
    ("synth", "sum",   "action",    "summarize, recap"),
    ("konv",  "conv",  "action",    "convert, transform"),
    ("refor", "rew",   "action",    "rewrite, rephrase, refactor"),
    ("morf",  "trad",  "action",    "translate"),
    ("komp",  "cmp",   "action",    "compare, contrast"),
    ("simpl", "simp",  "action",    "simplify"),
    # Modifier values
    ("brev",  "short", "mod_value", "short, brief"),
    ("humor", "fun",   "mod_value", "humorous, funny"),
    ("poli",  "pol",   "mod_value", "polite"),
    # Structures
    ("qer",   "ask",   "structure", "question"),
    ("kond",  "cond",  "structure", "condition / if"),
    # Targets
    ("cib",   "tgt",   "target",    "target (generic)"),
    ("kod",   "src",   "target",    "source code"),
    # Languages
    ("deu",   "ger",   "language",  "German / Deutsch"),
    ("zho",   "zhn",   "language",  "Chinese / 中文"),
    ("jpn",   "jap",   "language",  "Japanese / 日本語"),
]

# Si le premier choix échoue, alternatives à tester
fallbacks = {
    "ext":   ["exr", "xtr", "xt"],
    "xpl":   ["exl", "xp", "desc"],
    "cls":   ["clf", "tag", "cat"],
    "sum":   ["syn", "recap", "sm"],
    "conv":  ["cvt", "cnv", "trn"],
    "rew":   ["rwr", "rph", "rw"],
    "trad":  ["trn", "xlat", "trl"],
    "cmp":   ["comp", "diff", "vs"],
    "simp":  ["smp", "ez", "sim"],
    "short": ["brv", "sht", "sh"],
    "fun":   ["hum", "lol", "wit"],
    "pol":   ["nice", "crt", "gnt"],
    "ask":   ["que", "inq", "req"],
    "cond":  ["iff", "when", "cnd"],
    "tgt":   ["obj", "aim", "at"],
    "src":   ["cod", "prog", "bin"],
    "ger":   ["deu", "de", "dch"],
    "zhn":   ["chn", "zh", "chi"],
    "jap":   ["jp", "jpn", "ja"],
}

print("=" * 70)
print("ULP PHASE 1.2 — RE-VALIDATION DES MORPHÈMES REMPLACÉS")
print("=" * 70)
print(f"Tokenizer : cl100k_base (tiktoken)")
print(f"Contrainte : strictement 1 token par morphème")
print()

results = {}
all_pass = True

for old, new, mtype, meaning in replacements:
    tokens = enc.encode(new)
    tk_count = len(tokens)
    passed = tk_count == 1
    
    status = "✓" if passed else "✗"
    if not passed:
        all_pass = False
    
    print(f"  {status} {old:8s} → {new:8s} │ {tk_count} token(s) │ ids: {str(tokens):20s} │ {meaning}")
    
    results[new] = {
        "replaces": old,
        "type": mtype,
        "means": meaning,
        "tiktoken_tokens": tk_count,
        "tiktoken_ids": tokens,
        "passed": passed,
    }
    
    # Si échec, tester les fallbacks
    if not passed:
        print(f"         ↳ Fallbacks :")
        for fb in fallbacks.get(new, []):
            fb_tokens = enc.encode(fb)
            fb_count = len(fb_tokens)
            fb_status = "✓" if fb_count == 1 else "✗"
            print(f"           {fb_status} {fb:8s} │ {fb_count} token(s) │ ids: {fb_tokens}")

print()
print("─" * 70)

if all_pass:
    print("★ TOUS les remplacements passent la contrainte 1 token !")
    print("  Le lexique v0.1 peut être formalisé avec ces morphèmes.")
else:
    fails = [new for new, r in results.items() if not r["passed"]]
    print(f"⚠ {len(fails)} remplacement(s) échouent encore : {', '.join(fails)}")
    print("  Utilisez les fallbacks validés ci-dessus.")

# Sauvegarder
with open("ulp-revalidation.json", "w", encoding="utf-8") as f:
    json.dump(results, f, ensure_ascii=False, indent=2)

print(f"\n✓ Résultats sauvegardés dans ulp-revalidation.json")

# Générer le lexique final consolidé si tout passe
print()
print("=" * 70)
print("LEXIQUE CONSOLIDÉ (à copier dans le lexique v0.1 si tout passe)")
print("=" * 70)

# Charger les résultats de la validation précédente si disponible
try:
    with open("ulp-tokenizer-validation.json", "r") as f:
        prev = json.load(f)
    prev_results = prev["results"]
except:
    prev_results = {}

# Fusionner : garder les morphèmes qui passaient, remplacer ceux qui échouaient
final_lexicon = {}

for morph, data in prev_results.items():
    if data["passed"]:
        final_lexicon[morph] = {
            "tiktoken_tokens": data["tiktoken_tokens"],
            "tiktoken_ids": data["tiktoken_ids"],
            "type": data["type"],
            "means": data["means"],
        }

# Ajouter les remplacements
for new, data in results.items():
    if data["passed"]:
        final_lexicon[new] = {
            "tiktoken_tokens": data["tiktoken_tokens"],
            "tiktoken_ids": data["tiktoken_ids"],
            "type": data["type"],
            "means": data["means"],
            "replaces": data["replaces"],
        }

print(f"\n  Morphèmes finaux validés : {len(final_lexicon)}")
print()

# Afficher par type
for mtype in ["action", "mod_type", "mod_value", "fmt_value", "target", 
              "structure", "numeric", "domain", "language"]:
    items = [(m, d) for m, d in sorted(final_lexicon.items()) if d["type"] == mtype]
    if items:
        print(f"  [{mtype.upper()}]")
        for morph, data in items:
            replaced = f" (← {data['replaces']})" if data.get('replaces') else ""
            print(f"    {morph:8s} │ 1 tk │ id: {str(data['tiktoken_ids']):12s} │ {data['means']}{replaced}")
        print()

# Sauvegarder le lexique consolidé
with open("ulp-lexicon-v0.1.json", "w", encoding="utf-8") as f:
    json.dump(final_lexicon, f, ensure_ascii=False, indent=2)

print(f"✓ Lexique v0.1 sauvegardé dans ulp-lexicon-v0.1.json")
