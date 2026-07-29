"""
ULP Benchmark MCP — Compression des définitions d'outils MCP
=============================================================
Les agents connectés à des serveurs MCP reçoivent à CHAQUE requête la
définition complète de chaque outil : nom + description + schéma JSON des
paramètres (avec leurs descriptions en langage naturel). Un agent avec
50-100 outils actifs dépense des milliers de tokens de contexte avant
même le premier message.

Ce benchmark mesure ce que le ULP peut compresser dans ces définitions :
  - la description de l'outil        → réécrite en ULP v0.3
  - les descriptions des paramètres  → réécrites en ULP v0.3
  - la structure JSON du schéma      → INCHANGÉE (clés, types, required)

Corpus : 10 définitions d'outils représentatives, calquées sur les
serveurs MCP publics courants (GitHub, filesystem, web, Slack, DB,
calendrier). Ce sont des définitions synthétiques mais réalistes en
verbosité — les vraies descriptions MCP sont souvent PLUS longues.

Conventions ULP pour le registre "définition d'outil" (profil MCP) :
  ask [..]   → entrées requises
  lim [..]   → contraintes / options
  rez [..]   → ce que l'outil retourne
  cond [..]  → comportement conditionnel / cas d'erreur
Le lexique v0.3 n'a pas de morphèmes dédiés (required/optional/returns) :
c'est un manque identifié, voir les conclusions.

Prérequis : pip install tiktoken
Usage : python ulp_benchmark_mcp.py
Sortie : ulp-benchmark-mcp.json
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

# Chaque outil : nom, description NL / ULP, paramètres avec
# description NL / ULP. Le schéma JSON est identique des deux côtés.
tools = [
    {
        "name": "create_pull_request",
        "desc_nl": "Create a new pull request in a GitHub repository. Provide a title, the head branch containing your changes and the base branch to merge into. Optionally add a description body, mark the pull request as a draft, and request reviewers. Returns the created pull request number and URL.",
        "desc_ulp": "gen [pull request] tgt [GitHub repo] ; ask [title|head|base] ; lim [optional: body|draft|reviewers] ; rez [PR number|URL]",
        "params": [
            {"key": "owner", "type": "string", "required": True,
             "nl": "The repository owner (user or organization name)",
             "ulp": "[repo owner]"},
            {"key": "repo", "type": "string", "required": True,
             "nl": "The repository name without the owner prefix",
             "ulp": "[repo name, not owner]"},
            {"key": "title", "type": "string", "required": True,
             "nl": "The title of the pull request",
             "ulp": "[PR title]"},
            {"key": "head", "type": "string", "required": True,
             "nl": "The name of the branch where your changes are implemented",
             "ulp": "[changes branch]"},
            {"key": "base", "type": "string", "required": True,
             "nl": "The name of the branch you want the changes pulled into",
             "ulp": "[target branch]"},
            {"key": "body", "type": "string", "required": False,
             "nl": "The contents of the pull request description in markdown",
             "ulp": "[PR body md]"},
            {"key": "draft", "type": "boolean", "required": False,
             "nl": "Whether to create the pull request as a draft",
             "ulp": "[draft?]"},
        ],
    },
    {
        "name": "list_issues",
        "desc_nl": "List issues in a GitHub repository. You can filter by state (open, closed or all), by a list of labels and by assignee. Results are paginated; use the page and per_page parameters to iterate over large result sets.",
        "desc_ulp": "list [issues] tgt [GitHub repo] ; cls [open|closed|all] lim [labels|assignee] ; lim [paginated: page|per_page]",
        "params": [
            {"key": "owner", "type": "string", "required": True,
             "nl": "The repository owner (user or organization name)",
             "ulp": "[repo owner]"},
            {"key": "repo", "type": "string", "required": True,
             "nl": "The repository name",
             "ulp": "[repo name]"},
            {"key": "state", "type": "string", "required": False,
             "nl": "Filter issues by state: open, closed or all. Defaults to open",
             "ulp": "cls [open|closed|all] def [open]"},
            {"key": "labels", "type": "array", "required": False,
             "nl": "Only return issues that have all of these labels",
             "ulp": "lim [all labels match]"},
            {"key": "page", "type": "integer", "required": False,
             "nl": "The page number of results to return, starting at 1",
             "ulp": "[page, from 1]"},
        ],
    },
    {
        "name": "read_file",
        "desc_nl": "Read the contents of a file from the local filesystem. The path must be absolute. Returns the file content as text. Fails with an error if the file does not exist or if the path points to a directory.",
        "desc_ulp": "pars doc ask [absolute path] ; rez txt ; cond [missing|directory] rez [error]",
        "params": [
            {"key": "path", "type": "string", "required": True,
             "nl": "The absolute path of the file to read",
             "ulp": "[absolute path]"},
            {"key": "offset", "type": "integer", "required": False,
             "nl": "The line number to start reading from, for large files",
             "ulp": "[start line]"},
            {"key": "limit", "type": "integer", "required": False,
             "nl": "The maximum number of lines to read",
             "ulp": "lim [max lines]"},
        ],
    },
    {
        "name": "write_file",
        "desc_nl": "Write content to a file on the local filesystem, creating the file if it does not exist and overwriting it if it does. The path must be absolute. Use with caution: overwriting an existing file is destructive and cannot be undone.",
        "desc_ulp": "gen doc ask [absolute path|content] ; cond [exists] rez [overwrite] ; lim [destructive, no undo]",
        "params": [
            {"key": "path", "type": "string", "required": True,
             "nl": "The absolute path of the file to write",
             "ulp": "[absolute path]"},
            {"key": "content", "type": "string", "required": True,
             "nl": "The full content to write to the file",
             "ulp": "[full content]"},
        ],
    },
    {
        "name": "web_search",
        "desc_nl": "Search the web for a query and return a list of relevant results, each with a title, a URL and a text snippet. Use this tool when you need up-to-date information that may not be in your training data.",
        "desc_ulp": "ext [web results] ask [query] ; rez list [title|URL|snippet] ; akt [current info]",
        "params": [
            {"key": "query", "type": "string", "required": True,
             "nl": "The search query",
             "ulp": "[query]"},
            {"key": "max_results", "type": "integer", "required": False,
             "nl": "The maximum number of results to return, defaults to 10",
             "ulp": "lim [max results] def [10]"},
        ],
    },
    {
        "name": "fetch_url",
        "desc_nl": "Fetch the content of a web page from a URL and convert it to markdown for easier reading. Very large pages are truncated. Only the HTTP and HTTPS schemes are supported.",
        "desc_ulp": "pars [web page] ask [URL] ; conv md ; lim [truncate large|HTTP/HTTPS only]",
        "params": [
            {"key": "url", "type": "string", "required": True,
             "nl": "The URL of the page to fetch",
             "ulp": "[URL]"},
        ],
    },
    {
        "name": "send_message",
        "desc_nl": "Send a message to a Slack channel or to a user as a direct message. Specify the channel ID or user ID and the message text. Markdown formatting is supported. Returns the timestamp of the posted message.",
        "desc_ulp": "gen [Slack message] tgt [channel|user] ask [id|text] ; fmt md ; rez [timestamp]",
        "params": [
            {"key": "channel_id", "type": "string", "required": True,
             "nl": "The ID of the channel or user to send the message to",
             "ulp": "[channel or user id]"},
            {"key": "text", "type": "string", "required": True,
             "nl": "The text of the message, markdown supported",
             "ulp": "txt md"},
        ],
    },
    {
        "name": "query_database",
        "desc_nl": "Execute a read-only SQL query against the connected database and return the matching rows as JSON. Write statements such as INSERT, UPDATE or DELETE are rejected. The query timeout is 30 seconds.",
        "desc_ulp": "pars dat ask [SQL query] ; lim [read-only, no INSERT/UPDATE/DELETE|timeout 30s] ; rez json",
        "params": [
            {"key": "sql", "type": "string", "required": True,
             "nl": "The SQL query to execute, read-only",
             "ulp": "[SQL, read-only]"},
        ],
    },
    {
        "name": "create_event",
        "desc_nl": "Create an event in the user's calendar. Provide a title, a start time and an end time in ISO 8601 format. Optionally add a location, a description and a list of attendee email addresses.",
        "desc_ulp": "gen [calendar event] ask [title|start|end ISO 8601] ; lim [optional: location|description|attendees]",
        "params": [
            {"key": "title", "type": "string", "required": True,
             "nl": "The title of the event",
             "ulp": "[event title]"},
            {"key": "start", "type": "string", "required": True,
             "nl": "The start time in ISO 8601 format",
             "ulp": "[start ISO 8601]"},
            {"key": "end", "type": "string", "required": True,
             "nl": "The end time in ISO 8601 format",
             "ulp": "[end ISO 8601]"},
            {"key": "attendees", "type": "array", "required": False,
             "nl": "A list of attendee email addresses to invite",
             "ulp": "list email [attendees]"},
        ],
    },
    {
        "name": "get_weather",
        "desc_nl": "Get the current weather and a short forecast for a given city. Returns the temperature, the conditions, the humidity and the wind speed. Metric units are used by default.",
        "desc_ulp": "ext [weather|forecast] ask [city] ; rez [temperature|conditions|humidity|wind] ; lim [metric]",
        "params": [
            {"key": "city", "type": "string", "required": True,
             "nl": "The name of the city",
             "ulp": "[city]"},
            {"key": "units", "type": "string", "required": False,
             "nl": "The unit system to use: metric or imperial, defaults to metric",
             "ulp": "cls [metric|imperial] def [metric]"},
        ],
    },
]


def build_definition(tool, use_ulp):
    """Sérialise la définition comme un serveur MCP l'injecte : nom,
    description, schéma JSON des paramètres avec descriptions."""
    props, required = {}, []
    for p in tool["params"]:
        props[p["key"]] = {
            "type": p["type"],
            "description": p["ulp"] if use_ulp else p["nl"],
        }
        if p["required"]:
            required.append(p["key"])
    definition = {
        "name": tool["name"],
        "description": tool["desc_ulp"] if use_ulp else tool["desc_nl"],
        "inputSchema": {
            "type": "object",
            "properties": props,
            "required": required,
        },
    }
    return json.dumps(definition, ensure_ascii=False)


results = []
for tool in tools:
    full_nl = build_definition(tool, use_ulp=False)
    full_ulp = build_definition(tool, use_ulp=True)
    desc_nl_tk = tk(tool["desc_nl"])
    desc_ulp_tk = tk(tool["desc_ulp"])
    params_nl_tk = sum(tk(p["nl"]) for p in tool["params"])
    params_ulp_tk = sum(tk(p["ulp"]) for p in tool["params"])
    full_nl_tk = tk(full_nl)
    full_ulp_tk = tk(full_ulp)
    results.append({
        "name": tool["name"],
        "desc_tokens_nl": desc_nl_tk,
        "desc_tokens_ulp": desc_ulp_tk,
        "desc_ratio": round(desc_nl_tk / desc_ulp_tk, 2),
        "params_tokens_nl": params_nl_tk,
        "params_tokens_ulp": params_ulp_tk,
        "full_tokens_nl": full_nl_tk,
        "full_tokens_ulp": full_ulp_tk,
        "full_ratio": round(full_nl_tk / full_ulp_tk, 2),
        "full_saving_pct": round((1 - full_ulp_tk / full_nl_tk) * 100, 1),
    })

print("=" * 78)
print("ULP BENCHMARK MCP — définitions d'outils (tiktoken cl100k_base)")
print("=" * 78)
print(f"\n  {'Outil':22s} │ {'Desc NL→ULP':>12s} │ {'Params NL→ULP':>13s} │ {'Déf. complète':>14s} │ {'Ratio':>5s}")
print(f"  {'─'*22}─┼─{'─'*12}─┼─{'─'*13}─┼─{'─'*14}─┼─{'─'*5}")
for r in results:
    print(f"  {r['name']:22s} │ {r['desc_tokens_nl']:4d} → {r['desc_tokens_ulp']:4d} │ {r['params_tokens_nl']:5d} → {r['params_tokens_ulp']:4d} │ {r['full_tokens_nl']:5d} → {r['full_tokens_ulp']:5d} │ {r['full_ratio']:4.2f}x")

n = len(results)
tot_desc_nl = sum(r["desc_tokens_nl"] for r in results)
tot_desc_ulp = sum(r["desc_tokens_ulp"] for r in results)
tot_full_nl = sum(r["full_tokens_nl"] for r in results)
tot_full_ulp = sum(r["full_tokens_ulp"] for r in results)
avg_full_nl = tot_full_nl / n
avg_full_ulp = tot_full_ulp / n
desc_ratio = tot_desc_nl / tot_desc_ulp
full_ratio = tot_full_nl / tot_full_ulp
full_saving = (1 - tot_full_ulp / tot_full_nl) * 100

print(f"\n  {'─'*78}")
print(f"  Descriptions seules : {tot_desc_nl} → {tot_desc_ulp} tokens │ ratio {desc_ratio:.2f}x")
print(f"  Définitions complètes (desc + schéma JSON) : {tot_full_nl} → {tot_full_ulp} tokens")
print(f"  Ratio global : {full_ratio:.2f}x │ économie : {full_saving:.1f}%")
print(f"  Moyenne par outil : {avg_full_nl:.0f} → {avg_full_ulp:.0f} tokens")

print(f"\n  Extrapolation — contexte consommé par les définitions à chaque requête :")
print(f"  {'N outils':>8s} │ {'NL':>8s} │ {'ULP':>8s} │ {'économisé':>9s}")
extrapolation = {}
for n_tools in [10, 25, 50, 83, 100]:
    nl_total = round(n_tools * avg_full_nl)
    ulp_total = round(n_tools * avg_full_ulp)
    extrapolation[n_tools] = {"tokens_nl": nl_total, "tokens_ulp": ulp_total,
                              "tokens_saved": nl_total - ulp_total}
    print(f"  {n_tools:8d} │ {nl_total:8d} │ {ulp_total:8d} │ {nl_total-ulp_total:9d}")

output = {
    "tokenizer": "cl100k_base (tiktoken)",
    "lexicon": "v0.3 (84 morphemes)",
    "corpus": "10 synthetic but realistic MCP tool definitions",
    "method": "descriptions and parameter descriptions rewritten in ULP; JSON schema structure unchanged",
    "tools_count": n,
    "desc_tokens_nl": tot_desc_nl,
    "desc_tokens_ulp": tot_desc_ulp,
    "desc_ratio": round(desc_ratio, 2),
    "full_tokens_nl": tot_full_nl,
    "full_tokens_ulp": tot_full_ulp,
    "full_ratio": round(full_ratio, 2),
    "full_saving_pct": round(full_saving, 1),
    "avg_tokens_per_tool_nl": round(avg_full_nl, 1),
    "avg_tokens_per_tool_ulp": round(avg_full_ulp, 1),
    "extrapolation_per_request": extrapolation,
    "tools": results,
}

with open("ulp-benchmark-mcp.json", "w", encoding="utf-8") as f:
    json.dump(output, f, ensure_ascii=False, indent=2)

print(f"\n✓ Résultats sauvegardés dans ulp-benchmark-mcp.json")
