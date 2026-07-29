"""
ULP Phase 1.2 — Validation des morphèmes candidats contre les tokenizers réels
================================================================================
Ce script teste chaque morphème candidat contre tiktoken (GPT-4) et
optionnellement le tokenizer de Llama 3.

Un morphème est valide s'il fait 1 token dans les DEUX positions où il
apparaît dans une expression ULP réelle :
  - seul / en début d'expression :  encode("morph")
  - après un autre morphème :       encode(" morph")   ← l'espace est fusionné
                                                          dans le token par BPE
La v0.2.1 corrige la validation initiale qui ne testait que la forme isolée
(`ita`, `ara`, `dek` passaient isolés mais coûtaient 2 tokens en contexte).

Prérequis :
    pip install tiktoken
    # Optionnel pour Llama :
    pip install transformers sentencepiece

Usage :
    python ulp_validate_tokenizer.py

Sortie :
    - ulp-tokenizer-validation.json  (résultats détaillés)
    - Rapport console avec recommandations
"""

import json
import sys

# ============================================
# Tester tiktoken (GPT-4 / Claude compatible)
# ============================================
try:
    import tiktoken
    enc_tiktoken = tiktoken.get_encoding("cl100k_base")
    HAS_TIKTOKEN = True
    print("✓ tiktoken (cl100k_base) chargé")
except ImportError:
    print("✗ tiktoken non disponible — pip install tiktoken")
    HAS_TIKTOKEN = False

# ============================================
# Tester le tokenizer Llama 3 (optionnel)
# ============================================
HAS_LLAMA = False
enc_llama = None
try:
    from transformers import AutoTokenizer
    enc_llama = AutoTokenizer.from_pretrained("meta-llama/Meta-Llama-3-8B", use_fast=True)
    HAS_LLAMA = True
    print("✓ Llama 3 tokenizer chargé")
except Exception as e:
    print(f"ℹ Llama 3 tokenizer non disponible ({e})")
    print("  → Ce n'est pas bloquant, tiktoken suffit pour la validation")

# ============================================
# Candidats morphèmes à tester
# ============================================
candidates = {
    # === ACTIONS (21 morphèmes) ===
    "gen":   {"type": "action", "means": "write, generate, create"},
    "ekstr": {"type": "action", "means": "extract, pull, get, find"},
    "impl":  {"type": "action", "means": "implement, build, code"},
    "imag":  {"type": "action", "means": "imagine, act as, roleplay"},
    "rank":  {"type": "action", "means": "rate, rank, score"},
    "fmt":   {"type": "action", "means": "format, structure"},
    "ekspl": {"type": "action", "means": "explain, describe, clarify"},
    "list":  {"type": "action", "means": "list, enumerate"},
    "klas":  {"type": "action", "means": "classify, categorize, tag"},
    "pars":  {"type": "action", "means": "parse, read"},
    "eval":  {"type": "action", "means": "analyze, evaluate, review"},
    "kor":   {"type": "action", "means": "fix, correct, debug"},
    "test":  {"type": "action", "means": "test"},
    "valid": {"type": "action", "means": "validate, verify, check"},
    "optim": {"type": "action", "means": "optimize, improve"},
    "synth": {"type": "action", "means": "summarize, recap"},
    "konv":  {"type": "action", "means": "convert, transform"},
    "refor": {"type": "action", "means": "rewrite, rephrase, refactor"},
    "morf":  {"type": "action", "means": "translate"},
    "komp":  {"type": "action", "means": "compare, contrast"},
    "simpl": {"type": "action", "means": "simplify"},
    
    # === MODIFIER TYPES (6 morphèmes) ===
    "ton":  {"type": "mod_type", "means": "tone/register"},
    "lon":  {"type": "mod_type", "means": "length"},
    "lang": {"type": "mod_type", "means": "target language"},
    "urg":  {"type": "mod_type", "means": "urgency"},
    "cert": {"type": "mod_type", "means": "certainty level"},
    "pub":  {"type": "mod_type", "means": "target audience"},
    
    # === MODIFIER VALUES (10 morphèmes) ===
    "pro":   {"type": "mod_value", "means": "professional"},
    "inf":   {"type": "mod_value", "means": "informal"},
    "brev":  {"type": "mod_value", "means": "short/brief"},
    "det":   {"type": "mod_value", "means": "detailed"},
    "form":  {"type": "mod_value", "means": "formal"},
    "tech":  {"type": "mod_value", "means": "technical"},
    "humor": {"type": "mod_value", "means": "humorous/funny"},
    "ami":   {"type": "mod_value", "means": "friendly"},
    "poli":  {"type": "mod_value", "means": "polite"},
    "simpl": {"type": "mod_value", "means": "simple"},
    
    # === TARGETS (6 morphèmes) ===
    "cib": {"type": "target", "means": "target (generic)"},
    "txt": {"type": "target", "means": "input text"},
    "kod": {"type": "target", "means": "code"},
    "dat": {"type": "target", "means": "data"},
    "usr": {"type": "target", "means": "user"},
    "doc": {"type": "target", "means": "document"},
    
    # === STRUCTURES (7 morphèmes) ===
    "qer":  {"type": "structure", "means": "question"},
    "kond": {"type": "structure", "means": "condition/if"},
    "neg":  {"type": "structure", "means": "negation"},
    "rez":  {"type": "structure", "means": "result"},
    "prev": {"type": "structure", "means": "previous"},
    "akt":  {"type": "structure", "means": "action/task"},
    "lim":  {"type": "structure", "means": "limit/constraint"},
    
    # === FORMAT VALUES (10 morphèmes) ===
    "tbl":  {"type": "fmt_value", "means": "table"},
    "json": {"type": "fmt_value", "means": "JSON"},
    "md":   {"type": "fmt_value", "means": "markdown"},
    "csv":  {"type": "fmt_value", "means": "CSV"},
    "html": {"type": "fmt_value", "means": "HTML"},
    "bul":  {"type": "fmt_value", "means": "bullet points"},
    "par":  {"type": "fmt_value", "means": "paragraph"},
    "step": {"type": "fmt_value", "means": "step by step"},
    "rap":  {"type": "fmt_value", "means": "report"},
    "nar":  {"type": "fmt_value", "means": "narrative/story"},
    
    # === LANGUAGES (12 morphèmes) ===
    "eng": {"type": "language", "means": "English"},
    "fra": {"type": "language", "means": "Français"},
    "esp": {"type": "language", "means": "Español"},
    "deu": {"type": "language", "means": "Deutsch"},
    "zho": {"type": "language", "means": "中文"},
    "jpn": {"type": "language", "means": "日本語"},
    "kor": {"type": "language", "means": "한국어"},
    "por": {"type": "language", "means": "Português"},
    "ita": {"type": "language", "means": "Italiano"},
    "rus": {"type": "language", "means": "Русский"},
    "ara": {"type": "language", "means": "العربية"},
    "hin": {"type": "language", "means": "हिन्दी"},
    
    # === NUMERIC/QUANTIFIERS ===
    "tri":  {"type": "numeric", "means": "3"},
    "pent": {"type": "numeric", "means": "5"},
    "dek":  {"type": "numeric", "means": "10"},
    
    # === DOMAIN/ROLE (pour les personas) ===
    "rol": {"type": "domain", "means": "role/persona"},
    "exp": {"type": "domain", "means": "expert"},
    "jur": {"type": "domain", "means": "legal/juridique"},
    "med": {"type": "domain", "means": "medical"},
    "fin": {"type": "domain", "means": "finance"},
    "edu": {"type": "domain", "means": "education"},
    "sci": {"type": "domain", "means": "science"},
    "dev": {"type": "domain", "means": "development/tech"},
}

# Aussi tester les morphèmes composés (avec le séparateur ·)
composed_tests = [
    "eval·emo",          # analyse de sentiment
    "gen·nar",           # écrire une histoire
    "synth·cib·txt",     # résumer le texte fourni
    "morf·fra·eng",      # traduire français → anglais
    "fmt·json",          # formater en JSON
    "ton·pro",           # ton professionnel
    "lon·brev",          # longueur courte
    "imag·rol·exp·jur",  # roleplay expert juridique
    "ekstr·dat·cib·txt", # extraire données du texte
    "gen·email ton·pro urg·hi",  # générer email pro urgent
    "synth·cib·txt lon·tri·nod ; morf·eng ; fmt·tbl·md",  # résumer 3 points, traduire EN, tableau MD
]

# ============================================
# VALIDATION
# ============================================

print(f"\n{'='*70}")
print("ULP PHASE 1.2 — VALIDATION TOKENIZER")
print(f"{'='*70}")
print(f"\nMorphèmes à tester : {len(candidates)}")
print(f"Expressions composées à tester : {len(composed_tests)}")

results = {}
pass_count = 0
fail_count = 0
fail_list = []

print(f"\n{'─'*70}")
print("1. VALIDATION DES MORPHÈMES INDIVIDUELS")
print(f"{'─'*70}\n")

for morph, info in sorted(candidates.items(), key=lambda x: x[1]["type"]):
    tk_count_tiktoken = None
    tk_ids_tiktoken = None
    tk_count_spaced = None
    tk_ids_spaced = None
    tk_count_llama = None

    if HAS_TIKTOKEN:
        tokens = enc_tiktoken.encode(morph)
        tk_count_tiktoken = len(tokens)
        tk_ids_tiktoken = tokens
        # Forme en contexte : précédé d'un espace (position 2+ dans une expression)
        tokens_spaced = enc_tiktoken.encode(" " + morph)
        tk_count_spaced = len(tokens_spaced)
        tk_ids_spaced = tokens_spaced

    if HAS_LLAMA:
        tokens = enc_llama.encode(morph, add_special_tokens=False)
        tk_count_llama = len(tokens)

    passed = True
    if tk_count_tiktoken and tk_count_tiktoken > 1:
        passed = False
    if tk_count_spaced and tk_count_spaced > 1:
        passed = False

    status = "✓" if passed else "✗"
    if passed:
        pass_count += 1
    else:
        fail_count += 1
        fail_list.append(morph)

    tiktoken_str = f"{tk_count_tiktoken}/{tk_count_spaced} tk (ids: {tk_ids_tiktoken})" if tk_count_tiktoken else "N/A"
    llama_str = f"{tk_count_llama} tk" if tk_count_llama else ""

    print(f"  {status} {morph:8s} │ tiktoken seul/espacé: {tiktoken_str:30s} │ {llama_str:10s} │ {info['type']:12s} │ {info['means']}")

    results[morph] = {
        "type": info["type"],
        "means": info["means"],
        "tiktoken_tokens": tk_count_tiktoken,
        "tiktoken_ids": tk_ids_tiktoken,
        "tiktoken_tokens_spaced": tk_count_spaced,
        "tiktoken_ids_spaced": tk_ids_spaced,
        "llama_tokens": tk_count_llama,
        "passed": passed,
    }

print(f"\n  Résultat : {pass_count} passent / {fail_count} échouent")
if fail_list:
    print(f"  Échecs (>1 token seul ou espacé) : {', '.join(fail_list)}")
    print(f"\n  → Ces morphèmes doivent être raccourcis ou remplacés.")

# ============================================
# ALTERNATIVES POUR LES ÉCHECS
# ============================================
if fail_list:
    print(f"\n{'─'*70}")
    print("2. ALTERNATIVES PROPOSÉES POUR LES ÉCHECS")
    print(f"{'─'*70}\n")
    
    # Générer des alternatives plus courtes
    alternatives = {
        "ekstr": ["xtr", "ext", "exr", "ek"],
        "ekspl": ["xpl", "exp", "exl", "ek"],
        "imag":  ["img", "ima", "im"],
        "valid": ["val", "vld", "vl"],
        "optim": ["opt", "opm", "op"],
        "synth": ["syn", "snt", "sy"],
        "konv":  ["knv", "kv", "kon"],
        "refor": ["ref", "rfr", "rf"],
        "morf":  ["mrf", "mor", "mr"],
        "komp":  ["kmp", "km", "cmp"],
        "simpl": ["smp", "sim", "sp"],
        "kond":  ["knd", "kn"],
        "humor": ["hum", "hu"],
        "poli":  ["pol", "pl"],
        "prev":  ["prv", "pv"],
        "pent":  ["pen", "pn"],
        "step":  ["stp", "st"],
        "ita":   ["it", "ital"],
        "ara":   ["arb", "ar", "arc"],
        "dek":   ["dec", "ten", "dez"],
        "zho":   ["zh", "chi"],
        "jpn":   ["ja", "jp"],
    }

    for morph in fail_list:
        alts = alternatives.get(morph, [morph[:3], morph[:2]])
        print(f"  {morph} (ÉCHEC) → alternatives :")
        for alt in alts:
            if HAS_TIKTOKEN:
                tokens = enc_tiktoken.encode(alt)
                tokens_spaced = enc_tiktoken.encode(" " + alt)
                tk = max(len(tokens), len(tokens_spaced))
                status = "✓" if tk == 1 else "✗"
                print(f"    {status} {alt:6s} → seul: {len(tokens)} tk, espacé: {len(tokens_spaced)} tk (ids: {tokens})")
            else:
                print(f"    ? {alt:6s} → non testable")

# ============================================
# TEST DES EXPRESSIONS COMPOSÉES
# ============================================
print(f"\n{'─'*70}")
print("3. EXPRESSIONS COMPOSÉES (coût total en tokens)")
print(f"{'─'*70}\n")

for expr in composed_tests:
    if HAS_TIKTOKEN:
        tokens = enc_tiktoken.encode(expr)
        tk_count = len(tokens)
        
        # Compter les morphèmes (séparés par · ; ou espace)
        import re
        morphemes = re.findall(r'[a-zA-Z]+', expr)
        morph_count = len(morphemes)
        
        # Ratio tokens / morphèmes
        ratio = tk_count / max(1, morph_count)
        efficiency = "excellent" if ratio <= 1.5 else "bon" if ratio <= 2.0 else "à optimiser"
        
        print(f"  {expr}")
        print(f"    → {tk_count} tokens pour {morph_count} morphèmes (ratio: {ratio:.2f} — {efficiency})")
        print()

# ============================================
# RAPPORT FINAL
# ============================================
print(f"{'='*70}")
print("RAPPORT FINAL")
print(f"{'='*70}")
print(f"\n  Morphèmes testés : {len(candidates)}")
print(f"  Passent (1 token) : {pass_count} ({pass_count/len(candidates)*100:.0f}%)")
print(f"  Échouent (>1 token) : {fail_count} ({fail_count/len(candidates)*100:.0f}%)")
print(f"\n  Tokenizer principal : tiktoken cl100k_base (GPT-4)")
if HAS_LLAMA:
    print(f"  Tokenizer secondaire : Llama 3")

if fail_count == 0:
    print(f"\n  ★ TOUS les morphèmes passent la contrainte 1 token !")
    print(f"    Le lexique v0.1 peut être formalisé tel quel.")
elif fail_count <= 5:
    print(f"\n  → {fail_count} morphème(s) à ajuster. Voir les alternatives proposées ci-dessus.")
else:
    print(f"\n  ⚠ {fail_count} morphèmes échouent. Refonte partielle du lexique nécessaire.")

# Sauvegarder
output = {
    "tokenizer": "cl100k_base (tiktoken)",
    "total_candidates": len(candidates),
    "passed": pass_count,
    "failed": fail_count,
    "failed_morphemes": fail_list,
    "results": results,
}

with open("ulp-tokenizer-validation.json", "w", encoding="utf-8") as f:
    json.dump(output, f, ensure_ascii=False, indent=2)

print(f"\n✓ Résultats sauvegardés dans ulp-tokenizer-validation.json")
