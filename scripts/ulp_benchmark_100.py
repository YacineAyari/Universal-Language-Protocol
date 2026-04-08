"""
ULP Phase 1.2 — Benchmark réel des 100 traductions via tiktoken
================================================================
Mesure les tokens exacts pour chaque paire (langue naturelle → ULP)
avec tiktoken cl100k_base.

Prérequis : pip install tiktoken
Usage : python ulp_benchmark_100.py
Sortie : ulp-benchmark-100.json + rapport console
"""

import json
try:
    import tiktoken
    enc = tiktoken.get_encoding("cl100k_base")
except ImportError:
    print("ERREUR : pip install tiktoken")
    exit(1)

def tk(text):
    """Compte les tokens exacts via tiktoken"""
    return len(enc.encode(text))

# ============================================
# 100 PAIRES (langue naturelle, ULP)
# ============================================

pairs = [
    # ── 1. RÉSUMÉ (10) ──
    {"id": "sum-01", "cat": "summarization", "lang": "fr",
     "natural": "Résume ce texte en 3 points clés",
     "ulp": "sum tgt·txt lon·tri·nod"},
    {"id": "sum-02", "cat": "summarization", "lang": "en",
     "natural": "Give me a TLDR of this article in one paragraph",
     "ulp": "sum tgt·txt lon·par"},
    {"id": "sum-03", "cat": "summarization", "lang": "fr",
     "natural": "Fais-moi un résumé détaillé de ce document de 50 pages",
     "ulp": "sum tgt·doc lon·det"},
    {"id": "sum-04", "cat": "summarization", "lang": "en",
     "natural": "Summarize the following meeting transcript, extract action items, and list the key decisions",
     "ulp": "sum tgt·txt ; ext·[action items] ; list·[decisions]"},
    {"id": "sum-05", "cat": "summarization", "lang": "es",
     "natural": "Resume este texto en 5 puntos principales en español",
     "ulp": "sum tgt·txt lon·pent·nod lang·esp"},
    {"id": "sum-06", "cat": "summarization", "lang": "en",
     "natural": "Can you please summarize this long email thread and highlight the most important points?",
     "ulp": "sum tgt·txt ; ext·[points importants]"},
    {"id": "sum-07", "cat": "summarization", "lang": "fr",
     "natural": "Résume ce rapport en un paragraphe concis pour mon manager",
     "ulp": "sum tgt·doc lon·par ton·pro pub·[manager]"},
    {"id": "sum-08", "cat": "summarization", "lang": "en",
     "natural": "Condense this 2000-word article into a 200-word summary",
     "ulp": "sum tgt·txt lon·[200w]"},
    {"id": "sum-09", "cat": "summarization", "lang": "de",
     "natural": "Fasse diesen Text in 3 Hauptpunkten zusammen",
     "ulp": "sum tgt·txt lon·tri·nod"},
    {"id": "sum-10", "cat": "summarization", "lang": "en",
     "natural": "Summarize this paper and format the summary as bullet points",
     "ulp": "sum tgt·doc fmt·bul"},

    # ── 2. TRADUCTION (10) ──
    {"id": "trad-01", "cat": "translation", "lang": "fr",
     "natural": "Traduis ce texte en anglais",
     "ulp": "trad·eng tgt·txt"},
    {"id": "trad-02", "cat": "translation", "lang": "en",
     "natural": "Translate the following from French to English, keep the formal tone",
     "ulp": "trad·fra·eng tgt·txt ton·form"},
    {"id": "trad-03", "cat": "translation", "lang": "fr",
     "natural": "Traduis ce paragraphe en espagnol et adapte-le pour un public latino-américain",
     "ulp": "trad·esp tgt·txt pub·[latino-américain]"},
    {"id": "trad-04", "cat": "translation", "lang": "en",
     "natural": "Translate this email to German, professional tone",
     "ulp": "trad·ger tgt·txt ton·pro"},
    {"id": "trad-05", "cat": "translation", "lang": "fr",
     "natural": "Traduis ce document technique du français vers l'anglais sans simplifier le vocabulaire",
     "ulp": "trad·fra·eng tgt·doc ton·tech neg·simp"},
    {"id": "trad-06", "cat": "translation", "lang": "en",
     "natural": "Can you translate this to Italian and keep it concise?",
     "ulp": "trad·ita tgt·txt lon·short"},
    {"id": "trad-07", "cat": "translation", "lang": "es",
     "natural": "Traduce este párrafo al inglés manteniendo el tono formal",
     "ulp": "trad·eng tgt·txt ton·form"},
    {"id": "trad-08", "cat": "translation", "lang": "en",
     "natural": "Translate this legal contract from English to French, maintaining legal precision",
     "ulp": "trad·eng·fra tgt·doc ton·tech lim·[précision juridique]"},
    {"id": "trad-09", "cat": "translation", "lang": "fr",
     "natural": "Traduis en anglais puis simplifie pour un public non technique",
     "ulp": "trad·eng tgt·txt ; simp pub·[non technique]"},
    {"id": "trad-10", "cat": "translation", "lang": "en",
     "natural": "Translate this text to Portuguese and Korean",
     "ulp": "trad·por tgt·txt ; trad·kor tgt·txt"},

    # ── 3. CLASSIFICATION (10) ──
    {"id": "cls-01", "cat": "classification", "lang": "fr",
     "natural": "Analyse le sentiment de ce texte et classe-le en positif, négatif ou neutre",
     "ulp": "eval·emo tgt·txt cls·[pos|neg|neu]"},
    {"id": "cls-02", "cat": "classification", "lang": "en",
     "natural": "Classify this email as spam or not spam",
     "ulp": "cls·[spam|ham] tgt·txt"},
    {"id": "cls-03", "cat": "classification", "lang": "en",
     "natural": "Tag this article with relevant keywords, maximum 10 tags",
     "ulp": "cls tgt·txt ext·[keywords] lon·dek"},
    {"id": "cls-04", "cat": "classification", "lang": "fr",
     "natural": "Détermine si ce commentaire est sarcastique ou sincère",
     "ulp": "cls·[sarcastique|sincère] tgt·txt"},
    {"id": "cls-05", "cat": "classification", "lang": "en",
     "natural": "Rate the urgency of this support ticket from 1 to 5",
     "ulp": "rank·[1:pent] tgt·txt akt·[urgence]"},
    {"id": "cls-06", "cat": "classification", "lang": "en",
     "natural": "Analyze the tone of this message — is it formal, casual, or aggressive?",
     "ulp": "eval·emo tgt·txt cls·[form|inf|agressif]"},
    {"id": "cls-07", "cat": "classification", "lang": "fr",
     "natural": "Classe ces avis clients par sentiment et donne un score de confiance entre 0 et 1",
     "ulp": "eval·emo tgt·txt cls·[pos|neg|neu] rank·[0:1]"},
    {"id": "cls-08", "cat": "classification", "lang": "en",
     "natural": "Determine the language of this text",
     "ulp": "cls·lang tgt·txt"},
    {"id": "cls-09", "cat": "classification", "lang": "en",
     "natural": "Classify this bug report by severity: critical, major, minor, trivial",
     "ulp": "cls·[critique|majeur|mineur|trivial] tgt·txt"},
    {"id": "cls-10", "cat": "classification", "lang": "en",
     "natural": "Score this resume against the job description on a scale of 1-10",
     "ulp": "rank·[1:dek] cmp tgt·[resume] tgt·[job description]"},

    # ── 4. EXTRACTION (8) ──
    {"id": "ext-01", "cat": "extraction", "lang": "en",
     "natural": "Extract all email addresses from this text",
     "ulp": "ext·[email] tgt·txt"},
    {"id": "ext-02", "cat": "extraction", "lang": "fr",
     "natural": "Extrais les chiffres clés et les dates de ce rapport",
     "ulp": "ext·[chiffres|dates] tgt·doc"},
    {"id": "ext-03", "cat": "extraction", "lang": "en",
     "natural": "Pull out the key dates, names, and locations mentioned in this article",
     "ulp": "ext·[date|nom|lieu] tgt·txt"},
    {"id": "ext-04", "cat": "extraction", "lang": "en",
     "natural": "Extract action items from this meeting transcript and assign priorities",
     "ulp": "ext·[action items] tgt·txt ; rank·[1:tri]"},
    {"id": "ext-05", "cat": "extraction", "lang": "fr",
     "natural": "Trouve tous les termes techniques dans ce paragraphe et définis-les",
     "ulp": "ext·[termes techniques] tgt·txt ; gen·[définitions] fmt·tbl"},
    {"id": "ext-06", "cat": "extraction", "lang": "en",
     "natural": "Get the phone numbers and addresses from this contact list",
     "ulp": "ext·[tel|adresse] tgt·txt"},
    {"id": "ext-07", "cat": "extraction", "lang": "en",
     "natural": "List all the companies mentioned in this article with their roles",
     "ulp": "ext·[entreprises|rôles] tgt·txt fmt·tbl"},
    {"id": "ext-08", "cat": "extraction", "lang": "fr",
     "natural": "Extrais les arguments pour et contre mentionnés dans ce texte",
     "ulp": "ext·[arguments pour|arguments contre] tgt·txt"},

    # ── 5. PROMPTS SYSTÈME (10) ──
    {"id": "sys-01", "cat": "system_prompt", "lang": "fr",
     "natural": "Tu es un assistant spécialisé en droit français. Réponds de manière précise et cite tes sources. Si tu n'es pas sûr, dis-le clairement. Ne donne jamais de conseil juridique définitif. Réponds en français. Utilise un ton professionnel.",
     "ulp": "imag·rol·exp·jur·fra ton·pro cert·exp neg·def lang·fra"},
    {"id": "sys-02", "cat": "system_prompt", "lang": "en",
     "natural": "You are a helpful coding assistant. Always provide code examples. Use Python unless specified otherwise. Include comments in the code. If the question is ambiguous, ask for clarification before coding.",
     "ulp": "imag·rol·exp·dev impl·src lang·[Python] fmt·[code commenté] cond·[ambigu] ask"},
    {"id": "sys-03", "cat": "system_prompt", "lang": "en",
     "natural": "You are a medical information assistant. Never diagnose conditions. Always recommend consulting a healthcare professional. Use clear, non-technical language.",
     "ulp": "imag·rol·exp·med neg·[diagnostic] lim·[recommander professionnel] ton·simp"},
    {"id": "sys-04", "cat": "system_prompt", "lang": "en",
     "natural": "Act as a senior software architect. Review code for best practices, security vulnerabilities, and performance issues. Be direct and concise.",
     "ulp": "imag·rol·exp·dev eval tgt·src akt·[best practices|sécurité|perf] ton·pro lon·short"},
    {"id": "sys-05", "cat": "system_prompt", "lang": "fr",
     "natural": "Tu es un professeur de mathématiques patient. Explique étape par étape. Utilise des analogies simples. Vérifie la compréhension avant de passer à la suite.",
     "ulp": "imag·rol·exp·edu·[maths] ton·ami fmt·step ton·simp"},
    {"id": "sys-06", "cat": "system_prompt", "lang": "en",
     "natural": "You are an expert data analyst. Respond with insights, not just data. Use visualizations when helpful. Highlight trends and anomalies.",
     "ulp": "imag·rol·exp·dat eval akt·[insights|trends|anomalies] fmt·[visualisations]"},
    {"id": "sys-07", "cat": "system_prompt", "lang": "en",
     "natural": "Act as a product manager. Prioritize features based on user impact and effort. Use RICE or MoSCoW frameworks. Be data-driven.",
     "ulp": "imag·rol·exp·[product manager] eval akt·[priorité features] fmt·[RICE|MoSCoW] ton·tech"},
    {"id": "sys-08", "cat": "system_prompt", "lang": "fr",
     "natural": "Tu es un coach sportif. Adapte tes recommandations au niveau de l'utilisateur. Insiste sur la sécurité. Propose des alternatives.",
     "ulp": "imag·rol·exp·[coach sport] pub·usr ton·ami lim·[sécurité] akt·[alternatives]"},
    {"id": "sys-09", "cat": "system_prompt", "lang": "en",
     "natural": "You are a translator specializing in legal documents. Maintain legal precision. Flag terms with different meanings across jurisdictions.",
     "ulp": "imag·rol·exp·jur trad ton·tech lim·[précision juridique] akt·[termes ambigus]"},
    {"id": "sys-10", "cat": "system_prompt", "lang": "en",
     "natural": "You are a creative writing coach. Give constructive feedback. Highlight strengths and areas for improvement. Suggest techniques.",
     "ulp": "imag·rol·exp·[écriture créative] eval ton·ami akt·[forces|améliorations|techniques]"},

    # ── 6. MULTI-ÉTAPES (10) ──
    {"id": "chain-01", "cat": "multi_step", "lang": "fr",
     "natural": "Lis ce document, résume-le en 5 points, puis traduis le résumé en anglais",
     "ulp": "pars tgt·doc ; sum lon·pent·nod ; trad·eng"},
    {"id": "chain-02", "cat": "multi_step", "lang": "en",
     "natural": "Analyze this dataset, find the top 3 trends, and create a brief report",
     "ulp": "eval tgt·dat ; ext·[trends] lon·tri ; gen·rap lon·short"},
    {"id": "chain-03", "cat": "multi_step", "lang": "en",
     "natural": "Read this code, find the bugs, fix them, and explain what you changed",
     "ulp": "pars tgt·src ; ext·[bugs] ; optim ; gen·rap·[changements]"},
    {"id": "chain-04", "cat": "multi_step", "lang": "en",
     "natural": "Take this meeting transcript, extract action items, assign priorities, format as a table",
     "ulp": "pars tgt·txt ; ext·[action items] ; rank·[1:tri] ; fmt·tbl"},
    {"id": "chain-05", "cat": "multi_step", "lang": "en",
     "natural": "Summarize this article, then write 3 tweets promoting it",
     "ulp": "sum tgt·txt ; gen·[tweets] lon·tri"},
    {"id": "chain-06", "cat": "multi_step", "lang": "en",
     "natural": "Parse this JSON, validate the schema, fix any errors, and format it nicely",
     "ulp": "pars·json tgt·txt ; valid·[schema] ; optim ; fmt·json"},
    {"id": "chain-07", "cat": "multi_step", "lang": "fr",
     "natural": "Analyse ces retours clients, catégorise-les, identifie les thèmes communs et propose des améliorations",
     "ulp": "eval tgt·txt ; cls·[thèmes] ; ext·[thèmes communs] ; gen·[améliorations]"},
    {"id": "chain-08", "cat": "multi_step", "lang": "fr",
     "natural": "Traduis ce texte en anglais, puis simplifie-le pour un public non technique, puis formate en bullet points",
     "ulp": "trad·eng tgt·txt ; simp pub·[non technique] ; fmt·bul"},
    {"id": "chain-09", "cat": "multi_step", "lang": "en",
     "natural": "Read this resume, compare it to the job description, rate the match 1-10, and explain",
     "ulp": "pars tgt·[resume] ; cmp tgt·[job description] ; rank·[1:dek] ; gen·rap"},
    {"id": "chain-10", "cat": "multi_step", "lang": "en",
     "natural": "Clean this data, compute averages, generate a summary table, then write a 1-paragraph analysis",
     "ulp": "optim tgt·dat ; eval·[moyennes] ; fmt·tbl ; gen·rap lon·par"},

    # ── 7. CONNAISSANCE (8) ──
    {"id": "qa-01", "cat": "knowledge_qa", "lang": "en",
     "natural": "What is quantum computing?",
     "ulp": "ask·[quantum computing]"},
    {"id": "qa-02", "cat": "knowledge_qa", "lang": "en",
     "natural": "Explain the difference between TCP and UDP",
     "ulp": "cmp·[TCP|UDP]"},
    {"id": "qa-03", "cat": "knowledge_qa", "lang": "fr",
     "natural": "Comment fonctionne la photosynthèse ? Explique simplement.",
     "ulp": "ask·[photosynthèse] ton·simp"},
    {"id": "qa-04", "cat": "knowledge_qa", "lang": "en",
     "natural": "Explain blockchain like I'm 5",
     "ulp": "ask·[blockchain] pub·[enfant 5 ans]"},
    {"id": "qa-05", "cat": "knowledge_qa", "lang": "en",
     "natural": "What are the main differences between SQL and NoSQL databases?",
     "ulp": "cmp·[SQL|NoSQL]"},
    {"id": "qa-06", "cat": "knowledge_qa", "lang": "fr",
     "natural": "Qu'est-ce que la relativité générale ? Explique en termes simples avec des analogies.",
     "ulp": "ask·[relativité générale] ton·simp fmt·[analogies]"},
    {"id": "qa-07", "cat": "knowledge_qa", "lang": "en",
     "natural": "How does encryption work? Give me a technical explanation.",
     "ulp": "ask·[encryption] ton·tech lon·det"},
    {"id": "qa-08", "cat": "knowledge_qa", "lang": "en",
     "natural": "Explain how vaccines work, include the immune response process",
     "ulp": "ask·[vaccins] lon·det akt·[réponse immunitaire]"},

    # ── 8. CODING (10) ──
    {"id": "code-01", "cat": "coding", "lang": "en",
     "natural": "Write a Python function that sorts a list of dictionaries by a given key",
     "ulp": "impl·src [Python fonction tri dicts par clé]"},
    {"id": "code-02", "cat": "coding", "lang": "en",
     "natural": "Fix the bug in this JavaScript code",
     "ulp": "optim tgt·src lang·[JavaScript]"},
    {"id": "code-03", "cat": "coding", "lang": "fr",
     "natural": "Écris une requête SQL qui joint ces 3 tables et filtre les résultats",
     "ulp": "impl·src [SQL jointure 3 tables avec filtre]"},
    {"id": "code-04", "cat": "coding", "lang": "en",
     "natural": "Create a REST API endpoint in Node.js for user authentication with JWT",
     "ulp": "impl·src [REST API auth JWT Node.js]"},
    {"id": "code-05", "cat": "coding", "lang": "en",
     "natural": "Write unit tests for this function",
     "ulp": "impl·test tgt·src"},
    {"id": "code-06", "cat": "coding", "lang": "en",
     "natural": "Optimize this database query, it's running too slowly",
     "ulp": "optim tgt·src akt·[perf]"},
    {"id": "code-07", "cat": "coding", "lang": "en",
     "natural": "Convert this Python 2 code to Python 3",
     "ulp": "conv·[Python 2]·[Python 3] tgt·src"},
    {"id": "code-08", "cat": "coding", "lang": "en",
     "natural": "Write a regex that validates email addresses",
     "ulp": "impl·src [regex validation email]"},
    {"id": "code-09", "cat": "coding", "lang": "en",
     "natural": "Refactor this code to follow SOLID principles",
     "ulp": "rew tgt·src akt·[SOLID]"},
    {"id": "code-10", "cat": "coding", "lang": "en",
     "natural": "Create a Docker compose file for a web app with a PostgreSQL database",
     "ulp": "impl·src [Docker compose web app PostgreSQL]"},

    # ── 9. EMAILS (8) ──
    {"id": "email-01", "cat": "email_writing", "lang": "fr",
     "natural": "Écris un email professionnel pour relancer mon client sur le paiement",
     "ulp": "gen·email ton·pro tgt·[client relance paiement]"},
    {"id": "email-02", "cat": "email_writing", "lang": "en",
     "natural": "Write a follow-up email after a job interview, keep it professional and grateful",
     "ulp": "gen·email ton·pro akt·[follow-up interview] ton·pol"},
    {"id": "email-03", "cat": "email_writing", "lang": "en",
     "natural": "Draft an apology email to a customer for a delayed shipment",
     "ulp": "gen·email ton·pro pol akt·[excuses retard livraison] tgt·[client]"},
    {"id": "email-04", "cat": "email_writing", "lang": "en",
     "natural": "Write a cold outreach email for a SaaS product, keep it short and compelling",
     "ulp": "gen·email ton·pro lon·short akt·[outreach SaaS]"},
    {"id": "email-05", "cat": "email_writing", "lang": "fr",
     "natural": "Rédige un email pour demander des congés du 15 au 22 juillet",
     "ulp": "gen·email ton·pro akt·[demande congés 15-22 juillet]"},
    {"id": "email-06", "cat": "email_writing", "lang": "en",
     "natural": "Compose a resignation letter, professional and positive tone",
     "ulp": "gen·[lettre démission] ton·pro ton·ami"},
    {"id": "email-07", "cat": "email_writing", "lang": "en",
     "natural": "Write a notification email about scheduled system maintenance this weekend",
     "ulp": "gen·email ton·pro akt·[notification maintenance système weekend]"},
    {"id": "email-08", "cat": "email_writing", "lang": "en",
     "natural": "Compose an email declining a project proposal politely, suggest alternatives",
     "ulp": "gen·email ton·pol akt·[refus proposition] gen·[alternatives]"},

    # ── 10. CRÉATIF (10) ──
    {"id": "crea-01", "cat": "creative_writing", "lang": "fr",
     "natural": "Écris une histoire courte de science-fiction avec un twist final",
     "ulp": "gen·nar·sci lon·short fmt·[twist fin]"},
    {"id": "crea-02", "cat": "creative_writing", "lang": "en",
     "natural": "Write a poem about the ocean at sunset",
     "ulp": "gen·[poème océan coucher de soleil]"},
    {"id": "crea-03", "cat": "creative_writing", "lang": "en",
     "natural": "Write a love letter from a robot to a human, funny tone",
     "ulp": "gen·[lettre amour robot humain] ton·fun"},
    {"id": "crea-04", "cat": "creative_writing", "lang": "fr",
     "natural": "Écris un dialogue entre un chat et un chien qui débattent de philosophie",
     "ulp": "gen·nar [dialogue chat chien philosophie]"},
    {"id": "crea-05", "cat": "creative_writing", "lang": "en",
     "natural": "Write a 500-word story about a time traveler who can only go 5 minutes into the future",
     "ulp": "gen·nar lon·[500w] [voyageur temporel 5 min dans le futur]"},
    {"id": "crea-06", "cat": "creative_writing", "lang": "en",
     "natural": "Create a plot summary for a movie about AI becoming conscious",
     "ulp": "gen·[synopsis film IA consciente] lon·par"},
    {"id": "crea-07", "cat": "creative_writing", "lang": "en",
     "natural": "Write a bedtime story for a 5-year-old about a brave little robot",
     "ulp": "gen·nar pub·[enfant 5 ans] [petit robot courageux]"},
    {"id": "crea-08", "cat": "creative_writing", "lang": "en",
     "natural": "Write a breaking news article from the year 2100",
     "ulp": "gen·[article breaking news] akt·[an 2100] ton·pro"},
    {"id": "crea-09", "cat": "creative_writing", "lang": "fr",
     "natural": "Imagine le journal intime de la première IA à passer le test de Turing",
     "ulp": "gen·nar [journal intime première IA test de Turing]"},
    {"id": "crea-10", "cat": "creative_writing", "lang": "en",
     "natural": "Write a motivational speech for robots entering the workforce, humorous tone",
     "ulp": "gen·[discours motivationnel robots] ton·fun"},

    # ── 11. REFORMULATION (8) ──
    {"id": "rew-01", "cat": "rewrite", "lang": "en",
     "natural": "Rewrite this paragraph in simpler terms",
     "ulp": "rew tgt·txt ton·simp"},
    {"id": "rew-02", "cat": "rewrite", "lang": "fr",
     "natural": "Reformule ce texte pour un public non technique",
     "ulp": "rew tgt·txt pub·[non technique]"},
    {"id": "rew-03", "cat": "rewrite", "lang": "en",
     "natural": "Paraphrase this text to avoid plagiarism",
     "ulp": "rew tgt·txt akt·[paraphrase]"},
    {"id": "rew-04", "cat": "rewrite", "lang": "en",
     "natural": "Make this more formal and professional",
     "ulp": "rew tgt·txt ton·form ton·pro"},
    {"id": "rew-05", "cat": "rewrite", "lang": "en",
     "natural": "Rewrite this code to follow SOLID principles and add comments",
     "ulp": "rew tgt·src akt·[SOLID] fmt·[commenté]"},
    {"id": "rew-06", "cat": "rewrite", "lang": "fr",
     "natural": "Simplifie ce texte juridique pour que n'importe qui puisse comprendre",
     "ulp": "simp tgt·txt pub·[grand public]"},
    {"id": "rew-07", "cat": "rewrite", "lang": "en",
     "natural": "Rewrite this email to be shorter and more direct",
     "ulp": "rew tgt·txt lon·short ton·pro"},
    {"id": "rew-08", "cat": "rewrite", "lang": "en",
     "natural": "Convert this technical documentation into a beginner-friendly tutorial",
     "ulp": "rew tgt·doc pub·[débutant] fmt·step"},

    # ── 12. CONVERSION / FORMATAGE (8) ──
    {"id": "conv-01", "cat": "conversion", "lang": "en",
     "natural": "Convert this JSON to CSV",
     "ulp": "conv·json·csv tgt·dat"},
    {"id": "conv-02", "cat": "conversion", "lang": "en",
     "natural": "Format this data as a markdown table",
     "ulp": "fmt·tbl·md tgt·dat"},
    {"id": "conv-03", "cat": "conversion", "lang": "en",
     "natural": "Convert this text into bullet points",
     "ulp": "fmt·bul tgt·txt"},
    {"id": "conv-04", "cat": "conversion", "lang": "fr",
     "natural": "Mets ces données dans un tableau avec colonnes Nom, Date, Montant",
     "ulp": "fmt·tbl tgt·dat akt·[Nom|Date|Montant]"},
    {"id": "conv-05", "cat": "conversion", "lang": "en",
     "natural": "Restructure this essay as a step-by-step guide",
     "ulp": "rew tgt·txt fmt·step"},
    {"id": "conv-06", "cat": "conversion", "lang": "en",
     "natural": "Convert this meeting notes into a structured report with sections",
     "ulp": "conv tgt·txt fmt·rap"},
    {"id": "conv-07", "cat": "conversion", "lang": "en",
     "natural": "Format this code output as a readable HTML page",
     "ulp": "fmt·html tgt·src"},
    {"id": "conv-08", "cat": "conversion", "lang": "en",
     "natural": "Turn this list of features into a comparison table",
     "ulp": "fmt·tbl tgt·txt akt·[comparaison features]"},
]

# ============================================
# BENCHMARK
# ============================================
print("=" * 70)
print("ULP BENCHMARK — 100 TRADUCTIONS (tiktoken cl100k_base)")
print("=" * 70)

results = []
cat_stats = {}

for p in pairs:
    nat_tk = tk(p["natural"])
    ulp_tk = tk(p["ulp"])
    ratio = round(nat_tk / ulp_tk, 2) if ulp_tk > 0 else 0
    saving_pct = round((1 - ulp_tk / nat_tk) * 100, 1) if nat_tk > 0 else 0
    
    result = {
        "id": p["id"],
        "category": p["cat"],
        "source_lang": p["lang"],
        "natural": p["natural"],
        "ulp": p["ulp"],
        "tokens_natural": nat_tk,
        "tokens_ulp": ulp_tk,
        "ratio": ratio,
        "saving_pct": saving_pct,
    }
    results.append(result)
    
    cat = p["cat"]
    if cat not in cat_stats:
        cat_stats[cat] = {"count": 0, "total_nat": 0, "total_ulp": 0, "ratios": []}
    cat_stats[cat]["count"] += 1
    cat_stats[cat]["total_nat"] += nat_tk
    cat_stats[cat]["total_ulp"] += ulp_tk
    cat_stats[cat]["ratios"].append(ratio)

# Affichage détaillé
current_cat = ""
for r in results:
    if r["category"] != current_cat:
        current_cat = r["category"]
        print(f"\n── {current_cat.upper()} ──")
    
    print(f"  {r['id']:10s} │ NL: {r['tokens_natural']:3d} tk │ ULP: {r['tokens_ulp']:3d} tk │ ratio: {r['ratio']:5.2f}x │ -{r['saving_pct']:4.1f}% │ {r['source_lang']}")

# Statistiques par catégorie
print(f"\n{'=' * 70}")
print("RÉSULTATS PAR CATÉGORIE")
print(f"{'=' * 70}\n")

total_nat = 0
total_ulp = 0

print(f"  {'Catégorie':20s} │ {'N':>3s} │ {'NL moy':>7s} │ {'ULP moy':>7s} │ {'Ratio':>6s} │ {'Éco.':>5s} │ {'Min':>5s} │ {'Max':>5s}")
print(f"  {'─' * 20}─┼─{'─' * 3}─┼─{'─' * 7}─┼─{'─' * 7}─┼─{'─' * 6}─┼─{'─' * 5}─┼─{'─' * 5}─┼─{'─' * 5}")

for cat in sorted(cat_stats.keys()):
    s = cat_stats[cat]
    avg_nat = s["total_nat"] / s["count"]
    avg_ulp = s["total_ulp"] / s["count"]
    avg_ratio = sum(s["ratios"]) / len(s["ratios"])
    eco = (1 - avg_ulp / avg_nat) * 100
    min_r = min(s["ratios"])
    max_r = max(s["ratios"])
    total_nat += s["total_nat"]
    total_ulp += s["total_ulp"]
    
    print(f"  {cat:20s} │ {s['count']:3d} │ {avg_nat:6.1f}  │ {avg_ulp:6.1f}  │ {avg_ratio:5.2f}x │ {eco:4.1f}% │ {min_r:4.1f}x │ {max_r:4.1f}x")

# Global
global_ratio = total_nat / total_ulp if total_ulp > 0 else 0
global_eco = (1 - total_ulp / total_nat) * 100 if total_nat > 0 else 0
all_ratios = [r["ratio"] for r in results]

print(f"\n  {'─' * 80}")
print(f"  {'GLOBAL':20s} │ {len(results):3d} │ {total_nat/len(results):6.1f}  │ {total_ulp/len(results):6.1f}  │ {global_ratio:5.2f}x │ {global_eco:4.1f}% │ {min(all_ratios):4.1f}x │ {max(all_ratios):4.1f}x")

print(f"\n{'=' * 70}")
print("RÉSUMÉ")
print(f"{'=' * 70}")
print(f"\n  Paires testées        : {len(results)}")
print(f"  Tokens NL total       : {total_nat:,}")
print(f"  Tokens ULP total      : {total_ulp:,}")
print(f"  Ratio global          : {global_ratio:.2f}x")
print(f"  Économie globale      : {global_eco:.1f}%")
print(f"  Meilleur ratio        : {max(all_ratios):.2f}x")
print(f"  Pire ratio            : {min(all_ratios):.2f}x")
print(f"  Médiane               : {sorted(all_ratios)[len(all_ratios)//2]:.2f}x")

# Sauvegarder
output = {
    "tokenizer": "cl100k_base (tiktoken)",
    "pairs_count": len(results),
    "total_tokens_natural": total_nat,
    "total_tokens_ulp": total_ulp,
    "global_ratio": round(global_ratio, 2),
    "global_saving_pct": round(global_eco, 1),
    "median_ratio": round(sorted(all_ratios)[len(all_ratios)//2], 2),
    "min_ratio": round(min(all_ratios), 2),
    "max_ratio": round(max(all_ratios), 2),
    "by_category": {
        cat: {
            "count": s["count"],
            "avg_tokens_natural": round(s["total_nat"] / s["count"], 1),
            "avg_tokens_ulp": round(s["total_ulp"] / s["count"], 1),
            "avg_ratio": round(sum(s["ratios"]) / len(s["ratios"]), 2),
            "min_ratio": round(min(s["ratios"]), 2),
            "max_ratio": round(max(s["ratios"]), 2),
        }
        for cat, s in cat_stats.items()
    },
    "pairs": results,
}

with open("ulp-benchmark-100.json", "w", encoding="utf-8") as f:
    json.dump(output, f, ensure_ascii=False, indent=2)

print(f"\n✓ Résultats sauvegardés dans ulp-benchmark-100.json")
