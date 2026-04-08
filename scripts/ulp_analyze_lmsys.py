"""
ULP Phase 1.1 — Analyse des motifs sémantiques sur LMSYS-Chat-1M
=================================================================
Script autonome à exécuter en local sur les 6 fichiers parquet.

Prérequis :
    pip install pandas pyarrow

Usage :
    python ulp_analyze_lmsys.py /chemin/vers/dossier/parquet/

    Le dossier doit contenir les fichiers :
    train-00000-of-00006.parquet
    train-00001-of-00006.parquet
    ...
    train-00005-of-00006.parquet

Sortie :
    - ulp-analysis-full-report.json   (résultats structurés)
    - ulp-analysis-full-report.txt    (rapport lisible)
    - ulp-morpheme-candidates.json    (candidats morphèmes pour le lexique v0.1)
"""

import sys
import os
import json
import re
import time
from collections import Counter, defaultdict
from pathlib import Path

try:
    import pandas as pd
except ImportError:
    print("ERREUR : pandas est requis. Installez-le avec :")
    print("  pip install pandas pyarrow")
    sys.exit(1)

# ============================================
# CONFIGURATION
# ============================================
MAX_PROMPTS = None  # None = tout traiter, ou mettre un nombre pour tester (ex: 50000)
SAMPLE_FOR_DEEP_ANALYSIS = 200000  # Nombre de prompts pour l'analyse approfondie (mots-outils, etc.)

# ============================================
# DICTIONNAIRES D'ANALYSE
# ============================================

# Verbes d'action / intentions sémantiques
ACTION_VERBS = {
    # Résumé / Synthèse
    "summarize": "synth", "summarise": "synth", "sum up": "synth",
    "résume": "synth", "résumer": "synth", "tldr": "synth",
    "recap": "synth", "condense": "synth", "shorten": "synth",
    # Traduction
    "translate": "morf", "traduis": "morf", "traduire": "morf",
    "traduce": "morf", "übersetze": "morf",
    # Analyse / Évaluation
    "analyze": "eval", "analyse": "eval", "evaluate": "eval",
    "assess": "eval", "review": "eval", "examine": "eval",
    "analiza": "eval",
    # Génération / Écriture
    "write": "gen", "generate": "gen", "create": "gen", "compose": "gen",
    "draft": "gen", "produce": "gen", "make": "gen",
    "écris": "gen", "écrire": "gen", "rédige": "gen",
    "compose": "gen",
    # Classification
    "classify": "klas", "categorize": "klas", "categorise": "klas",
    "sort": "klas", "tag": "klas", "label": "klas",
    "classe": "klas", "classer": "klas",
    # Extraction
    "extract": "ekstr", "pull": "ekstr", "get": "ekstr",
    "find": "ekstr", "identify": "ekstr", "detect": "ekstr",
    "extrais": "ekstr", "extraire": "ekstr", "trouve": "ekstr",
    # Explication
    "explain": "ekspl", "describe": "ekspl", "clarify": "ekspl",
    "define": "ekspl", "elaborate": "ekspl",
    "explique": "ekspl", "expliquer": "ekspl", "décris": "ekspl",
    # Comparaison
    "compare": "komp", "contrast": "komp", "differentiate": "komp",
    "compare": "komp",
    # Correction
    "fix": "kor", "correct": "kor", "repair": "kor", "debug": "kor",
    "corrige": "kor", "corriger": "kor",
    # Reformulation
    "rewrite": "refor", "rephrase": "refor", "paraphrase": "refor",
    "refactor": "refor", "reformulate": "refor",
    "reformule": "refor",
    # Simplification
    "simplify": "simpl", "simplifier": "simpl", "dumb down": "simpl",
    # Liste
    "list": "list", "enumerate": "list", "lister": "list",
    # Optimisation
    "optimize": "optim", "improve": "optim", "enhance": "optim",
    "optimise": "optim", "optimiser": "optim",
    # Conversion
    "convert": "konv", "transform": "konv", "convertir": "konv",
    # Validation
    "validate": "valid", "verify": "valid", "check": "valid",
    "vérifie": "valid", "valider": "valid",
    # Formatage
    "format": "fmt", "formater": "fmt", "structure": "fmt",
    # Implémentation
    "implement": "impl", "build": "impl", "code": "impl",
    "develop": "impl", "program": "impl",
    # Test
    "test": "test", "tester": "test",
    # Parsing
    "parse": "pars", "read": "pars",
    # Ranking
    "rate": "rank", "rank": "rank", "score": "rank",
    # Imagination / Roleplay
    "imagine": "imag", "pretend": "imag", "act as": "imag",
    "roleplay": "imag", "you are": "imag",
}

# Modificateurs
MODIFIERS = {
    "tone": [
        "professional", "professionnel", "formal", "formel",
        "informal", "informel", "casual", "friendly",
        "polite", "serious", "humorous", "funny",
        "academic", "technical", "simple", "concise",
        "detailed", "détaillé", "brief", "verbose",
    ],
    "format": [
        "bullet points", "bullets", "numbered list",
        "table", "tableau", "json", "csv", "markdown",
        "html", "code", "email", "essay", "report",
        "paragraph", "list", "outline", "step by step",
        "étape par étape",
    ],
    "length": [
        "short", "long", "brief", "concise",
        "one sentence", "one paragraph", "100 words",
        "200 words", "300 words", "500 words", "1000 words",
        "court", "bref", "une phrase",
        "3 points", "5 points", "10 points",
    ],
    "language": [
        "in english", "in french", "in spanish", "in german",
        "in chinese", "in japanese", "in korean", "in portuguese",
        "in italian", "in russian", "in arabic", "in hindi",
        "en anglais", "en français", "en espagnol",
        "to english", "to french", "to spanish",
    ],
    "persona": [
        "you are a", "you are an", "act as a", "act as an",
        "pretend you are", "imagine you are",
        "tu es un", "tu es une", "agis comme",
    ],
}

# Mots-outils redondants par langue
FILLER_WORDS = {
    "en": {"the", "a", "an", "this", "that", "these", "those",
           "is", "are", "was", "were", "be", "been", "being",
           "and", "or", "but", "so", "if", "then", "when", "while",
           "in", "on", "at", "to", "for", "with", "from", "by", "of", "as",
           "it", "its", "they", "them", "you", "your", "we", "our", "my",
           "can", "could", "would", "should", "will", "shall", "may", "might",
           "not", "do", "does", "did", "have", "has", "had",
           "very", "also", "just", "really", "quite", "much", "more",
           "please", "me", "i"},
    "fr": {"le", "la", "les", "un", "une", "des", "de", "du", "au", "aux",
           "ce", "cette", "ces", "mon", "ton", "son", "ma", "ta", "sa",
           "et", "ou", "mais", "donc", "car", "ni", "que", "qui", "dont",
           "est", "sont", "sera", "serait", "peut", "pourrait", "doit",
           "en", "dans", "sur", "pour", "par", "avec", "à",
           "me", "te", "se", "nous", "vous", "il", "elle", "ils", "je",
           "ne", "pas", "plus", "très", "bien", "aussi"},
    "es": {"el", "la", "los", "las", "un", "una", "unos", "unas",
           "de", "del", "al", "en", "con", "por", "para",
           "es", "son", "está", "están", "ser", "estar",
           "y", "o", "pero", "que", "se", "no", "me", "te",
           "muy", "más", "también"},
    "de": {"der", "die", "das", "ein", "eine", "eines",
           "und", "oder", "aber", "wenn", "dass", "weil",
           "ist", "sind", "war", "waren", "wird", "werden",
           "in", "an", "auf", "für", "mit", "von", "zu",
           "ich", "du", "er", "sie", "es", "wir", "ihr",
           "nicht", "auch", "sehr", "noch"},
    "zh": set(),  # Le chinois a peu de mots-outils, mais les particules comptent
}

# ============================================
# FONCTIONS D'ANALYSE
# ============================================

def detect_language(text):
    """Détection simplifiée de la langue basée sur les caractères et mots fréquents"""
    text_lower = text.lower()[:200]
    
    # CJK characters
    if re.search(r'[\u4e00-\u9fff]', text_lower):
        return "zh"
    if re.search(r'[\u3040-\u309f\u30a0-\u30ff]', text_lower):
        return "ja"
    if re.search(r'[\uac00-\ud7af]', text_lower):
        return "ko"
    # Devanagari
    if re.search(r'[\u0900-\u097f]', text_lower):
        return "hi"
    # Thai
    if re.search(r'[\u0e00-\u0e7f]', text_lower):
        return "th"
    # Arabic
    if re.search(r'[\u0600-\u06ff]', text_lower):
        return "ar"
    # Cyrillic
    if re.search(r'[\u0400-\u04ff]', text_lower):
        return "ru"
    
    # Latin-based: distinguish by common words
    fr_markers = {"le", "la", "les", "des", "est", "une", "que", "pour", "dans", "pas", "qui", "sur", "avec", "cette", "mais"}
    es_markers = {"el", "los", "las", "una", "del", "por", "para", "como", "está", "pero", "más"}
    de_markers = {"der", "die", "das", "und", "ist", "ein", "nicht", "mit", "für", "auf", "auch", "sich"}
    pt_markers = {"para", "como", "uma", "não", "mais", "com", "são", "por", "está"}
    
    words = set(re.findall(r'\b\w+\b', text_lower))
    
    scores = {
        "fr": len(words & fr_markers),
        "es": len(words & es_markers),
        "de": len(words & de_markers),
        "pt": len(words & pt_markers),
    }
    
    best = max(scores, key=scores.get)
    if scores[best] >= 3:
        return best
    
    return "en"  # Default


def estimate_tokens(text):
    """Estimation approximative des tokens BPE"""
    # Séparer en mots et ponctuation
    parts = re.findall(r'\b\w+\b|[^\w\s]', text)
    count = 0
    for p in parts:
        # CJK/Thai/Devanagari: chaque caractère ≈ 1-3 tokens
        non_latin = sum(1 for c in p if ord(c) > 0x02FF)
        if non_latin > 0:
            count += non_latin * 2  # Estimation conservative
            latin_part = len(p) - non_latin
            if latin_part > 0:
                count += max(1, latin_part // 4)
        else:
            # Latin: approximation BPE
            if len(p) <= 1:
                count += 1
            elif len(p) <= 5:
                count += 1
            elif len(p) <= 10:
                count += 2
            else:
                count += max(2, (len(p) + 3) // 4)
    return max(1, count)


def analyze_redundancy(text, lang):
    """Calcule le % de mots-outils redondants"""
    words = re.findall(r'\b\w+\b', text.lower())
    if not words:
        return 0.0
    
    fillers = FILLER_WORDS.get(lang, FILLER_WORDS["en"])
    filler_count = sum(1 for w in words if w in fillers)
    return (filler_count / len(words)) * 100


def detect_actions(text):
    """Détecte les verbes d'action / intentions sémantiques"""
    text_lower = text.lower()
    found = []
    for verb, morpheme in ACTION_VERBS.items():
        if verb in text_lower:
            found.append((verb, morpheme))
    return found


def detect_modifiers(text):
    """Détecte les modificateurs"""
    text_lower = text.lower()
    found = defaultdict(list)
    for mod_type, mod_list in MODIFIERS.items():
        for mod in mod_list:
            if mod in text_lower:
                found[mod_type].append(mod)
    return dict(found)


def detect_structures(text):
    """Détecte les patterns structurels"""
    text_lower = text.lower()
    patterns = []
    
    if "?" in text:
        patterns.append("question")
    if any(w in text_lower for w in [" then ", " puis ", " ensuite ", " after that", " next "]):
        patterns.append("chaining")
    if any(w in text_lower for w in [" if ", " si ", " unless ", " sauf "]):
        patterns.append("conditional")
    if any(w in text_lower for w in [" or ", " ou ", " and ", " et ", ","]):
        patterns.append("enumeration")
    if re.search(r'\b\d+\b', text):
        patterns.append("numeric_param")
    if any(w in text_lower for w in ["step by step", "étape par étape", "first ", "1.", "1)"]):
        patterns.append("step_by_step")
    if any(w in text_lower for w in ["you are ", "tu es ", "act as", "imagine you", "pretend"]):
        patterns.append("persona")
    if any(w in text_lower for w in ["don't", "do not", "never", "jamais", "ne pas", "avoid"]):
        patterns.append("negation")
    if len(text.split(".")) > 3 or len(text.split("\n")) > 3:
        patterns.append("multi_instruction")
    
    return patterns


def categorize_prompt(text, lang):
    """Catégorise un prompt par type d'usage"""
    text_lower = text.lower()
    
    # Détection par patterns
    if any(w in text_lower for w in ["you are", "tu es", "act as", "system:", "your role"]):
        return "system_prompt"
    if any(w in text_lower for w in ["translate", "traduis", "traduire", "traduce", "übersetze"]):
        return "translation"
    if any(w in text_lower for w in ["summarize", "summarise", "résume", "tldr", "recap"]):
        return "summarization"
    if any(w in text_lower for w in ["write a", "compose", "create a story", "écris", "draft a", "poem", "essay"]):
        return "creative_writing"
    if any(w in text_lower for w in ["code", "function", "class ", "def ", "import ", "```", "bug", "error",
                                      "python", "javascript", "java ", "html", "css", "sql", "api"]):
        return "coding"
    if any(w in text_lower for w in ["explain", "what is", "how does", "why ", "define", "qu'est-ce",
                                      "comment ", "pourquoi", "describe"]):
        return "knowledge_qa"
    if any(w in text_lower for w in ["classify", "categorize", "sentiment", "label", "tag", "detect"]):
        return "classification"
    if any(w in text_lower for w in ["extract", "find all", "list all", "pull ", "get the"]):
        return "extraction"
    if any(w in text_lower for w in ["email", "letter", "message", "mail", "slack"]):
        return "email_writing"
    if any(w in text_lower for w in [" then ", " puis ", "step 1", "first,", "after that"]):
        return "multi_step"
    if "?" in text and len(text) < 100:
        return "simple_question"
    
    return "other"


# ============================================
# MAIN ANALYSIS
# ============================================

def main():
    # Déterminer le dossier des fichiers parquet
    if len(sys.argv) < 2:
        print("Usage : python ulp_analyze_lmsys.py /chemin/vers/dossier/parquet/")
        print("  Le dossier doit contenir les fichiers train-0000X-of-00006.parquet")
        sys.exit(1)
    
    data_dir = Path(sys.argv[1])
    
    # Trouver les fichiers parquet
    parquet_files = sorted(data_dir.glob("*.parquet"))
    if not parquet_files:
        parquet_files = sorted(data_dir.glob("**/*.parquet"))
    
    if not parquet_files:
        print(f"ERREUR : Aucun fichier .parquet trouvé dans {data_dir}")
        sys.exit(1)
    
    print(f"=" * 70)
    print(f"ULP PHASE 1.1 — ANALYSE DE LMSYS-Chat-1M")
    print(f"=" * 70)
    print(f"\nFichiers trouvés : {len(parquet_files)}")
    for f in parquet_files:
        size_mb = f.stat().st_size / (1024 * 1024)
        print(f"  {f.name} ({size_mb:.1f} MB)")
    
    # ============================================
    # PHASE 1 : Extraction des premiers messages utilisateur
    # ============================================
    print(f"\n{'─' * 70}")
    print("PHASE 1 : Extraction des prompts utilisateur...")
    print(f"{'─' * 70}")
    
    all_prompts = []
    all_languages = []
    total_conversations = 0
    
    for i, pf in enumerate(parquet_files):
        print(f"\n  Lecture de {pf.name}...", end=" ", flush=True)
        t0 = time.time()
        df = pd.read_parquet(pf)
        total_conversations += len(df)
        
        # Extraire le premier message utilisateur de chaque conversation
        count = 0
        conversations = df["conversation"].values
        languages = df["language"].values if "language" in df.columns else ["unknown"] * len(df)
        
        for idx in range(len(conversations)):
            conversation = conversations[idx]
            lang = languages[idx] if languages[idx] else "unknown"
            
            # Gérer les différents formats possibles
            if isinstance(conversation, str):
                try:
                    conversation = json.loads(conversation)
                except:
                    continue
            
            # Convertir ndarray numpy en list si nécessaire
            try:
                if hasattr(conversation, 'tolist'):
                    conversation = conversation.tolist()
                elif hasattr(conversation, '__iter__') and not isinstance(conversation, (str, dict)):
                    conversation = list(conversation)
            except:
                continue
            
            if not conversation or not hasattr(conversation, '__len__') or len(conversation) == 0:
                continue
            
            # Premier message utilisateur
            first_msg = None
            for msg in conversation:
                if isinstance(msg, dict) and msg.get("role") == "user":
                    first_msg = msg.get("content", "")
                    break
            
            if first_msg and isinstance(first_msg, str) and len(first_msg.strip()) > 5:
                all_prompts.append(first_msg.strip())
                all_languages.append(lang if lang else "unknown")
                count += 1
                
                if MAX_PROMPTS and len(all_prompts) >= MAX_PROMPTS:
                    break
        
        elapsed = time.time() - t0
        print(f"OK ({count:,} prompts extraits en {elapsed:.1f}s)")
        
        if MAX_PROMPTS and len(all_prompts) >= MAX_PROMPTS:
            print(f"  → Limite de {MAX_PROMPTS:,} prompts atteinte, arrêt.")
            break
    
    print(f"\n  Total : {total_conversations:,} conversations, {len(all_prompts):,} prompts extraits")
    
    # ============================================
    # PHASE 2 : Analyse statistique
    # ============================================
    print(f"\n{'─' * 70}")
    print("PHASE 2 : Analyse statistique...")
    print(f"{'─' * 70}")
    
    # Sous-ensemble pour l'analyse approfondie
    sample_size = min(SAMPLE_FOR_DEEP_ANALYSIS, len(all_prompts))
    import random
    random.seed(42)
    sample_indices = set(random.sample(range(len(all_prompts)), sample_size))
    
    # Compteurs
    lang_counter = Counter()
    category_counter = Counter()
    action_verb_counter = Counter()
    morpheme_counter = Counter()
    modifier_counter = defaultdict(Counter)
    structure_counter = Counter()
    filler_word_counter = Counter()
    tokens_by_category = defaultdict(list)
    redundancy_by_category = defaultdict(list)
    tokens_by_lang = defaultdict(list)
    redundancy_by_lang = defaultdict(list)
    prompt_length_distribution = Counter()
    
    print(f"  Analyse de {sample_size:,} prompts (échantillon)...")
    t0 = time.time()
    
    for idx in range(len(all_prompts)):
        prompt = all_prompts[idx]
        dataset_lang = all_languages[idx]
        
        # Langue (utiliser celle du dataset si disponible, sinon détecter)
        if dataset_lang and dataset_lang != "unknown" and len(dataset_lang) == 2:
            lang = dataset_lang[:2].lower()
        else:
            lang = detect_language(prompt)
        
        lang_counter[lang] += 1
        
        # Analyse approfondie seulement sur l'échantillon
        if idx not in sample_indices:
            continue
        
        # Catégorisation
        category = categorize_prompt(prompt, lang)
        category_counter[category] += 1
        
        # Tokens
        tk = estimate_tokens(prompt)
        tokens_by_category[category].append(tk)
        tokens_by_lang[lang].append(tk)
        
        # Longueur
        word_count = len(prompt.split())
        if word_count <= 10:
            prompt_length_distribution["very_short (≤10 mots)"] += 1
        elif word_count <= 30:
            prompt_length_distribution["short (11-30 mots)"] += 1
        elif word_count <= 100:
            prompt_length_distribution["medium (31-100 mots)"] += 1
        elif word_count <= 300:
            prompt_length_distribution["long (101-300 mots)"] += 1
        else:
            prompt_length_distribution["very_long (>300 mots)"] += 1
        
        # Redondance
        red = analyze_redundancy(prompt, lang)
        redundancy_by_category[category].append(red)
        redundancy_by_lang[lang].append(red)
        
        # Actions
        actions = detect_actions(prompt)
        for verb, morpheme in actions:
            action_verb_counter[verb] += 1
            morpheme_counter[morpheme] += 1
        
        # Modificateurs
        mods = detect_modifiers(prompt)
        for mod_type, mod_list in mods.items():
            for mod in mod_list:
                modifier_counter[mod_type][mod] += 1
        
        # Structures
        structures = detect_structures(prompt)
        for s in structures:
            structure_counter[s] += 1
        
        # Mots-outils
        if lang in FILLER_WORDS:
            words = re.findall(r'\b\w+\b', prompt.lower())
            for w in words:
                if w in FILLER_WORDS.get(lang, set()):
                    filler_word_counter[w] += 1
        
        # Progress
        if (idx + 1) % 50000 == 0:
            elapsed = time.time() - t0
            print(f"    {idx + 1:,} prompts traités ({elapsed:.1f}s)")
    
    elapsed = time.time() - t0
    print(f"  Analyse terminée en {elapsed:.1f}s")
    
    # ============================================
    # PHASE 3 : Génération du rapport
    # ============================================
    print(f"\n{'─' * 70}")
    print("PHASE 3 : Génération du rapport...")
    print(f"{'─' * 70}")
    
    report_lines = []
    def rprint(line=""):
        report_lines.append(line)
        print(line)
    
    rprint("=" * 70)
    rprint("ULP PHASE 1.1 — RAPPORT D'ANALYSE COMPLET")
    rprint(f"Corpus : LMSYS-Chat-1M ({total_conversations:,} conversations)")
    rprint(f"Prompts extraits : {len(all_prompts):,}")
    rprint(f"Échantillon analysé : {sample_size:,}")
    rprint("=" * 70)
    
    # 1. Distribution des langues
    rprint(f"\n{'─' * 70}")
    rprint("1. DISTRIBUTION DES LANGUES")
    rprint(f"{'─' * 70}")
    total_lang = sum(lang_counter.values())
    for lang, count in lang_counter.most_common(20):
        pct = count / total_lang * 100
        bar = "█" * int(pct)
        rprint(f"  {lang:5s} │ {count:>8,} │ {pct:5.1f}% │ {bar}")
    
    # 2. Distribution des catégories
    rprint(f"\n{'─' * 70}")
    rprint("2. CATÉGORIES DE PROMPTS")
    rprint(f"{'─' * 70}")
    total_cat = sum(category_counter.values())
    for cat, count in category_counter.most_common():
        pct = count / total_cat * 100
        avg_tk = sum(tokens_by_category[cat]) / max(1, len(tokens_by_category[cat]))
        avg_red = sum(redundancy_by_category[cat]) / max(1, len(redundancy_by_category[cat]))
        rprint(f"  {cat:20s} │ {count:>7,} ({pct:4.1f}%) │ ~{avg_tk:5.1f} tk moy │ ~{avg_red:4.1f}% redondance")
    
    # 3. Distribution des longueurs
    rprint(f"\n{'─' * 70}")
    rprint("3. DISTRIBUTION DES LONGUEURS DE PROMPTS")
    rprint(f"{'─' * 70}")
    total_len = sum(prompt_length_distribution.values())
    for length, count in sorted(prompt_length_distribution.items()):
        pct = count / total_len * 100
        bar = "█" * int(pct / 2)
        rprint(f"  {length:30s} │ {count:>7,} ({pct:4.1f}%) │ {bar}")
    
    # 4. Tokens et redondance par langue
    rprint(f"\n{'─' * 70}")
    rprint("4. TOKENS MOYENS ET REDONDANCE PAR LANGUE")
    rprint(f"{'─' * 70}")
    for lang in sorted(tokens_by_lang.keys()):
        if len(tokens_by_lang[lang]) < 100:
            continue
        avg_tk = sum(tokens_by_lang[lang]) / len(tokens_by_lang[lang])
        avg_red = sum(redundancy_by_lang[lang]) / max(1, len(redundancy_by_lang[lang]))
        n = len(tokens_by_lang[lang])
        rprint(f"  {lang:5s} │ {n:>7,} prompts │ ~{avg_tk:5.1f} tokens moy │ ~{avg_red:4.1f}% redondance")
    
    # 5. Top verbes d'action
    rprint(f"\n{'─' * 70}")
    rprint("5. TOP 30 VERBES D'ACTION (INTENTIONS)")
    rprint(f"{'─' * 70}")
    for verb, count in action_verb_counter.most_common(30):
        morpheme = ACTION_VERBS.get(verb, "?")
        bar = "█" * min(int(count / max(1, action_verb_counter.most_common(1)[0][1]) * 40), 40)
        rprint(f"  {verb:20s} → {morpheme:8s} │ {count:>6,} │ {bar}")
    
    # 6. Morphèmes ULP les plus nécessaires
    rprint(f"\n{'─' * 70}")
    rprint("6. MORPHÈMES ULP PAR FRÉQUENCE D'USAGE")
    rprint(f"{'─' * 70}")
    for morpheme, count in morpheme_counter.most_common():
        bar = "█" * min(int(count / max(1, morpheme_counter.most_common(1)[0][1]) * 40), 40)
        rprint(f"  {morpheme:8s} │ {count:>6,} │ {bar}")
    
    # 7. Modificateurs
    rprint(f"\n{'─' * 70}")
    rprint("7. MODIFICATEURS PAR TYPE")
    rprint(f"{'─' * 70}")
    for mod_type in sorted(modifier_counter.keys()):
        rprint(f"\n  [{mod_type.upper()}]")
        for mod, count in modifier_counter[mod_type].most_common(10):
            rprint(f"    {mod:30s} │ {count:>5,}")
    
    # 8. Structures syntaxiques
    rprint(f"\n{'─' * 70}")
    rprint("8. STRUCTURES SYNTAXIQUES")
    rprint(f"{'─' * 70}")
    for struct, count in structure_counter.most_common():
        pct = count / sample_size * 100
        rprint(f"  {struct:20s} │ {count:>7,} ({pct:4.1f}%)")
    
    # 9. Top mots-outils
    rprint(f"\n{'─' * 70}")
    rprint("9. TOP 30 MOTS-OUTILS REDONDANTS")
    rprint(f"{'─' * 70}")
    for word, count in filler_word_counter.most_common(30):
        bar = "█" * min(int(count / max(1, filler_word_counter.most_common(1)[0][1]) * 40), 40)
        rprint(f"  {word:15s} │ {count:>7,} │ {bar}")
    
    # ============================================
    # PHASE 4 : Génération des candidats morphèmes
    # ============================================
    rprint(f"\n{'=' * 70}")
    rprint("10. SYNTHÈSE : CANDIDATS MORPHÈMES ULP v0.1")
    rprint(f"{'=' * 70}")
    
    # Construire le lexique candidat
    morpheme_candidates = {}
    
    # Actions (triées par fréquence)
    for morpheme, count in morpheme_counter.most_common():
        # Trouver tous les verbes qui mappent vers ce morphème
        verbs = [v for v, m in ACTION_VERBS.items() if m == morpheme]
        morpheme_candidates[morpheme] = {
            "type": "action",
            "frequency": count,
            "maps_to": verbs[:5],  # Top 5 verbes
            "estimated_bpe_tokens": 1 if len(morpheme) <= 5 else 2,
        }
    
    # Modificateurs de type
    for mod_type in ["ton", "lon", "lang", "fmt", "urg", "cert"]:
        if mod_type not in morpheme_candidates:
            morpheme_candidates[mod_type] = {
                "type": "modifier_type",
                "frequency": sum(modifier_counter.get(
                    {"ton": "tone", "lon": "length", "lang": "language", 
                     "fmt": "format", "urg": "tone", "cert": "tone"}.get(mod_type, ""), 
                    Counter()).values()),
                "maps_to": [mod_type],
                "estimated_bpe_tokens": 1,
            }
    
    # Valeurs de modificateurs
    mod_values = {
        "pro": "professional", "inf": "informal", "brev": "short/brief",
        "det": "detailed", "form": "formal",
    }
    for morph, meaning in mod_values.items():
        morpheme_candidates[morph] = {
            "type": "modifier_value",
            "frequency": 0,
            "maps_to": [meaning],
            "estimated_bpe_tokens": 1,
        }
    
    # Cibles
    targets = {
        "cib": "target", "txt": "input text", "kod": "code",
        "dat": "data", "usr": "user",
    }
    for morph, meaning in targets.items():
        morpheme_candidates[morph] = {
            "type": "target",
            "frequency": 0,
            "maps_to": [meaning],
            "estimated_bpe_tokens": 1,
        }
    
    # Structures
    structs = {
        "qer": "question", "kond": "condition/if", "neg": "negation",
        "rez": "result", "prev": "previous",
    }
    for morph, meaning in structs.items():
        morpheme_candidates[morph] = {
            "type": "structure",
            "frequency": 0,
            "maps_to": [meaning],
            "estimated_bpe_tokens": 1,
        }
    
    # Langues
    langs = {
        "fra": "français", "eng": "english", "esp": "español",
        "deu": "deutsch", "zho": "中文", "jpn": "日本語",
        "kor": "한국어", "por": "português", "ita": "italiano",
        "rus": "русский", "ara": "العربية", "hin": "हिन्दी",
    }
    for morph, meaning in langs.items():
        morpheme_candidates[morph] = {
            "type": "language",
            "frequency": 0,
            "maps_to": [meaning],
            "estimated_bpe_tokens": 1,
        }
    
    rprint(f"\n  {len(morpheme_candidates)} morphèmes candidats identifiés :\n")
    
    # Trier par type puis fréquence
    for mtype in ["action", "modifier_type", "modifier_value", "target", "structure", "language"]:
        items = [(m, d) for m, d in morpheme_candidates.items() if d["type"] == mtype]
        items.sort(key=lambda x: -x[1]["frequency"])
        if items:
            rprint(f"  [{mtype.upper()}]")
            for morph, data in items:
                tk = data["estimated_bpe_tokens"]
                freq = data["frequency"]
                maps = ", ".join(data["maps_to"][:3])
                rprint(f"    {morph:8s} │ {tk} tk │ freq={freq:>5,} │ {maps}")
            rprint()
    
    # ============================================
    # SAUVEGARDE
    # ============================================
    output_dir = data_dir
    
    # Rapport texte
    report_path = output_dir / "ulp-analysis-full-report.txt"
    with open(report_path, "w", encoding="utf-8") as f:
        f.write("\n".join(report_lines))
    print(f"\n✓ Rapport texte sauvegardé : {report_path}")
    
    # Résultats JSON
    json_results = {
        "corpus": {
            "source": "LMSYS-Chat-1M",
            "total_conversations": total_conversations,
            "prompts_extracted": len(all_prompts),
            "sample_analyzed": sample_size,
        },
        "language_distribution": dict(lang_counter.most_common(30)),
        "category_distribution": dict(category_counter.most_common()),
        "prompt_length_distribution": dict(prompt_length_distribution),
        "avg_tokens_by_category": {
            cat: round(sum(tks) / max(1, len(tks)), 1)
            for cat, tks in tokens_by_category.items()
        },
        "avg_redundancy_by_category": {
            cat: round(sum(reds) / max(1, len(reds)), 1)
            for cat, reds in redundancy_by_category.items()
        },
        "avg_tokens_by_language": {
            lang: round(sum(tks) / max(1, len(tks)), 1)
            for lang, tks in tokens_by_lang.items()
            if len(tks) >= 100
        },
        "avg_redundancy_by_language": {
            lang: round(sum(reds) / max(1, len(reds)), 1)
            for lang, reds in redundancy_by_lang.items()
            if len(reds) >= 100
        },
        "top_action_verbs": dict(action_verb_counter.most_common(50)),
        "morpheme_frequency": dict(morpheme_counter.most_common()),
        "modifier_frequency": {
            k: dict(v.most_common(15))
            for k, v in modifier_counter.items()
        },
        "structural_patterns": dict(structure_counter.most_common()),
        "top_filler_words": dict(filler_word_counter.most_common(50)),
    }
    
    json_path = output_dir / "ulp-analysis-full-report.json"
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(json_results, f, ensure_ascii=False, indent=2)
    print(f"✓ Résultats JSON sauvegardés : {json_path}")
    
    # Morphèmes candidats
    morph_path = output_dir / "ulp-morpheme-candidates.json"
    with open(morph_path, "w", encoding="utf-8") as f:
        json.dump(morpheme_candidates, f, ensure_ascii=False, indent=2)
    print(f"✓ Candidats morphèmes sauvegardés : {morph_path}")
    
    print(f"\n{'=' * 70}")
    print("ANALYSE TERMINÉE")
    print(f"{'=' * 70}")
    print(f"\nProchaine étape : utilisez ulp-morpheme-candidates.json comme base")
    print(f"pour construire le lexique ULP v0.1")


if __name__ == "__main__":
    main()
