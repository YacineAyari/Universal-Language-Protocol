# ULP — 100 traductions exemples (Langue naturelle → ULP)

## À propos

Ce document présente 100 traductions de requêtes réelles en ULP, réparties sur les 12 catégories identifiées dans l'analyse du corpus LMSYS-Chat-1M (Phase 1.1). Chaque exemple inclut :

- La requête en langue naturelle (FR, EN, ES, DE)
- L'expression ULP équivalente
- L'estimation de tokens (langue naturelle vs ULP)
- Le ratio de compression

Ces traductions servent de **validation de la grammaire v0.1** et de **socle pour le dataset de fine-tuning** (Phase 2).

### Convention

- `~Ntk` = estimation approximative du nombre de tokens
- Les expressions ULP suivent strictement la grammaire v0.1
- Le contenu entre `[ ]` est du littéral non interprété

---

## 1. Commandes structurées — Résumé (10 exemples)

### 1.1
```
FR : Résume ce texte en 3 points clés
ULP: sum tgt·txt lon·tri·nod
FR ~10tk → ULP ~5tk (2.0x)
```

### 1.2
```
EN : Give me a TLDR of this article in one paragraph
ULP: sum tgt·txt lon·par
EN ~12tk → ULP ~4tk (3.0x)
```

### 1.3
```
FR : Fais-moi un résumé détaillé de ce document de 50 pages
ULP: sum tgt·doc lon·det
FR ~14tk → ULP ~4tk (3.5x)
```

### 1.4
```
EN : Summarize the following meeting transcript, extract action items, and list the key decisions
ULP: sum tgt·txt ; ext·[action items] ; list·[decisions]
EN ~16tk → ULP ~8tk (2.0x)
```

### 1.5
```
ES : Resume este texto en 5 puntos principales en español
ULP: sum tgt·txt lon·pent·nod lang·esp
ES ~12tk → ULP ~6tk (2.0x)
```

### 1.6
```
EN : Can you please summarize this long email thread and highlight the most important points?
ULP: sum tgt·txt ; ext·[points importants]
EN ~16tk → ULP ~5tk (3.2x)
```

### 1.7
```
FR : Résume ce rapport en un paragraphe concis pour mon manager
ULP: sum tgt·doc lon·par ton·pro pub·[manager]
FR ~14tk → ULP ~7tk (2.0x)
```

### 1.8
```
EN : Condense this 2000-word article into a 200-word summary
ULP: sum tgt·txt lon·[200w]
EN ~12tk → ULP ~4tk (3.0x)
```

### 1.9
```
DE : Fasse diesen Text in 3 Hauptpunkten zusammen
ULP: sum tgt·txt lon·tri·nod
DE ~10tk → ULP ~5tk (2.0x)
```

### 1.10
```
EN : Summarize this paper and format the summary as bullet points
ULP: sum tgt·doc fmt·bul
EN ~12tk → ULP ~4tk (3.0x)
```

---

## 2. Traduction (10 exemples)

### 2.1
```
FR : Traduis ce texte en anglais
ULP: trad·eng tgt·txt
FR ~8tk → ULP ~3tk (2.7x)
```

### 2.2
```
EN : Translate the following from French to English, keep the formal tone
ULP: trad·fra·eng tgt·txt ton·form
EN ~12tk → ULP ~5tk (2.4x)
```

### 2.3
```
FR : Traduis ce paragraphe en espagnol et adapte-le pour un public latino-américain
ULP: trad·esp tgt·txt pub·[latino-américain]
FR ~16tk → ULP ~5tk (3.2x)
```

### 2.4
```
EN : Translate this email to German, professional tone
ULP: trad·ger tgt·txt ton·pro
EN ~9tk → ULP ~4tk (2.25x)
```

### 2.5
```
FR : Traduis ce document technique du français vers l'anglais sans simplifier le vocabulaire
ULP: trad·fra·eng tgt·doc ton·tech neg·simp
FR ~14tk → ULP ~6tk (2.3x)
```

### 2.6
```
EN : Can you translate this to Italian and keep it concise?
ULP: trad·ita tgt·txt lon·short
EN ~11tk → ULP ~4tk (2.75x)
```

### 2.7
```
ES : Traduce este párrafo al inglés manteniendo el tono formal
ULP: trad·eng tgt·txt ton·form
ES ~11tk → ULP ~4tk (2.75x)
```

### 2.8
```
EN : Translate this legal contract from English to French, maintaining legal precision
ULP: trad·eng·fra tgt·doc ton·tech lim·[précision juridique]
EN ~14tk → ULP ~7tk (2.0x)
```

### 2.9
```
FR : Traduis en anglais puis simplifie pour un public non technique
ULP: trad·eng tgt·txt ; simp pub·[non technique]
FR ~14tk → ULP ~6tk (2.3x)
```

### 2.10
```
EN : Translate this text to Portuguese and Korean
ULP: trad·por tgt·txt ; trad·kor tgt·txt
EN ~10tk → ULP ~6tk (1.7x)
```

---

## 3. Classification / Analyse de sentiment (10 exemples)

### 3.1
```
FR : Analyse le sentiment de ce texte et classe-le en positif, négatif ou neutre
ULP: eval·emo tgt·txt cls·[pos|neg|neu]
FR ~18tk → ULP ~5tk (3.6x)
```

### 3.2
```
EN : Classify this email as spam or not spam
ULP: cls·[spam|ham] tgt·txt
EN ~9tk → ULP ~3tk (3.0x)
```

### 3.3
```
EN : Tag this article with relevant keywords, maximum 10 tags
ULP: cls tgt·txt ext·[keywords] lon·dek
EN ~12tk → ULP ~5tk (2.4x)
```

### 3.4
```
FR : Détermine si ce commentaire est sarcastique ou sincère
ULP: cls·[sarcastique|sincère] tgt·txt
FR ~11tk → ULP ~3tk (3.7x)
```

### 3.5
```
EN : Rate the urgency of this support ticket from 1 to 5
ULP: rank·[1:pent] tgt·txt akt·[urgence]
EN ~13tk → ULP ~5tk (2.6x)
```

### 3.6
```
EN : Analyze the tone of this message — is it formal, casual, or aggressive?
ULP: eval·emo tgt·txt cls·[form|inf|agressif]
EN ~14tk → ULP ~5tk (2.8x)
```

### 3.7
```
FR : Classe ces avis clients par sentiment et donne un score de confiance entre 0 et 1
ULP: eval·emo tgt·txt cls·[pos|neg|neu] rank·[0:1]
FR ~18tk → ULP ~6tk (3.0x)
```

### 3.8
```
EN : Determine the language of this text
ULP: cls·lang tgt·txt
EN ~7tk → ULP ~3tk (2.3x)
```

### 3.9
```
EN : Classify this bug report by severity: critical, major, minor, trivial
ULP: cls·[critique|majeur|mineur|trivial] tgt·txt
EN ~13tk → ULP ~4tk (3.25x)
```

### 3.10
```
EN : Score this resume against the job description on a scale of 1-10
ULP: rank·[1:dek] cmp tgt·[resume] tgt·[job description]
EN ~15tk → ULP ~7tk (2.1x)
```

---

## 4. Extraction (8 exemples)

### 4.1
```
EN : Extract all email addresses from this text
ULP: ext·[email] tgt·txt
EN ~8tk → ULP ~3tk (2.7x)
```

### 4.2
```
FR : Extrais les chiffres clés et les dates de ce rapport
ULP: ext·[chiffres|dates] tgt·doc
FR ~12tk → ULP ~3tk (4.0x)
```

### 4.3
```
EN : Pull out the key dates, names, and locations mentioned in this article
ULP: ext·[date|nom|lieu] tgt·txt
EN ~14tk → ULP ~3tk (4.7x)
```

### 4.4
```
EN : Extract action items from this meeting transcript and assign priorities
ULP: ext·[action items] tgt·txt ; rank·[1:tri]
EN ~12tk → ULP ~6tk (2.0x)
```

### 4.5
```
FR : Trouve tous les termes techniques dans ce paragraphe et définis-les
ULP: ext·[termes techniques] tgt·txt ; gen·[définitions] fmt·tbl
FR ~14tk → ULP ~6tk (2.3x)
```

### 4.6
```
EN : Get the phone numbers and addresses from this contact list
ULP: ext·[tel|adresse] tgt·txt
EN ~12tk → ULP ~3tk (4.0x)
```

### 4.7
```
EN : List all the companies mentioned in this article with their roles
ULP: ext·[entreprises|rôles] tgt·txt fmt·tbl
EN ~13tk → ULP ~4tk (3.25x)
```

### 4.8
```
FR : Extrais les arguments pour et contre mentionnés dans ce texte
ULP: ext·[arguments pour|arguments contre] tgt·txt
FR ~13tk → ULP ~4tk (3.25x)
```

---

## 5. Prompts système (10 exemples)

### 5.1
```
FR : Tu es un assistant spécialisé en droit français. Réponds de manière précise et cite tes sources. Si tu n'es pas sûr, dis-le clairement. Ne donne jamais de conseil juridique définitif. Réponds en français. Utilise un ton professionnel.
ULP: imag·rol·exp·jur·fra ton·pro cert·exp neg·def lang·fra
FR ~55tk → ULP ~8tk (6.9x)
```

### 5.2
```
EN : You are a helpful coding assistant. Always provide code examples. Use Python unless specified otherwise. Include comments in the code. If the question is ambiguous, ask for clarification before coding.
ULP: imag·rol·exp·dev impl·src lang·[Python] fmt·[code commenté] cond·[ambigu] ask
EN ~38tk → ULP ~9tk (4.2x)
```

### 5.3
```
EN : You are a medical information assistant. Never diagnose conditions. Always recommend consulting a healthcare professional. Use clear, non-technical language.
ULP: imag·rol·exp·med neg·[diagnostic] lim·[recommander professionnel] ton·simp
EN ~28tk → ULP ~7tk (4.0x)
```

### 5.4
```
EN : Act as a senior software architect. Review code for best practices, security vulnerabilities, and performance issues. Be direct and concise.
ULP: imag·rol·exp·dev eval tgt·src akt·[best practices|sécurité|perf] ton·pro lon·short
EN ~25tk → ULP ~9tk (2.8x)
```

### 5.5
```
FR : Tu es un professeur de mathématiques patient. Explique étape par étape. Utilise des analogies simples. Vérifie la compréhension avant de passer à la suite.
ULP: imag·rol·exp·edu·[maths] ton·ami fmt·step ton·simp
FR ~28tk → ULP ~7tk (4.0x)
```

### 5.6
```
EN : You are an expert data analyst. Respond with insights, not just data. Use visualizations when helpful. Highlight trends and anomalies.
ULP: imag·rol·exp·dat eval akt·[insights|trends|anomalies] fmt·[visualisations]
EN ~25tk → ULP ~7tk (3.6x)
```

### 5.7
```
EN : Act as a product manager. Prioritize features based on user impact and effort. Use RICE or MoSCoW frameworks. Be data-driven.
ULP: imag·rol·exp·[product manager] eval akt·[priorité features] fmt·[RICE|MoSCoW] ton·tech
EN ~25tk → ULP ~9tk (2.8x)
```

### 5.8
```
FR : Tu es un coach sportif. Adapte tes recommandations au niveau de l'utilisateur. Insiste sur la sécurité. Propose des alternatives.
ULP: imag·rol·exp·[coach sport] pub·usr ton·ami lim·[sécurité] akt·[alternatives]
FR ~24tk → ULP ~8tk (3.0x)
```

### 5.9
```
EN : You are a translator specializing in legal documents. Maintain legal precision. Flag terms with different meanings across jurisdictions.
ULP: imag·rol·exp·jur trad ton·tech lim·[précision juridique] akt·[termes ambigus]
EN ~22tk → ULP ~8tk (2.75x)
```

### 5.10
```
EN : You are a creative writing coach. Give constructive feedback. Highlight strengths and areas for improvement. Suggest techniques.
ULP: imag·rol·exp·[écriture créative] eval ton·ami akt·[forces|améliorations|techniques]
EN ~22tk → ULP ~7tk (3.1x)
```

---

## 6. Chaînes multi-étapes (10 exemples)

### 6.1
```
FR : Lis ce document, résume-le en 5 points, puis traduis le résumé en anglais
ULP: pars tgt·doc ; sum lon·pent·nod ; trad·eng
FR ~18tk → ULP ~7tk (2.6x)
```

### 6.2
```
EN : Analyze this dataset, find the top 3 trends, and create a brief report
ULP: eval tgt·dat ; ext·[trends] lon·tri ; gen·rap lon·short
EN ~14tk → ULP ~8tk (1.75x)
```

### 6.3
```
EN : Read this code, find the bugs, fix them, and explain what you changed
ULP: pars tgt·src ; ext·[bugs] ; optim ; gen·rap·[changements]
EN ~16tk → ULP ~7tk (2.3x)
```

### 6.4
```
EN : Take this meeting transcript, extract action items, assign priorities, format as a table
ULP: pars tgt·txt ; ext·[action items] ; rank·[1:tri] ; fmt·tbl
EN ~16tk → ULP ~8tk (2.0x)
```

### 6.5
```
EN : Summarize this article, then write 3 tweets promoting it
ULP: sum tgt·txt ; gen·[tweets] lon·tri
EN ~11tk → ULP ~5tk (2.2x)
```

### 6.6
```
EN : Parse this JSON, validate the schema, fix any errors, and format it nicely
ULP: pars·json tgt·txt ; valid·[schema] ; optim ; fmt·json
EN ~16tk → ULP ~7tk (2.3x)
```

### 6.7
```
FR : Analyse ces retours clients, catégorise-les, identifie les thèmes communs et propose des améliorations
ULP: eval tgt·txt ; cls·[thèmes] ; ext·[thèmes communs] ; gen·[améliorations]
FR ~18tk → ULP ~8tk (2.25x)
```

### 6.8
```
FR : Traduis ce texte en anglais, puis simplifie-le pour un public non technique, puis formate en bullet points
ULP: trad·eng tgt·txt ; simp pub·[non technique] ; fmt·bul
FR ~22tk → ULP ~7tk (3.1x)
```

### 6.9
```
EN : Read this resume, compare it to the job description, rate the match 1-10, and explain
ULP: pars tgt·[resume] ; cmp tgt·[job description] ; rank·[1:dek] ; gen·rap
EN ~18tk → ULP ~8tk (2.25x)
```

### 6.10
```
EN : Clean this data, compute averages, generate a summary table, then write a 1-paragraph analysis
ULP: optim tgt·dat ; eval·[moyennes] ; fmt·tbl ; gen·rap lon·par
EN ~18tk → ULP ~8tk (2.25x)
```

---

## 7. Questions de connaissance (8 exemples)

### 7.1
```
EN : What is quantum computing?
ULP: ask·[quantum computing]
EN ~5tk → ULP ~3tk (1.7x)
```

### 7.2
```
EN : Explain the difference between TCP and UDP
ULP: cmp·[TCP|UDP]
EN ~9tk → ULP ~3tk (3.0x)
```

### 7.3
```
FR : Comment fonctionne la photosynthèse ? Explique simplement.
ULP: ask·[photosynthèse] ton·simp
FR ~10tk → ULP ~3tk (3.3x)
```

### 7.4
```
EN : Explain blockchain like I'm 5
ULP: ask·[blockchain] pub·[enfant 5 ans]
EN ~8tk → ULP ~4tk (2.0x)
```

### 7.5
```
EN : What are the main differences between SQL and NoSQL databases?
ULP: cmp·[SQL|NoSQL]
EN ~11tk → ULP ~3tk (3.7x)
```

### 7.6
```
FR : Qu'est-ce que la relativité générale ? Explique en termes simples avec des analogies.
ULP: ask·[relativité générale] ton·simp fmt·[analogies]
FR ~16tk → ULP ~5tk (3.2x)
```

### 7.7
```
EN : How does encryption work? Give me a technical explanation.
ULP: ask·[encryption] ton·tech lon·det
EN ~10tk → ULP ~4tk (2.5x)
```

### 7.8
```
EN : Explain how vaccines work, include the immune response process
ULP: ask·[vaccins] lon·det akt·[réponse immunitaire]
EN ~11tk → ULP ~4tk (2.75x)
```

---

## 8. Coding (10 exemples)

### 8.1
```
EN : Write a Python function that sorts a list of dictionaries by a given key
ULP: impl·src [Python fonction tri dicts par clé]
EN ~14tk → ULP ~5tk (2.8x)
```

### 8.2
```
EN : Fix the bug in this JavaScript code
ULP: optim tgt·src lang·[JavaScript]
EN ~9tk → ULP ~4tk (2.25x)
```

### 8.3
```
FR : Écris une requête SQL qui joint ces 3 tables et filtre les résultats
ULP: impl·src [SQL jointure 3 tables avec filtre]
FR ~15tk → ULP ~5tk (3.0x)
```

### 8.4
```
EN : Create a REST API endpoint in Node.js for user authentication with JWT
ULP: impl·src [REST API auth JWT Node.js]
EN ~14tk → ULP ~5tk (2.8x)
```

### 8.5
```
EN : Write unit tests for this function
ULP: impl·test tgt·src
EN ~7tk → ULP ~3tk (2.3x)
```

### 8.6
```
EN : Optimize this database query, it's running too slowly
ULP: optim tgt·src akt·[perf]
EN ~10tk → ULP ~4tk (2.5x)
```

### 8.7
```
EN : Convert this Python 2 code to Python 3
ULP: conv·[Python 2]·[Python 3] tgt·src
EN ~10tk → ULP ~4tk (2.5x)
```

### 8.8
```
EN : Write a regex that validates email addresses
ULP: impl·src [regex validation email]
EN ~8tk → ULP ~4tk (2.0x)
```

### 8.9
```
EN : Refactor this code to follow SOLID principles
ULP: rew tgt·src akt·[SOLID]
EN ~9tk → ULP ~4tk (2.25x)
```

### 8.10
```
EN : Create a Docker compose file for a web app with a PostgreSQL database
ULP: impl·src [Docker compose web app PostgreSQL]
EN ~14tk → ULP ~5tk (2.8x)
```

---

## 9. Écriture d'emails (8 exemples)

### 9.1
```
FR : Écris un email professionnel pour relancer mon client sur le paiement
ULP: gen·email ton·pro tgt·[client relance paiement]
FR ~14tk → ULP ~5tk (2.8x)
```

### 9.2
```
EN : Write a follow-up email after a job interview, keep it professional and grateful
ULP: gen·email ton·pro akt·[follow-up interview] ton·pol
EN ~15tk → ULP ~6tk (2.5x)
```

### 9.3
```
EN : Draft an apology email to a customer for a delayed shipment
ULP: gen·email ton·pro pol akt·[excuses retard livraison] tgt·[client]
EN ~13tk → ULP ~7tk (1.9x)
```

### 9.4
```
EN : Write a cold outreach email for a SaaS product, keep it short and compelling
ULP: gen·email ton·pro lon·short akt·[outreach SaaS]
EN ~15tk → ULP ~5tk (3.0x)
```

### 9.5
```
FR : Rédige un email pour demander des congés du 15 au 22 juillet
ULP: gen·email ton·pro akt·[demande congés 15-22 juillet]
FR ~14tk → ULP ~5tk (2.8x)
```

### 9.6
```
EN : Compose a resignation letter, professional and positive tone
ULP: gen·[lettre démission] ton·pro ton·ami
EN ~10tk → ULP ~4tk (2.5x)
```

### 9.7
```
EN : Write a notification email about scheduled system maintenance this weekend
ULP: gen·email ton·pro akt·[notification maintenance système weekend]
EN ~12tk → ULP ~5tk (2.4x)
```

### 9.8
```
EN : Compose an email declining a project proposal politely, suggest alternatives
ULP: gen·email ton·pol akt·[refus proposition] gen·[alternatives]
EN ~12tk → ULP ~6tk (2.0x)
```

---

## 10. Écriture créative (10 exemples)

### 10.1
```
FR : Écris une histoire courte de science-fiction avec un twist final
ULP: gen·nar·sci lon·short fmt·[twist fin]
FR ~14tk → ULP ~5tk (2.8x)
```

### 10.2
```
EN : Write a poem about the ocean at sunset
ULP: gen·[poème océan coucher de soleil]
EN ~9tk → ULP ~4tk (2.25x)
```

### 10.3
```
EN : Write a love letter from a robot to a human, funny tone
ULP: gen·[lettre amour robot→humain] ton·fun
EN ~13tk → ULP ~4tk (3.25x)
```

### 10.4
```
FR : Écris un dialogue entre un chat et un chien qui débattent de philosophie
ULP: gen·nar [dialogue chat chien philosophie]
FR ~14tk → ULP ~4tk (3.5x)
```

### 10.5
```
EN : Write a 500-word story about a time traveler who can only go 5 minutes into the future
ULP: gen·nar lon·[500w] [voyageur temporel 5 min dans le futur]
EN ~18tk → ULP ~6tk (3.0x)
```

### 10.6
```
EN : Create a plot summary for a movie about AI becoming conscious
ULP: gen·[synopsis film IA consciente] lon·par
EN ~12tk → ULP ~5tk (2.4x)
```

### 10.7
```
EN : Write a bedtime story for a 5-year-old about a brave little robot
ULP: gen·nar pub·[enfant 5 ans] [petit robot courageux]
EN ~14tk → ULP ~5tk (2.8x)
```

### 10.8
```
EN : Write a breaking news article from the year 2100
ULP: gen·[article breaking news] akt·[an 2100] ton·pro
EN ~11tk → ULP ~5tk (2.2x)
```

### 10.9
```
FR : Imagine le journal intime de la première IA à passer le test de Turing
ULP: gen·nar [journal intime première IA test de Turing]
FR ~16tk → ULP ~5tk (3.2x)
```

### 10.10
```
EN : Write a motivational speech for robots entering the workforce, humorous tone
ULP: gen·[discours motivationnel robots] ton·fun
EN ~13tk → ULP ~4tk (3.25x)
```

---

## 11. Reformulation / Réécriture (8 exemples)

### 11.1
```
EN : Rewrite this paragraph in simpler terms
ULP: rew tgt·txt ton·simp
EN ~8tk → ULP ~3tk (2.7x)
```

### 11.2
```
FR : Reformule ce texte pour un public non technique
ULP: rew tgt·txt pub·[non technique]
FR ~10tk → ULP ~4tk (2.5x)
```

### 11.3
```
EN : Paraphrase this text to avoid plagiarism
ULP: rew tgt·txt akt·[paraphrase]
EN ~8tk → ULP ~4tk (2.0x)
```

### 11.4
```
EN : Make this more formal and professional
ULP: rew tgt·txt ton·form ton·pro
EN ~7tk → ULP ~4tk (1.75x)
```

### 11.5
```
EN : Rewrite this code to follow SOLID principles and add comments
ULP: rew tgt·src akt·[SOLID] fmt·[commenté]
EN ~12tk → ULP ~5tk (2.4x)
```

### 11.6
```
FR : Simplifie ce texte juridique pour que n'importe qui puisse comprendre
ULP: simp tgt·txt pub·[grand public]
FR ~14tk → ULP ~4tk (3.5x)
```

### 11.7
```
EN : Rewrite this email to be shorter and more direct
ULP: rew tgt·txt lon·short ton·pro
EN ~11tk → ULP ~4tk (2.75x)
```

### 11.8
```
EN : Convert this technical documentation into a beginner-friendly tutorial
ULP: rew tgt·doc pub·[débutant] fmt·step
EN ~11tk → ULP ~5tk (2.2x)
```

---

## 12. Conversion / Formatage (8 exemples)

### 12.1
```
EN : Convert this JSON to CSV
ULP: conv·json·csv tgt·dat
EN ~7tk → ULP ~3tk (2.3x)
```

### 12.2
```
EN : Format this data as a markdown table
ULP: fmt·tbl·md tgt·dat
EN ~8tk → ULP ~3tk (2.7x)
```

### 12.3
```
EN : Convert this text into bullet points
ULP: fmt·bul tgt·txt
EN ~7tk → ULP ~3tk (2.3x)
```

### 12.4
```
FR : Mets ces données dans un tableau avec colonnes Nom, Date, Montant
ULP: fmt·tbl tgt·dat akt·[Nom|Date|Montant]
FR ~14tk → ULP ~4tk (3.5x)
```

### 12.5
```
EN : Restructure this essay as a step-by-step guide
ULP: rew tgt·txt fmt·step
EN ~9tk → ULP ~3tk (3.0x)
```

### 12.6
```
EN : Convert this meeting notes into a structured report with sections
ULP: conv tgt·txt fmt·rap
EN ~11tk → ULP ~3tk (3.7x)
```

### 12.7
```
EN : Format this code output as a readable HTML page
ULP: fmt·html tgt·src
EN ~10tk → ULP ~3tk (3.3x)
```

### 12.8
```
EN : Turn this list of features into a comparison table
ULP: fmt·tbl tgt·txt akt·[comparaison features]
EN ~11tk → ULP ~4tk (2.75x)
```

---

## 13. Requêtes conditionnelles / complexes (8 exemples)

### 13.1
```
EN : Analyze the sentiment. If negative, explain why and suggest improvements.
ULP: eval·emo tgt·txt ; cond rez·neg gen·rap·[pourquoi] ; gen·[améliorations]
EN ~13tk → ULP ~8tk (1.6x)
```

### 13.2
```
EN : If this text is longer than 500 words, summarize it. Otherwise, just list the key points.
ULP: cond lon>500 sum tgt·txt ; cond lon<500 list·[points clés] tgt·txt
EN ~20tk → ULP ~10tk (2.0x)
```

### 13.3
```
FR : Vérifie ce code. S'il y a des bugs, corrige-les et explique. Sinon, dis que c'est bon.
ULP: valid tgt·src ; cond rez·neg optim ; gen·rap
EN ~20tk → ULP ~7tk (2.9x)
```

### 13.4
```
EN : Rate this essay 1-10. If below 6, provide specific improvement suggestions.
ULP: rank·[1:dek] tgt·txt ; cond rank<6 gen·[suggestions améliorations]
EN ~14tk → ULP ~7tk (2.0x)
```

### 13.5
```
EN : Classify this text. If it's about finance, use technical language. If education, use simple language.
ULP: cls·[fin|edu] tgt·txt ; cond rez·fin ton·tech ; cond rez·edu ton·simp
EN ~22tk → ULP ~10tk (2.2x)
```

### 13.6
```
FR : Si le document est en anglais, traduis-le en français. Sinon, résume-le.
ULP: cls·lang tgt·doc ; cond rez·eng trad·fra ; cond neg·eng sum
FR ~16tk → ULP ~8tk (2.0x)
```

### 13.7
```
EN : Extract all dates. If any are in the past, flag them. Format as a table.
ULP: ext·[dates] tgt·txt ; cond [past] cls·[flagged] ; fmt·tbl
EN ~16tk → ULP ~7tk (2.3x)
```

### 13.8
```
EN : Summarize if text > 1000 words, otherwise just fix grammar errors
ULP: cond lon>1000 sum tgt·txt ; cond lon<1000 optim tgt·txt akt·[grammaire]
EN ~15tk → ULP ~10tk (1.5x)
```

---

## Statistiques globales

| Catégorie | Exemples | Ratio moyen | Ratio min | Ratio max |
|---|---|---|---|---|
| Résumé | 10 | 2.6x | 2.0x | 3.5x |
| Traduction | 10 | 2.4x | 1.7x | 3.2x |
| Classification | 10 | 2.9x | 2.1x | 3.7x |
| Extraction | 8 | 3.3x | 2.0x | 4.7x |
| Prompts système | 10 | 3.5x | 2.75x | 6.9x |
| Multi-étapes | 10 | 2.3x | 1.75x | 3.1x |
| Connaissance | 8 | 2.7x | 1.7x | 3.7x |
| Coding | 10 | 2.5x | 2.0x | 3.0x |
| Emails | 8 | 2.5x | 1.9x | 3.0x |
| Créatif | 10 | 2.9x | 2.2x | 3.5x |
| Reformulation | 8 | 2.5x | 1.75x | 3.5x |
| Conversion | 8 | 2.9x | 2.3x | 3.7x |
| Conditionnel | 8 | 2.1x | 1.5x | 2.9x |

**Moyenne globale sur 100 exemples : ~2.7x de compression**

**Cas le plus favorable** : prompts système (6.9x) — instructions longues, très redondantes, répétées à chaque appel API.

**Cas le moins favorable** : conditionnels complexes (1.5x) — les conditions ajoutent des morphèmes structurels qui limitent la compression.

**Note** : ces ratios sont conservateurs car ils comparent avec des requêtes déjà relativement concises. Sur des prompts verbeux du monde réel (avec formules de politesse, périphrases, répétitions), les ratios seraient plus élevés (4x-8x).
